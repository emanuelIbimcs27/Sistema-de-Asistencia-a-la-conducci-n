"""
Lidar odometry - QCar 1
=======================
Calcula la odometria LiDAR (ICP point-to-line + Huber, modelo no holonomico)
y SOLO regresa la pose. No grafica ni compara con VICON: eso lo hace el
script comparador.

Flujo:
  Simulink (Ranging Sensor -> MATLAB Function5, paquetes LICP)
      --TCP 18020-->  este script  --ICP-->  pose [x, y, theta]
  Salidas:
   1) Pose  -> comparador / quien la necesite, como cliente TCP,
      paquetes <3d> [x, y, theta] (igual formato que Wheel/EKF/VICON).
   2) Incrementos ICP -> EKF v5 de Simulink (Stream Client a 18021),
      paquetes <6d> [contador, seq_ancla, seq_actual, dx, dy, dtheta].
   3) Opcional: CSV con la pose de cada escaneo.

Convencion de la pose: theta 0 hacia +Y (frente del QCar al arrancar),
positivo a la izquierda; +X derecha. Origen = pose al arrancar.
No usa VICON ni Wheel.
"""

import socket
import struct
import threading
import queue
import time
import csv
from collections import deque

import numpy as np
from scipy.spatial import cKDTree


# ============================================================
# 1. CONFIGURACION
# ============================================================

HOST = "0.0.0.0"

PUERTO_LIDAR = 18020                 # entrada: escaneos LICP desde Simulink
FORMATO_LIDAR = struct.Struct("<4sII")
LIDAR_MAGIC = b"LICP"

# Salida de pose: este script se CONECTA como cliente al comparador.
# Cambia la IP si el comparador corre en otra PC. Reintenta solo.
ENVIAR_POSE = True
DESTINO_POSE = ("127.0.0.1", 18000)   # comparador_odometrias.py, puerto LiDAR
FORMATO_POSE = struct.Struct("<3d")  # [x, y, theta]

# Incrementos para el EKF v5 de Simulink (Simulink se conecta aqui)
ENVIAR_A_SIMULINK = True
PUERTO_ICP_SIMULINK = 18021
FORMATO_ICP_OUT = struct.Struct("<6d")

GUARDAR_CSV = True
ARCHIVO_CSV = "lidar_odometry.csv"

IMPRIMIR_CADA = 30                   # paquetes entre lineas de estado

detener = threading.Event()

# ============================================================
# 2. ODOMETRIA LIDAR ICP ROBUSTA - SIN CALIBRACION AUTOMATICA
# Convencion fija igual a Wheel: +Y adelante, +X derecha, giro positivo izquierda.
#
# COMO SE CONVIERTE head -> punto (x, y) en ejes del QCar:
#   phi = 90 deg + LIDAR_HEAD0_DEG - LIDAR_SENTIDO * head   (CCW desde +X)
#   punto = r * (cos(phi), sin(phi))
#
# LIDAR_HEAD0_DEG: hacia donde apunta head = 0, medido desde el FRENTE
#                  del coche, positivo hacia la IZQUIERDA.
#                    0   -> head=0 al frente
#                   +90  -> head=0 a la izquierda
#                   -90  -> head=0 a la derecha
#                   180  -> head=0 hacia atras
# LIDAR_SENTIDO:   +1 si head crece en sentido horario (RPLidar normal)
#                  -1 si crece antihorario
#
# IMPORTANTE: el ICP de abajo solo permite avanzar sobre +Y (no holonomico).
# Si estos dos valores estan mal, el avance real aparece como desplazamiento
# lateral, el ICP no lo puede representar y la trayectoria sale corta/girada.
# Mide los valores con DIAGNOSTICO_LIDAR = True (una caja frente al coche).
#
# Tu Gain anterior de Simulink [-1 0 0; 0 1 0; 0 0 -1] equivale a
# LIDAR_HEAD0_DEG = 90, LIDAR_SENTIDO = +1. Confirmalo con el diagnostico.
LIDAR_HEAD0_DEG = 90.0    # tu QCar: frente en head~90 deg (medido 23/11)
LIDAR_SENTIDO = +1        # +1: head=0 izquierda | -1 (con HEAD0=-90): head=0 derecha

# Imprime el head crudo del punto mas cercano (0.15-1.0 m) cada 15 escaneos.
DIAGNOSTICO_LIDAR = False

def angle_wrap(a):
    return (a + np.pi) % (2 * np.pi) - np.pi


def rotate(pts, a):
    c, s = np.cos(a), np.sin(a)
    return pts @ np.array([[c, s], [-s, c]])  # row vectors: R(a)^T


def apply(pts, pose):
    return rotate(pts, pose[2]) + pose[:2]


def preprocess(dist, heading, quality, rmin=0.18, rmax=7.0, qmin=0.05):
    good = (np.isfinite(dist) & np.isfinite(heading) & np.isfinite(quality)
            & (dist >= rmin) & (dist <= rmax) & (quality >= qmin))
    # La orientacion fisica del LiDAR se aplica a los PUNTOS,
    # antes del ICP, para que la pose resultante ya este en ejes QCar
    # (+X derecha, +Y frente).
    r = dist[good].astype(float)
    phi = (np.pi / 2 + np.deg2rad(LIDAR_HEAD0_DEG)
           - LIDAR_SENTIDO * heading[good].astype(float))
    p = np.column_stack((r * np.cos(phi), r * np.sin(phi)))
    # Voxel downsample to reduce repeated returns, without inventing obstacles.
    if len(p):
        vox = np.floor(p / 0.045).astype(np.int32)
        _, keep = np.unique(vox, axis=0, return_index=True)
        p = p[np.sort(keep)]
    return p


def reference_lines(ref, max_gap=0.28, neighbors=5):
    """Local PCA normals: do not bridge large gaps, objects, corners."""
    tree = cKDTree(ref)
    ds, ids = tree.query(ref, k=min(neighbors, len(ref)))
    normals = np.zeros_like(ref)
    valid = np.zeros(len(ref), bool)
    for i in range(len(ref)):
        nb = ref[np.atleast_1d(ids[i])]
        if np.max(np.atleast_1d(ds[i])) > max_gap:
            continue
        _, _, vt = np.linalg.svd(nb - nb.mean(axis=0), full_matrices=False)
        # Elongated neighborhood is better evidence for a wall/line.
        s = np.linalg.svd(nb - nb.mean(axis=0), compute_uv=False)
        if len(s) < 2 or s[0] < 2.5 * s[1]:
            continue
        normals[i] = vt[-1]
        valid[i] = True
    return tree, normals, valid


def icp_point_to_line(src, ref, guess=None, max_iter=22, gate=0.30, huber=0.065):
    """ICP point-to-line con modelo de movimiento no holonomico.

    Estima (avance longitudinal s, giro theta), NO una traslacion x/y
    independiente. Marco del coche: +Y delante, +X derecha, giro CCW positivo.
    T(current->reference) = [R(theta), t(s, theta)] con
       t = [-s*sin(theta/2), s*cos(theta/2)].
    La restriccion es razonable para coche sin deslizamiento lateral, pero
    no corrige un montaje LiDAR desconocido ni un deslizamiento real.
    """
    if len(src) < 55 or len(ref) < 55:
        return None
    tree, normals, ref_ok = reference_lines(ref)
    theta = float(guess[2]) if guess is not None else 0.0
    # Proyectar estimacion inicial al eje delantero, NO admitir lateral libre.
    advance = (float(-guess[0]*np.sin(theta/2) + guess[1]*np.cos(theta/2))
               if guess is not None else 0.0)
    theta = float(angle_wrap(theta))

    for _ in range(max_iter):
        half = theta / 2.0
        direction = np.array([-np.sin(half), np.cos(half)])
        direction_deriv = 0.5*np.array([-np.cos(half), -np.sin(half)])
        translation = advance*direction
        transformed = rotate(src, theta) + translation
        distance, ids = tree.query(transformed)
        good = (distance < gate) & ref_ok[ids]
        if good.sum() < 45 or good.mean() < 0.25:
            return None
        a, b, n = src[good], ref[ids[good]], normals[ids[good]]
        residual = np.einsum('ij,ij->i', n, transformed[good] - b)
        inlier = np.abs(residual) < 0.8*gate
        if inlier.sum() < 40:
            return None
        a, n, residual = a[inlier], n[inlier], residual[inlier]
        c, si = np.cos(theta), np.sin(theta)
        d_rot = np.column_stack((-si*a[:,0]-c*a[:,1],
                                  c*a[:,0]-si*a[:,1]))
        j_s = n @ direction
        j_theta = np.einsum('ij,ij->i', n, d_rot + advance*direction_deriv)
        J = np.column_stack((j_s, j_theta))
        w = np.minimum(1.0, huber/np.maximum(np.abs(residual), 1e-9))
        H = J.T @ (w[:,None]*J)
        g = J.T @ (w*residual)
        if np.linalg.cond(H) > 2e6:
            return None
        try:
            step = np.linalg.solve(H + 1e-5*np.eye(2), -g)
        except np.linalg.LinAlgError:
            return None
        advance += float(np.clip(step[0], -0.10, 0.10))
        theta = float(angle_wrap(theta + np.clip(step[1], -0.08, 0.08)))
        if np.linalg.norm(step) < 1e-4:
            break

    translation = advance*np.array([-np.sin(theta/2), np.cos(theta/2)])
    pose = np.array([translation[0], translation[1], theta], dtype=float)
    p = apply(src, pose)
    distance, ids = tree.query(p)
    good = (distance < gate) & ref_ok[ids]
    if good.sum() < 45 or good.mean() < 0.25:
        return None
    errors = np.abs(np.einsum('ij,ij->i', normals[ids[good]], p[good]-ref[ids[good]]))
    rmse = float(np.sqrt(np.mean(np.minimum(errors,gate)**2)))
    return pose, rmse, float(good.mean()), int(good.sum())


def inverse_pose(p):
    inv_angle = -p[2]
    return np.array([-rotate(p[:2][None, :], inv_angle)[0, 0],
                     -rotate(p[:2][None, :], inv_angle)[0, 1], inv_angle])


def compose(a, b):
    xy = apply(b[:2][None, :], a)[0]
    return np.array([xy[0], xy[1], angle_wrap(a[2] + b[2])])


# Recuperacion tras perder el ICP
MAX_PERDIDOS = 8          # escaneos seguidos sin match -> re-anclar (~0.8 s a 10 Hz)
GATE_PRED_XY = 0.25       # [m]   match aceptado solo si esta cerca de la prediccion
GATE_PRED_TH = 0.25       # [rad] (se amplia con cada escaneo perdido)


class Odometry:
    """Scan matching contra el ultimo escaneo aceptado (ancla).

    Mientras el ICP falla, la pose se PREDICE con velocidad constante
    (ultimo movimiento por escaneo) y esa prediccion se usa como estimado
    inicial del ICP, para poder reengancharse aunque el coche se haya
    alejado del ancla. Si tras MAX_PERDIDOS escaneos no se recupera,
    se re-ancla en el escaneo actual con la pose predicha: la trayectoria
    acumula el error de ese tramo, pero NUNCA se queda congelada.
    No usa VICON ni Wheel.
    """
    def __init__(self):
        self.pose = np.zeros(3)          # pose del ancla (ultima aceptada)
        self.pose_pred = np.zeros(3)     # pose predicha del escaneo actual
        self.vel = np.zeros(3)           # movimiento por escaneo (local)
        self.last_good_scan = None
        self.prev_scan = None
        self.last_delta = np.zeros(3)
        self.path = deque([self.pose.copy()], maxlen=10000)
        self.status = 'WAIT'
        self.error = np.nan
        self.overlap = 0.0
        self.rejected = 0
        self.recovered = 0
        self.reanclajes = 0
        self.consecutive_rejects = 0
        self.seq = None
        self.last_signature = None
        self.duplicate_scans = 0
        # Para la fusion: que paso con el ultimo escaneo NUEVO
        self.evento = None          # None | 'init' | 'match' | 'rechazo' | 'reancla'
        self.match_delta = np.zeros(3)
        self.match_k = 0            # escaneos que abarca el delta (1 + perdidos)
        self.seq_ancla = None       # secuencia LICP del escaneo ancla
        self.match_seq_ancla = None
        self.match_seq = None

    @property
    def pose_salida(self):
        """Pose que se publica: la aceptada, o la predicha si esta perdido."""
        return self.pose if self.consecutive_rejects == 0 else self.pose_pred

    def _match(self, current, reference, guess, k):
        result = icp_point_to_line(current, reference, guess=guess)
        if result is None:
            return None, 'ICP failed (geometry/correspondences)'
        delta, err, overlap, n = result
        if err > 0.095 or overlap < 0.36:
            return None, f'RMSE={err:.3f}, overlap={overlap:.0%}'
        lim_xy = min(0.35 * (k + 1), 1.5)
        lim_th = min(0.28 * (k + 1), 1.2)
        if np.linalg.norm(delta[:2]) > lim_xy or abs(delta[2]) > lim_th:
            return None, (f'excessive delta ({np.linalg.norm(delta[:2]):.2f}m, '
                          f'{np.degrees(delta[2]):.1f}deg)')
        dif = compose(inverse_pose(guess), delta)
        if (np.linalg.norm(dif[:2]) > GATE_PRED_XY + 0.05 * k
                or abs(dif[2]) > GATE_PRED_TH + 0.03 * k):
            return None, (f'lejos de la prediccion ({np.linalg.norm(dif[:2]):.2f}m, '
                          f'{np.degrees(dif[2]):.1f}deg)')
        reverse = icp_point_to_line(reference, current, guess=inverse_pose(delta))
        if reverse is None:
            return None, 'failed bidirectional check'
        cycle = compose(delta, reverse[0])
        consistency = np.linalg.norm(cycle[:2]) + abs(cycle[2])
        if consistency > 0.09:
            return None, f'inverse consistency={consistency:.3f}'
        return (delta, err, overlap, n), 'OK'

    def _rechazar(self, pts, reason):
        self.evento = 'rechazo'
        self.rejected += 1
        self.consecutive_rejects += 1
        self.status = f'REJECT ({self.consecutive_rejects}): {reason}'
        if self.consecutive_rejects >= MAX_PERDIDOS and pts is not None and len(pts) >= 70:
            # Re-anclar: confiar en la prediccion y seguir desde aqui.
            self.pose = self.pose_pred.copy()
            self.path.append(self.pose.copy())
            self.last_good_scan = pts
            self.match_k = self.consecutive_rejects
            self.seq_ancla = self.seq
            self.evento = 'reancla'
            self.consecutive_rejects = 0
            self.reanclajes += 1
            self.status = (f'RE-ANCLADO #{self.reanclajes} con prediccion '
                           f'tras {MAX_PERDIDOS} rechazos ({reason})')

    def process(self, seq, dist, head, quality, giro_pred=None):
        """giro_pred: giro [rad] desde el ancla predicho por el giroscopio
        (None = solo velocidad constante). Solo cambia el estimado INICIAL
        del ICP; el resultado sigue siendo del ICP."""
        self.evento = None
        pts = preprocess(dist, head, quality)
        if self.seq == seq:
            return pts
        self.seq = seq
        # new del Ranging Sensor puede ser 0 aunque el MATLAB Function
        # envie otro paquete. No registrar dos escaneos identicos.
        signature = (np.asarray(dist, dtype=np.float32).tobytes(),
                     np.asarray(head, dtype=np.float32).tobytes())
        if signature == self.last_signature:
            self.duplicate_scans += 1
            return pts
        self.last_signature = signature

        if self.last_good_scan is None:
            if len(pts) >= 70:
                self.last_good_scan = pts
                self.prev_scan = pts
                self.status = 'REFERENCE INITIALIZED'
                self.seq_ancla = seq
                self.evento = 'init'
            return pts

        # Escaneo nuevo: avanzar la prediccion un paso (velocidad constante)
        if self.consecutive_rejects == 0:
            self.pose_pred = self.pose.copy()
        self.pose_pred = compose(self.pose_pred, self.vel)
        k = self.consecutive_rejects

        if len(pts) < 70:
            # No reemplazar un escaneo bueno con uno casi vacio.
            self._rechazar(None, f'only {len(pts)} valid points')
            return pts

        guess = compose(inverse_pose(self.pose), self.pose_pred)
        if giro_pred is not None:
            # Avance por velocidad constante, giro por giroscopio
            s_pred = (-guess[0] * np.sin(guess[2] / 2)
                      + guess[1] * np.cos(guess[2] / 2))
            g = float(giro_pred)
            guess = np.array([-s_pred * np.sin(g / 2), s_pred * np.cos(g / 2), g])
        match, reason = self._match(pts, self.last_good_scan, guess, k)
        self.prev_scan = pts
        if match is None:
            self._rechazar(pts, reason)
            return pts

        delta, err, overlap, n = match
        if np.linalg.norm(delta[:2]) < 0.003 and abs(delta[2]) < 0.002:
            delta = np.zeros(3)
        self.pose = compose(self.pose, delta)
        self.pose_pred = self.pose.copy()
        self.path.append(self.pose.copy())
        self.last_good_scan = pts
        self.last_delta = delta.copy()
        self.vel = delta / (k + 1)        # movimiento promedio por escaneo
        self.error, self.overlap = err, overlap
        if k > 0:
            self.recovered += 1
        self.evento = 'match'
        self.match_seq_ancla = self.seq_ancla
        self.match_seq = seq
        self.seq_ancla = seq
        self.match_delta = delta.copy()
        self.match_k = k + 1
        self.consecutive_rejects = 0
        nota = f" [recuperado tras {k}]" if k else ""
        self.status = f'ANCHOR OK inliers={n} rmse={err:.3f}m overlap={overlap:.0%}' + nota
        return pts

# ============================================================
# 3. SALIDAS
# ============================================================

def crear_servidor(puerto):
    servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    servidor.bind((HOST, puerto))
    servidor.listen(1)
    return servidor


class ClientePose:
    """Envia la pose <3d> como cliente TCP. Nunca bloquea al ICP:
    si no hay conexion, la pose se descarta y se reintenta cada segundo."""

    def __init__(self, destino):
        self.destino = destino
        self.cola = queue.Queue(maxsize=200)
        self.conectado = False
        self.enviados = 0
        threading.Thread(target=self._bucle, daemon=True).start()

    def publicar(self, x, y, theta):
        try:
            self.cola.put_nowait(FORMATO_POSE.pack(float(x), float(y), float(theta)))
        except queue.Full:
            try:
                self.cola.get_nowait()
                self.cola.put_nowait(FORMATO_POSE.pack(float(x), float(y), float(theta)))
            except (queue.Empty, queue.Full):
                pass

    def _bucle(self):
        while not detener.is_set():
            try:
                conn = socket.create_connection(self.destino, timeout=1.0)
                conn.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            except OSError:
                time.sleep(1.0)
                continue
            print(f"[POSE] Conectado a {self.destino[0]}:{self.destino[1]}", flush=True)
            self.conectado = True
            while not self.cola.empty():          # no mandar poses viejas
                self.cola.get_nowait()
            try:
                while not detener.is_set():
                    try:
                        paquete = self.cola.get(timeout=0.5)
                    except queue.Empty:
                        continue
                    conn.sendall(paquete)
                    self.enviados += 1
            except OSError:
                pass
            finally:
                self.conectado = False
                conn.close()
                print("[POSE] Desconectado; reintentando...", flush=True)


salida_icp = {"conn": None, "lock": threading.Lock(), "contador": 0, "enviados": 0}


def servidor_salida_icp(puerto):
    """Acepta la conexion del Stream Client de Simulink (EKF v5)."""
    try:
        servidor = crear_servidor(puerto)
        servidor.settimeout(1.0)
    except OSError as e:
        print(f"[ICP->Simulink] Error de puerto: {e}")
        return
    print(f"[ICP->Simulink] Esperando a Simulink en puerto {puerto}", flush=True)
    while not detener.is_set():
        try:
            conn, direccion = servidor.accept()
        except socket.timeout:
            continue
        except OSError:
            break
        conn.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        with salida_icp["lock"]:
            if salida_icp["conn"] is not None:
                try:
                    salida_icp["conn"].close()
                except OSError:
                    pass
            salida_icp["conn"] = conn
        print(f"[ICP->Simulink] CONECTADO: {direccion}", flush=True)
        threading.Thread(target=_descartar_entrada, args=(conn,), daemon=True).start()
    servidor.close()


def _descartar_entrada(conn):
    """El Stream Client de Simulink siempre envia su entrada snd; se descarta
    para que no se llene el buffer del socket."""
    try:
        conn.settimeout(1.0)
        while not detener.is_set():
            try:
                if not conn.recv(4096):
                    break
            except socket.timeout:
                continue
    except OSError:
        pass


def enviar_icp(seq_ancla, seq_actual, delta):
    with salida_icp["lock"]:
        conn = salida_icp["conn"]
        if conn is None:
            return
        salida_icp["contador"] += 1
        paquete = FORMATO_ICP_OUT.pack(float(salida_icp["contador"]),
                                       float(seq_ancla), float(seq_actual),
                                       float(delta[0]), float(delta[1]),
                                       float(delta[2]))
        try:
            conn.sendall(paquete)
            salida_icp["enviados"] += 1
        except OSError:
            print("[ICP->Simulink] Desconectado", flush=True)
            try:
                conn.close()
            except OSError:
                pass
            salida_icp["conn"] = None


# ============================================================
# 4. ENTRADA LICP -> ICP -> POSE
# ============================================================

def servidor_lidar(puerto, cliente_pose, escritor_csv):
    odom = Odometry()
    servidor = crear_servidor(puerto)
    servidor.settimeout(0.5)
    print(f"[LiDAR] Escuchando escaneos LICP en {puerto}", flush=True)
    paquetes = 0
    while not detener.is_set():
        try:
            conn, direccion = servidor.accept()
        except socket.timeout:
            continue
        except OSError:
            break
        print(f"[LiDAR] CONECTADO: {direccion}", flush=True)
        conn.settimeout(0.5)
        buffer = bytearray()
        ultima_seq = None
        saltos = 0
        with conn:
            while not detener.is_set():
                try:
                    datos = conn.recv(65536)
                except socket.timeout:
                    continue
                except OSError:
                    break
                if not datos:
                    break
                buffer.extend(datos)
                while len(buffer) >= FORMATO_LIDAR.size:
                    indice = buffer.find(LIDAR_MAGIC)
                    if indice < 0:
                        del buffer[:-3]
                        break
                    if indice:
                        del buffer[:indice]
                    if len(buffer) < FORMATO_LIDAR.size:
                        break
                    _, secuencia, n = FORMATO_LIDAR.unpack_from(buffer)
                    if not (1 <= n <= 4096):
                        del buffer[:4]
                        continue
                    longitud = FORMATO_LIDAR.size + 12 * n
                    if len(buffer) < longitud:
                        break
                    floats = np.frombuffer(bytes(buffer[FORMATO_LIDAR.size:longitud]),
                                           dtype="<f4")
                    del buffer[:longitud]
                    dist, head, quality = floats[:n], floats[n:2*n], floats[2*n:3*n]
                    paquetes += 1

                    if ultima_seq is not None:
                        salto = (int(secuencia) - ultima_seq) % (2**32)
                        if 1 < salto < 2**31:
                            saltos += salto - 1
                    ultima_seq = int(secuencia)

                    if DIAGNOSTICO_LIDAR and paquetes % 15 == 0:
                        cerca = (dist > 0.15) & (dist < 1.0)
                        if np.any(cerca):
                            i = np.flatnonzero(cerca)[np.argmin(dist[cerca])]
                            print(f"[DIAG] mas cercano: r={dist[i]:.2f} m  "
                                  f"head={np.degrees(head[i]):6.1f} deg  "
                                  f"quality={quality[i]:.2f}", flush=True)

                    odom.process(secuencia, dist, head, quality)

                    if (ENVIAR_A_SIMULINK and odom.evento == 'match'
                            and odom.match_seq_ancla is not None):
                        enviar_icp(odom.match_seq_ancla, odom.match_seq, odom.match_delta)

                    x, y, th = map(float, odom.pose_salida)
                    if cliente_pose is not None:
                        cliente_pose.publicar(x, y, th)
                    if escritor_csv is not None and odom.evento is not None:
                        escritor_csv.writerow([f"{time.time():.4f}", int(secuencia),
                                               f"{x:.5f}", f"{y:.5f}", f"{th:.5f}",
                                               odom.evento, odom.consecutive_rejects])

                    if paquetes % IMPRIMIR_CADA == 0:
                        print(f"[seq={secuencia}] X={x:+.3f} Y={y:+.3f} "
                              f"th={np.degrees(th):+6.1f}deg | rech={odom.rejected} "
                              f"reanc={odom.reanclajes} saltos={saltos} | "
                              f"pose->{'OK' if cliente_pose and cliente_pose.conectado else '--'} "
                              f"simulink->{'OK' if salida_icp['conn'] else '--'} | "
                              f"{odom.status[:60]}", flush=True)
        print("[LiDAR] Desconectado; se reinicia la odometria al reconectar", flush=True)
        odom = Odometry()
    servidor.close()


# ============================================================
# 5. PROGRAMA PRINCIPAL
# ============================================================

def main():
    print("=" * 65)
    print("LIDAR ODOMETRY - QCar 1 (ICP point-to-line + Huber)")
    _p = preprocess(np.array([1.0, 1.0]), np.deg2rad([90.0, 0.0]), np.ones(2), qmin=0.0)
    print(f"LiDAR: HEAD0={LIDAR_HEAD0_DEG:+.0f} deg, SENTIDO={LIDAR_SENTIDO:+d} | "
          f"head=90 -> ({_p[0,0]:+.2f},{_p[0,1]:+.2f}) debe ser (+0.00,+1.00) FRENTE")
    print(f"Pose -> {DESTINO_POSE[0]}:{DESTINO_POSE[1]} <3d>" if ENVIAR_POSE else "Pose: no se envia")
    print("=" * 65)

    if ENVIAR_A_SIMULINK:
        threading.Thread(target=servidor_salida_icp, args=(PUERTO_ICP_SIMULINK,),
                         daemon=True).start()
    cliente = ClientePose(DESTINO_POSE) if ENVIAR_POSE else None

    archivo = None
    escritor = None
    if GUARDAR_CSV:
        archivo = open(ARCHIVO_CSV, "w", newline="", encoding="utf-8", buffering=1)  # linea a linea
        escritor = csv.writer(archivo)
        escritor.writerow(["t_unix", "seq", "x", "y", "theta", "evento", "perdidos"])

    try:
        servidor_lidar(PUERTO_LIDAR, cliente, escritor)
    except KeyboardInterrupt:
        print("\nDetenido por el usuario.")
    finally:
        detener.set()
        if archivo is not None:
            archivo.close()
            print(f"[CSV] {ARCHIVO_CSV} guardado")


if __name__ == "__main__":
    main()