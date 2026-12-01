"""
QCar 1 - Generador de mapa de grafos de la pista usando VICON

Uso:
    python qcar_map.py                      -> graba en vivo desde VICON
    python qcar_map.py --reprocesar X.csv   -> reconstruye el mapa desde un
                                               crudo ya grabado (sin manejar)

Flujo en vivo:
    1. Maneja el coche por TODOS los carriles, en el sentido de circulacion,
       tratando de ir centrado en el carril y siempre hacia adelante.
    2. Tecla P : pausa / reanuda la grabacion (para reacomodar el coche sin
       ensuciar el mapa). Al reanudar NO se une con lo anterior.
    3. Cierra la ventana (o tecla Q, o Ctrl+C) -> se construye el mapa limpio, se guarda y se muestra.

Archivos de salida (prefijo configurable con --salida):
    qcar_map_raw_<fecha>.csv   trayectoria cruda (t, x, y, theta, segmento)
    qcar_map.json              mapa completo (parametros + nodos + edges)
    qcar_map_nodos.csv         id, x, y, theta, kappa, d_cruce, pasadas
    qcar_map_edges.csv         origen, destino, longitud

Convencion: theta 0 hacia +Y, positivo a la izquierda (igual que VICON).
"""

import argparse
import csv
import json
import math
import queue
import socket
import struct
import threading
import time

from collections import deque

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.patches import Polygon


# ============================================================
# 1. CONFIGURACION
# ============================================================

HOST = "0.0.0.0"
PUERTO_VICON = 18004
FORMATO_POSE = struct.Struct("<3d")        # [x, y, theta] en double

# --- Geometria (fija) ---
ANCHO_COCHE = 0.21          # [m]
LARGO_COCHE = 0.40          # [m] solo para dibujar el rectangulo
ANCHO_CARRIL = 0.36         # [m]

# --- Construccion del mapa ---
PASO_NODOS = 0.05           # [m] separacion entre nodos
RADIO_FUSION = 0.12         # [m] desviacion lateral maxima respecto a un nodo
                            #     existente (con rumbo parecido) para que se
                            #     considere el MISMO lugar. Debe ser menor
                            #     que ANCHO_CARRIL / 2.
RUMBO_FUSION_DEG = 30.0     # [deg] diferencia maxima de rumbo para fusionar
                            #     (evita unir el carril contrario o un cruce)
SALTO_MAX = 0.30            # [m] salto entre muestras que corta el segmento

# --- Visualizacion ---
ACTUALIZACION_MS = 100
TIMEOUT_DATOS = 1.0
LIMITE_VALIDO = 10.0        # [m] muestras con |x| o |y| mayor se descartan


# ============================================================
# 2. FUNCIONES MATEMATICAS
# ============================================================

def wrap_pi(a):
    return math.atan2(math.sin(a), math.cos(a))


def esquinas_coche(x, y, theta):
    """Rectangulo del coche. theta: 0 hacia +Y, positivo a la izquierda."""
    h = theta + math.pi / 2                 # rumbo matematico
    c, s = math.cos(h), math.sin(h)
    a, b = LARGO_COCHE / 2, ANCHO_COCHE / 2
    locales = [(a, b), (a, -b), (-a, -b), (-a, b)]
    return [(x + c * u - s * v, y + s * u + c * v) for u, v in locales]


# ============================================================
# 3. CONSTRUCCION DEL MAPA
# ============================================================

def remuestrear(puntos, paso):
    """
    puntos: lista de (x, y, segmento). Devuelve lista de segmentos, cada uno
    un arreglo Nx2 con puntos separados exactamente 'paso' metros.
    El ruido con el coche detenido no genera puntos.
    """
    segmentos = []
    actual = []
    ultimo = None
    previo = None
    seg_previo = None

    for x, y, seg in puntos:
        p = np.array([x, y], dtype=float)
        corte = (
            seg != seg_previo
            or (previo is not None and np.linalg.norm(p - previo) > SALTO_MAX)
        )
        if corte:
            if len(actual) >= 3:
                segmentos.append(np.array(actual))
            actual = [p]
            ultimo = p
        else:
            while True:
                d = np.linalg.norm(p - ultimo)
                if d < paso:
                    break
                ultimo = ultimo + (p - ultimo) * (paso / d)
                actual.append(ultimo)
        previo = p
        seg_previo = seg

    if len(actual) >= 3:
        segmentos.append(np.array(actual))
    return segmentos


def rumbos(seg):
    """Rumbo matematico (tangente de la trayectoria) en cada punto."""
    d = np.empty_like(seg)
    d[1:-1] = seg[2:] - seg[:-2]
    d[0] = seg[1] - seg[0]
    d[-1] = seg[-1] - seg[-2]
    return np.arctan2(d[:, 1], d[:, 0])


class Mapa:
    def __init__(self, paso=PASO_NODOS, radio=RADIO_FUSION,
                 rumbo_deg=RUMBO_FUSION_DEG):
        self.paso = paso
        self.radio = radio
        self.rumbo_max = math.radians(rumbo_deg)
        self.xy = []            # posicion de cada nodo
        self.h = []             # rumbo matematico de cada nodo
        self.n = []             # numero de pasadas por el nodo
        self.suc = []           # sucesores (set) de cada nodo

    # ---------- utilidades ----------
    def _nuevo(self, p, h):
        self.xy.append(np.array(p, dtype=float))
        self.h.append(float(h))
        self.n.append(1)
        self.suc.append(set())
        return len(self.xy) - 1

    def _cercano(self, p, h):
        """
        Nodo existente que representa el mismo lugar que p: rumbo parecido,
        desviacion lateral <= radio y casi a la misma altura a lo largo del
        carril (asi dos pasadas con distinto centrado caen en el mismo nodo).
        """
        if not self.xy:
            return None
        d = p - np.array(self.xy)
        hn = np.array(self.h)
        lon = d[:, 0] * np.cos(hn) + d[:, 1] * np.sin(hn)
        lat = -d[:, 0] * np.sin(hn) + d[:, 1] * np.cos(hn)
        dh = np.abs(np.arctan2(np.sin(hn - h), np.cos(hn - h)))
        costo = lon ** 2 + 0.25 * lat ** 2
        costo[(np.abs(lon) > 0.75 * self.paso) | (np.abs(lat) > self.radio)
              | (dh > self.rumbo_max)] = np.inf
        i = int(np.argmin(costo))
        return i if np.isfinite(costo[i]) else None

    def _alcanzable(self, a, b, saltos=3):
        frontera = {a}
        for _ in range(saltos):
            frontera = set().union(*(self.suc[i] for i in frontera))
            if b in frontera:
                return True
            if not frontera:
                break
        return False

    def _conectar(self, a, b):
        if a is None or a == b:
            return
        if np.linalg.norm(self.xy[a] - self.xy[b]) > 2 * (self.radio + self.paso):
            return
        if b in self.suc[a] or self._alcanzable(a, b):
            return
        self.suc[a].add(b)

    def _refinar(self, i, p, h):
        """Promedia el nodo con la nueva pasada (solo lateralmente)."""
        hn = self.h[i]
        normal = np.array([-math.sin(hn), math.cos(hn)])
        lateral = float(np.dot(p - self.xy[i], normal))
        self.n[i] += 1
        self.xy[i] = self.xy[i] + normal * (lateral / self.n[i])
        self.h[i] = wrap_pi(hn + wrap_pi(h - hn) / self.n[i])

    # ---------- construccion ----------
    def agregar_segmento(self, seg):
        hs = rumbos(seg)
        actual = None

        for p, h in zip(seg, hs):
            cand = self._cercano(p, h)

            if cand is None:
                nuevo = self._nuevo(p, h)
                self._conectar(actual, nuevo)
                actual = nuevo

            elif cand == actual:
                self._refinar(cand, p, h)      # aun junto al mismo nodo

            else:
                # Lugar ya visitado: se reutiliza el nodo existente
                self._refinar(cand, p, h)
                self._conectar(actual, cand)
                actual = cand

    def suavizar(self, iteraciones=15):
        """
        Suaviza los nodos a lo largo de la cadena (quita el zigzag que deja
        promediar pasadas con distinto centrado) y recalcula su rumbo.
        Las bifurcaciones y los extremos no se mueven.
        """
        n = len(self.xy)
        pred = [[] for _ in range(n)]
        for a, sucesores in enumerate(self.suc):
            for b in sucesores:
                pred[b].append(a)
        simples = [i for i in range(n)
                   if len(pred[i]) == 1 and len(self.suc[i]) == 1]

        for _ in range(iteraciones):
            nuevo = {}
            for i in simples:
                a, b = pred[i][0], next(iter(self.suc[i]))
                nuevo[i] = 0.5 * self.xy[i] + 0.25 * (self.xy[a] + self.xy[b])
            for i, p in nuevo.items():
                self.xy[i] = p

        for i in range(n):
            a = pred[i][0] if len(pred[i]) == 1 else i
            b = next(iter(self.suc[i])) if len(self.suc[i]) == 1 else i
            if a != b:
                d = self.xy[b] - self.xy[a]
                self.h[i] = math.atan2(d[1], d[0])

    def curvaturas(self, kappa_max=3.0, iteraciones=3):
        """
        Curvatura del carril en cada nodo [1/m]. Positiva = curva a la
        izquierda. Sirve como prealimentacion del steering en el control.
        """
        n = len(self.xy)
        pred = [[] for _ in range(n)]
        for a, sucesores in enumerate(self.suc):
            for b in sucesores:
                pred[b].append(a)

        k = np.zeros(n)
        for i in range(n):
            a = pred[i][0] if len(pred[i]) == 1 else i
            b = next(iter(self.suc[i])) if len(self.suc[i]) == 1 else i
            ds = (np.linalg.norm(self.xy[i] - self.xy[a])
                  + np.linalg.norm(self.xy[b] - self.xy[i]))
            if ds > 1e-6:
                k[i] = wrap_pi(self.h[b] - self.h[a]) / ds

        k = np.clip(k, -kappa_max, kappa_max)
        for _ in range(iteraciones):
            nuevo = k.copy()
            for i in range(n):
                if len(pred[i]) == 1 and len(self.suc[i]) == 1:
                    nuevo[i] = 0.5 * k[i] + 0.25 * (
                        k[pred[i][0]] + k[next(iter(self.suc[i]))])
            k = nuevo
        return k

    def distancia_a_cruce(self):
        """
        Distancia [m], medida a lo largo del grafo, de cada nodo a la
        bifurcacion o union mas cercana. Sirve para que el asistente de
        carril sea mas tolerante dentro de las intersecciones.
        """
        import heapq
        n = len(self.xy)
        vecinos = [[] for _ in range(n)]
        entradas = [0] * n
        for a, b, l in self.edges():
            vecinos[a].append((b, l))
            vecinos[b].append((a, l))
            entradas[b] += 1

        dist = [float("inf")] * n
        cola = []
        for i in range(n):
            if len(self.suc[i]) > 1 or entradas[i] > 1:
                dist[i] = 0.0
                heapq.heappush(cola, (0.0, i))
        while cola:
            d, i = heapq.heappop(cola)
            if d > dist[i]:
                continue
            for j, l in vecinos[i]:
                if d + l < dist[j]:
                    dist[j] = d + l
                    heapq.heappush(cola, (d + l, j))
        return [min(d, 99.0) for d in dist]

    # ---------- salida ----------
    def edges(self):
        lista = []
        for a, sucesores in enumerate(self.suc):
            for b in sorted(sucesores):
                lista.append((a, b, float(np.linalg.norm(self.xy[b] - self.xy[a]))))
        return lista

    def resumen(self):
        e = self.edges()
        entradas = [0] * len(self.xy)
        for _, b, _ in e:
            entradas[b] += 1
        return {
            "nodos": len(self.xy),
            "edges": len(e),
            "longitud_m": sum(l for _, _, l in e),
            "sin_salida": [i for i, s in enumerate(self.suc) if not s],
            "sin_entrada": [i for i, k in enumerate(entradas) if k == 0],
            "bifurcaciones": [i for i, s in enumerate(self.suc) if len(s) > 1],
        }


def construir_mapa(puntos, paso, radio, rumbo_deg):
    mapa = Mapa(paso, radio, rumbo_deg)
    for seg in remuestrear(puntos, paso):
        mapa.agregar_segmento(seg)
    mapa.suavizar()
    return mapa


# ============================================================
# 4. ARCHIVOS
# ============================================================

def guardar_crudo(archivo, crudo):
    with open(archivo, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["t", "x", "y", "theta", "segmento"])
        w.writerows(crudo)
    print(f"[CSV] {archivo}: {len(crudo)} muestras crudas")


def leer_crudo(archivo):
    with open(archivo, newline="", encoding="utf-8") as f:
        return [(float(r["x"]), float(r["y"]), int(r["segmento"]))
                for r in csv.DictReader(f)]


def guardar_mapa(prefijo, mapa):
    nodos = [
        {"id": i,
         "x": round(float(p[0]), 4),
         "y": round(float(p[1]), 4),
         # theta en convencion VICON: 0 hacia +Y, positivo a la izquierda
         "theta": round(wrap_pi(h - math.pi / 2), 4),
         # curvatura del carril [1/m], positiva = curva a la izquierda
         "kappa": round(float(k), 4),
         # distancia por el grafo a la bifurcacion/union mas cercana [m]
         "d_cruce": round(float(dc), 3),
         "pasadas": n}
        for i, (p, h, n, k, dc) in enumerate(zip(mapa.xy, mapa.h, mapa.n,
                                                 mapa.curvaturas(),
                                                 mapa.distancia_a_cruce()))
    ]
    edges = [{"origen": a, "destino": b, "longitud": round(l, 4)}
             for a, b, l in mapa.edges()]

    with open(f"{prefijo}.json", "w", encoding="utf-8") as f:
        json.dump({
            "parametros": {
                "paso_nodos_m": mapa.paso,
                "radio_fusion_m": mapa.radio,
                "ancho_carril_m": ANCHO_CARRIL,
                "ancho_coche_m": ANCHO_COCHE,
                "convencion_theta": "0 hacia +Y, positivo a la izquierda",
            },
            "nodos": nodos,
            "edges": edges,
        }, f, indent=1)

    with open(f"{prefijo}_nodos.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["id", "x", "y", "theta", "kappa", "d_cruce", "pasadas"])
        w.writeheader()
        w.writerows(nodos)

    with open(f"{prefijo}_edges.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["origen", "destino", "longitud"])
        w.writeheader()
        w.writerows(edges)

    print(f"[MAPA] {prefijo}.json, {prefijo}_nodos.csv, {prefijo}_edges.csv")


# ============================================================
# 5. FIGURA DEL MAPA FINAL
# ============================================================

def mostrar_mapa(mapa, puntos, archivo_png=None):
    r = mapa.resumen()
    fig, ax = plt.subplots(figsize=(10, 9))
    try:
        fig.canvas.manager.set_window_title("QCar - Mapa de grafos")
    except (AttributeError, NotImplementedError):
        pass

    if puntos:
        crudo = np.array([(x, y) for x, y, _ in puntos])
        ax.plot(crudo[:, 0], crudo[:, 1], ".", color="0.85", markersize=1,
                label="Trayectoria cruda", zorder=1)

    if mapa.xy:
        xy = np.array(mapa.xy)
        e = mapa.edges()
        if e:
            a = np.array([xy[i] for i, _, _ in e])
            b = np.array([xy[j] for _, j, _ in e])
            ax.quiver(a[:, 0], a[:, 1], b[:, 0] - a[:, 0], b[:, 1] - a[:, 1],
                      angles="xy", scale_units="xy", scale=1, width=0.0025,
                      color="tab:blue", zorder=2)
        ax.plot(xy[:, 0], xy[:, 1], "o", color="black", markersize=2.5,
                label=f"Nodos ({r['nodos']})", zorder=3)
        zona = np.array(mapa.distancia_a_cruce()) < 0.60
        if zona.any():
            ax.plot(xy[zona, 0], xy[zona, 1], "o", color="gold", markersize=7,
                    alpha=0.5, label="Zona de interseccion (tolerante)",
                    zorder=2.5)

        for clave, color, texto in (
                ("bifurcaciones", "tab:green", "Bifurcacion"),
                ("sin_salida", "red", "Sin salida"),
                ("sin_entrada", "orange", "Sin entrada")):
            if r[clave]:
                q = xy[r[clave]]
                ax.plot(q[:, 0], q[:, 1], "o", color=color, markersize=8,
                        markerfacecolor="none", markeredgewidth=2,
                        label=f"{texto} ({len(r[clave])})", zorder=4)

    ax.set_title(f"Mapa de la pista: {r['nodos']} nodos, {r['edges']} edges, "
                 f"{r['longitud_m']:.1f} m de carril")
    ax.set_xlabel("X [m]")
    ax.set_ylabel("Y [m]")
    ax.grid(True, alpha=0.4)
    ax.set_aspect("equal", adjustable="datalim")
    ax.legend(loc="upper right", fontsize=8)

    if archivo_png:
        try:
            fig.savefig(archivo_png, dpi=150)
            print(f"[PNG] {archivo_png}")
        except OSError as e:
            print(f"[PNG] No se pudo guardar {archivo_png} "
                  f"(esta abierta en otro programa?): {e}")
    plt.show()


def terminar(puntos, args):
    if len(puntos) < 10:
        print("No hay suficientes muestras para construir un mapa.")
        return
    mapa = construir_mapa(puntos, args.paso, args.radio, args.rumbo)
    r = mapa.resumen()
    print(f"\nMAPA: {r['nodos']} nodos, {r['edges']} edges, "
          f"{r['longitud_m']:.2f} m")
    print(f"  bifurcaciones: {len(r['bifurcaciones'])}   "
          f"sin salida: {len(r['sin_salida'])}   "
          f"sin entrada: {len(r['sin_entrada'])}")
    if r["sin_salida"]:
        print("  (un nodo 'sin salida' es un tramo que no se cerro: "
              "ahi termino la grabacion o falto volver a un carril ya mapeado)")
    guardar_mapa(args.salida, mapa)
    mostrar_mapa(mapa, puntos, f"{args.salida}.png")


# ============================================================
# 6. GRABACION EN VIVO
# ============================================================

cola = queue.Queue(maxsize=5000)
detener = threading.Event()


def servidor_vicon(puerto):
    try:
        servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        servidor.bind((HOST, puerto))
        servidor.listen(1)
        servidor.settimeout(1.0)
    except OSError as e:
        print(f"[VICON] Error de puerto: {e}")
        return

    print(f"[VICON] Escuchando puerto {puerto}")

    while not detener.is_set():
        try:
            conn, direccion = servidor.accept()
        except socket.timeout:
            continue
        except OSError:
            break

        print(f"[VICON] CONECTADO: {direccion}")
        conn.settimeout(1.0)
        buffer = bytearray()

        try:
            while not detener.is_set():
                try:
                    datos = conn.recv(4096)
                except socket.timeout:
                    continue
                if not datos:
                    break
                buffer.extend(datos)
                while len(buffer) >= FORMATO_POSE.size:
                    x, y, theta = FORMATO_POSE.unpack(
                        bytes(buffer[:FORMATO_POSE.size]))
                    del buffer[:FORMATO_POSE.size]
                    try:
                        cola.put_nowait((x, y, theta, time.monotonic()))
                    except queue.Full:
                        pass
        except OSError as e:
            print(f"[VICON] Conexion: {e}")
        finally:
            conn.close()
            print("[VICON] Desconectado")

    servidor.close()


def grabar(args):
    crudo = []                  # (t, x, y, theta, segmento)
    estado = {"pausa": False, "segmento": 0, "pose": None, "tiempo": None,
              "descartadas": 0, "t0": None}
    hist_x, hist_y = [], []     # con NaN entre segmentos para cortar la linea

    fig, ax = plt.subplots(figsize=(10, 9))
    try:
        fig.canvas.manager.set_window_title("QCar - Grabacion del mapa")
    except (AttributeError, NotImplementedError):
        pass

    linea, = ax.plot([], [], color="tab:blue", linewidth=1.5,
                     label="Trayectoria")
    coche = Polygon([(0, 0)] * 4, closed=True, facecolor="black",
                    edgecolor="black", alpha=0.6, label="QCar", zorder=3)
    frente, = ax.plot([], [], color="orange", linewidth=3, zorder=4,
                      label="Frente")
    ax.add_patch(coche)
    coche.set_visible(False)

    texto = ax.text(0.02, 0.02, "Esperando VICON...", transform=ax.transAxes,
                    fontsize=9, verticalalignment="bottom", family="monospace",
                    bbox=dict(facecolor="white", alpha=0.85, edgecolor="none"))

    ax.set_title("Grabando mapa  |  P: pausa/reanuda  |  "
                 "cerrar ventana: terminar")
    ax.set_xlabel("X [m]")
    ax.set_ylabel("Y [m]")
    ax.set_xlim(-2, 2)
    ax.set_ylim(-2, 2)
    ax.grid(True, alpha=0.4)
    ax.set_aspect("equal", adjustable="box")
    ax.legend(loc="upper right", fontsize=8)

    def tecla(evento):
        if evento.key in ("p", "P", " "):
            estado["pausa"] = not estado["pausa"]
            if not estado["pausa"]:
                estado["segmento"] += 1
                hist_x.append(float("nan"))
                hist_y.append(float("nan"))
            print("[GRABACION]", "PAUSADA" if estado["pausa"] else "REANUDADA")

    fig.canvas.mpl_connect("key_press_event", tecla)

    def actualizar(_):
        while True:
            try:
                x, y, theta, ts = cola.get_nowait()
            except queue.Empty:
                break

            if not (all(math.isfinite(v) for v in (x, y, theta))
                    and abs(x) <= LIMITE_VALIDO and abs(y) <= LIMITE_VALIDO):
                estado["descartadas"] += 1
                continue

            estado["pose"] = (x, y, theta)
            estado["tiempo"] = ts
            if estado["pausa"]:
                continue

            if estado["t0"] is None:
                estado["t0"] = ts
            crudo.append((round(ts - estado["t0"], 4), x, y, theta,
                          estado["segmento"]))
            # para dibujar no hace falta cada muestra
            if (not hist_x or math.isnan(hist_x[-1])
                    or math.hypot(x - hist_x[-1], y - hist_y[-1]) > 0.01):
                hist_x.append(x)
                hist_y.append(y)

        if estado["pose"] is None:
            return

        x, y, theta = estado["pose"]
        linea.set_data(hist_x, hist_y)
        edad = time.monotonic() - estado["tiempo"]

        if edad <= TIMEOUT_DATOS:
            esq = esquinas_coche(x, y, theta)
            coche.set_xy(esq)
            coche.set_visible(True)
            frente.set_data([esq[0][0], esq[1][0]], [esq[0][1], esq[1][1]])
            info = f"X: {x:+.3f} m\nY: {y:+.3f} m\nTheta: {theta:+.3f} rad"
        else:
            coche.set_visible(False)
            frente.set_data([], [])
            info = f"SIN DATOS DE VICON ({edad:.1f} s)"

        info += f"\nMuestras: {len(crudo)}"
        if estado["descartadas"]:
            info += f"\nDescartadas: {estado['descartadas']}"
        if estado["pausa"]:
            info += "\n*** PAUSA ***"
        texto.set_text(info)
        coche.set_facecolor("red" if estado["pausa"] else "black")

        xs = [v for v in hist_x if not math.isnan(v)] + [x]
        ys = [v for v in hist_y if not math.isnan(v)] + [y]
        m = 0.5
        ax.set_xlim(min(xs) - m, max(xs) + m)
        ax.set_ylim(min(ys) - m, max(ys) + m)

    threading.Thread(target=servidor_vicon, args=(args.puerto,),
                     daemon=True).start()

    animacion = FuncAnimation(fig, actualizar, interval=ACTUALIZACION_MS,
                              blit=False, cache_frame_data=False)
    try:
        plt.show()
    except KeyboardInterrupt:
        print("\n[GRABACION] Ctrl+C: terminando y construyendo el mapa...")
    finally:
        detener.set()
        try:
            if animacion.event_source is not None:
                animacion.event_source.stop()
            plt.close(fig)
        except Exception:
            pass        # la limpieza de la ventana nunca debe impedir guardar

    if crudo:
        guardar_crudo(f"{args.salida}_raw_{time.strftime('%Y%m%d_%H%M%S')}.csv",
                      crudo)
    return [(x, y, seg) for _, x, y, _, seg in crudo]


# ============================================================
# 7. PROGRAMA PRINCIPAL
# ============================================================

def main():
    ap = argparse.ArgumentParser(description="Mapa de grafos de la pista QCar")
    ap.add_argument("--reprocesar", metavar="CSV",
                    help="reconstruir el mapa desde un crudo ya grabado")
    ap.add_argument("--salida", default="qcar_map",
                    help="prefijo de los archivos de salida")
    ap.add_argument("--puerto", type=int, default=PUERTO_VICON)
    ap.add_argument("--paso", type=float, default=PASO_NODOS,
                    help="separacion entre nodos [m]")
    ap.add_argument("--radio", type=float, default=RADIO_FUSION,
                    help="radio para fusionar pasadas repetidas [m]")
    ap.add_argument("--rumbo", type=float, default=RUMBO_FUSION_DEG,
                    help="diferencia maxima de rumbo para fusionar [deg]")
    args = ap.parse_args()

    print("=" * 60)
    print("QCAR 1 - MAPA DE GRAFOS DE LA PISTA (VICON)")
    print("=" * 60)

    if args.reprocesar:
        puntos = leer_crudo(args.reprocesar)
        print(f"[CSV] {args.reprocesar}: {len(puntos)} muestras")
    else:
        puntos = grabar(args)

    terminar(puntos, args)


if __name__ == "__main__":
    main()