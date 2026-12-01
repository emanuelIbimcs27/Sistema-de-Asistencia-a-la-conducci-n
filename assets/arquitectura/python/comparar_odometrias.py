"""
QCar 1 - Comparador de odometrias contra VICON
==============================================
Solo RECIBE poses y calcula el error respecto a VICON. No calcula
ninguna odometria.

Fuentes (todas envian <3d> [x, y, theta]):
  VICON  18004  (Simulink)             referencia
  LiDAR  18000  (lidar_odometry.py)    se conecta solo a este puerto
  Wheel  18003  (Simulink)
  EKF    18005  (Simulink, ekf_fusion v5)
"""

import socket
import struct
import threading
import queue
import time
import math
import csv

from collections import deque

import numpy as np
import matplotlib.pyplot as plt

from matplotlib.animation import FuncAnimation



# ============================================================
# 1. CONFIGURACION GENERAL
# ============================================================

HOST = "0.0.0.0"

# Puertos TCP de las odometrias
PUERTOS = {
    "VICON": 18004,
    "LiDAR": 18000,   # lidar_odometry.py (pose ICP)
    "Wheel": 18003,
    "EKF": 18005,
}

COLORES = {
    "VICON": "black",
    "LiDAR": "red",
    "Wheel": "green",
    "EKF": "darkviolet",
}

ODOMETRIAS_EVALUADAS = (
    "LiDAR",
    "Wheel",
    "EKF",
)

# Todos los Stream Client de pose deben enviar
# exactamente tres doubles:
# [x, y, theta]
FORMATO_POSE = struct.Struct("<3d")

MAX_PUNTOS = 6000
TIMEOUT_DATOS = 1.0
ACTUALIZACION_MS = 100

# Comparacion aproximada por tiempo de recepcion
TOLERANCIA_S = 0.15
ESPERA_SINCRONIZACION = 0.20

# Convenciones angulares:
# Y = theta 0 hacia +Y, positivo a la izquierda
# X = theta 0 hacia +X, positivo antihorario
# None = convencion no verificada
CONVENCION = {
    "VICON": "Y",
    "LiDAR": "Y",     # lidar_odometry.py: theta 0 -> +Y, + izquierda
    "Wheel": "Y",
    "EKF": "Y",
}

EVALUAR_POSICION_SIN_HEADING = True

# False: dibujar coordenadas originales
# True: restar el origen individual para visualizar
ALINEAR_ORIGEN_GRAFICAS = False

GUARDAR_CSV = True

# Si el EKF diverge, impedir que valores enormes
# destruyan visualmente la escala de las graficas.
# No modifica las mediciones ni su evaluacion;
# solo limita la visualizacion.
LIMITE_VISUAL_COORD = 20.0

# Distancia utilizada para dibujar la flecha
LONGITUD_ORIENTACION = 0.20



# ============================================================
# 2. ESTADO COMPARTIDO
# ============================================================

cola = queue.Queue(maxsize=5000)
detener = threading.Event()

trayectorias = {}

for nombre in PUERTOS:
    trayectorias[nombre] = {
        "x": deque(maxlen=MAX_PUNTOS),
        "y": deque(maxlen=MAX_PUNTOS),
        "pose": None,
        "tiempo": None,
        "origen": None,
        "muestras": 0,
    }

historial_vicon = deque(maxlen=3000)
pendientes = deque(maxlen=1000)

evaluacion = {}

for nombre in ODOMETRIAS_EVALUADAS:
    evaluacion[nombre] = {
        "referencia": None,
        "registros": [],
        "error_actual": None,
        "error_angular": None,
        "rmse": None,
        "mae": None,
        "rmse_angular": None,
        "ex": None,
        "ey": None,
        "ultimo_evaluado": None,
        # trayectoria alineada a VICON (para la grafica de comparacion)
        "xa": deque(maxlen=MAX_PUNTOS),
        "ya": deque(maxlen=MAX_PUNTOS),
    }


# ============================================================
# 3. FUNCIONES MATEMATICAS
# ============================================================

def wrap_pi(theta):
    return math.atan2(
        math.sin(theta),
        math.cos(theta),
    )


def heading_matematico(theta, convencion):
    """
    Conversion a angulo convencional:
    0 hacia +X y positivo antihorario.
    """
    if convencion == "Y":
        return wrap_pi(theta + math.pi / 2)

    if convencion == "X":
        return wrap_pi(theta)

    return None


def rotar_2d(x, y, angulo):
    c = math.cos(angulo)
    s = math.sin(angulo)

    return (
        c * x - s * y,
        s * x + c * y,
    )



# ============================================================
# 4. COMUNICACION TCP
# ============================================================

def crear_servidor(puerto):
    servidor = socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM,
    )

    servidor.setsockopt(
        socket.SOL_SOCKET,
        socket.SO_REUSEADDR,
        1,
    )

    servidor.bind((HOST, puerto))
    servidor.listen(1)

    return servidor


def publicar_pose(nombre, x, y, theta):

    if not all(
        math.isfinite(v)
        for v in (x, y, theta)
    ):
        return

    muestra = (
        nombre,
        float(x),
        float(y),
        float(theta),
        time.monotonic(),
    )

    try:
        cola.put_nowait(muestra)

    except queue.Full:

        try:
            cola.get_nowait()
        except queue.Empty:
            pass

        try:
            cola.put_nowait(muestra)
        except queue.Full:
            pass


# ============================================================
# 5. SERVIDORES DE LAS ODOMETRIAS
# ============================================================

def servidor_grafica(nombre, puerto):

    try:
        servidor = crear_servidor(puerto)
        servidor.settimeout(1.0)

    except OSError as e:
        print(
            f"[{nombre}] Error de puerto: {e}"
        )
        return

    print(
        f"[{nombre}] Escuchando puerto {puerto}"
    )

    while not detener.is_set():

        try:
            conn, direccion = servidor.accept()

        except socket.timeout:
            continue

        except OSError:
            break

        print(
            f"[{nombre}] CONECTADO: {direccion}"
        )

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

                    paquete = bytes(
                        buffer[:FORMATO_POSE.size]
                    )

                    del buffer[:FORMATO_POSE.size]

                    x, y, theta = (
                        FORMATO_POSE.unpack(paquete)
                    )

                    publicar_pose(
                        nombre,
                        x,
                        y,
                        theta
                    )

        except OSError as e:
            print(
                f"[{nombre}] Conexion: {e}"
            )

        finally:
            conn.close()

            print(
                f"[{nombre}] Desconectado"
            )

    servidor.close()



# ============================================================
# 6. CALCULO DE ERRORES RESPECTO A VICON
# ============================================================

def agregar_referencia_vicon(
    t,
    x,
    y,
    theta
):

    historial_vicon.append(
        (t, x, y, theta)
    )


def buscar_vicon(t):

    if not historial_vicon:
        return None

    muestra = min(
        historial_vicon,
        key=lambda m: abs(
            m[0] - t
        )
    )

    desfase = abs(
        muestra[0] - t
    )

    if desfase > TOLERANCIA_S:
        return None

    return muestra, desfase


def evaluar_pose(
    nombre,
    x,
    y,
    theta,
    t
):
    """
    Comparacion aproximada con VICON por
    tiempo de llegada de los datos.

    Se alinean posiciones iniciales.
    Se alinea orientacion solamente cuando
    conocemos las convenciones angulares.
    """

    coincidencia = buscar_vicon(t)

    if coincidencia is None:
        return False

    real, desfase = coincidencia

    _, xv, yv, tv = real

    info = evaluacion[nombre]
    conv = CONVENCION[nombre]

    heading_vicon = heading_matematico(
        tv,
        CONVENCION["VICON"]
    )

    heading_est = heading_matematico(
        theta,
        conv
    )

    # --------------------------------------------
    # ALINEACION INICIAL
    # --------------------------------------------

    if info["referencia"] is None:

        if heading_est is not None:

            alfa = wrap_pi(
                heading_vicon
                - heading_est
            )

        else:

            if not EVALUAR_POSICION_SIN_HEADING:
                return True

            alfa = 0.0

        info["referencia"] = {
            "xe0": x,
            "ye0": y,
            "xv0": xv,
            "yv0": yv,
            "alfa": alfa,
        }

        print(
            f"[ERROR {nombre}] "
            f"Referencia inicial establecida. "
            f"Rotacion="
            f"{math.degrees(alfa):.2f} deg"
        )

    ref = info["referencia"]

    dx = x - ref["xe0"]
    dy = y - ref["ye0"]

    dxr, dyr = rotar_2d(
        dx,
        dy,
        ref["alfa"]
    )

    xa = ref["xv0"] + dxr
    ya = ref["yv0"] + dyr

    # --------------------------------------------
    # ERROR DE POSICION
    # --------------------------------------------

    ex = xa - xv
    ey = ya - yv

    error_pos = math.hypot(
        ex,
        ey
    )

    # --------------------------------------------
    # ERROR ANGULAR
    # --------------------------------------------

    error_ang = None

    if heading_est is not None:

        heading_alineado = wrap_pi(
            heading_est + ref["alfa"]
        )

        error_ang = math.degrees(
            wrap_pi(
                heading_alineado
                - heading_vicon
            )
        )

    info["error_actual"] = error_pos
    info["error_angular"] = error_ang

    info["ex"] = ex
    info["ey"] = ey
    info["ultimo_evaluado"] = t
    info["xa"].append(xa)
    info["ya"].append(ya)

    info["registros"].append({
        "t": t,
        "x_estimado": x,
        "y_estimado": y,
        "theta_estimado": theta,
        "x_alineado": xa,
        "y_alineado": ya,
        "x_vicon": xv,
        "y_vicon": yv,
        "theta_vicon": tv,
        "ex": ex,
        "ey": ey,
        "error_pos": error_pos,
        "error_ang_deg": error_ang,
        "desfase_s": desfase,
    })

    # --------------------------------------------
    # RMSE Y MAE
    # --------------------------------------------

    registros = info["registros"]

    errores = np.array([
        r["error_pos"]
        for r in registros
    ])

    info["rmse"] = float(
        np.sqrt(
            np.mean(errores ** 2)
        )
    )

    info["mae"] = float(
        np.mean(
            np.abs(errores)
        )
    )

    angulares = [
        r["error_ang_deg"]
        for r in registros
        if r["error_ang_deg"] is not None
    ]

    if angulares:

        arr = np.array(angulares)

        info["rmse_angular"] = float(
            np.sqrt(
                np.mean(arr ** 2)
            )
        )

    return True


def procesar_pendientes():

    ahora = time.monotonic()

    restantes = deque(
        maxlen=1000
    )

    while pendientes:

        nombre, x, y, theta, t = (
            pendientes.popleft()
        )

        encontrado = evaluar_pose(
            nombre,
            x,
            y,
            theta,
            t
        )

        if not encontrado:

            edad = ahora - t

            if edad < ESPERA_SINCRONIZACION:

                restantes.append(
                    (
                        nombre,
                        x,
                        y,
                        theta,
                        t
                    )
                )

    pendientes.extend(
        restantes
    )


# ============================================================
# 7. GUARDAR RESULTADOS CSV
# ============================================================

def guardar_resultados():

    for nombre, info in evaluacion.items():

        registros = info["registros"]

        if not registros:
            continue

        archivo = (
            f"errores_{nombre.lower()}.csv"
        )

        with open(
            archivo,
            "w",
            newline="",
            encoding="utf-8"
        ) as f:

            escritor = csv.DictWriter(
                f,
                fieldnames=list(
                    registros[0].keys()
                )
            )

            escritor.writeheader()
            escritor.writerows(
                registros
            )

        print(
            f"[CSV] {archivo}: "
            f"{len(registros)} muestras"
        )



# ============================================================
# 8. INICIAR SERVIDORES
# ============================================================

def iniciar_servidores():

    print("=" * 65)
    print("QCAR 1 - COMPARACION DE ODOMETRIAS")
    print("REFERENCIA: VICON")
    for nombre, puerto in PUERTOS.items():
        print(f"  {nombre:<6} puerto {puerto}")
    print("=" * 65)

    for nombre, puerto in PUERTOS.items():

        threading.Thread(
            target=servidor_grafica,
            args=(nombre, puerto),
            daemon=True,
        ).start()

# ============================================================
# 9. GRAFICAS: 4 ODOMETRIAS + COMPARACION + TABLA DE ERRORES
# ============================================================

fig, axs = plt.subplots(
    2,
    3,
    figsize=(18, 9.5)
)

fig.suptitle(
    "QCar 1 - Comparacion de Odometrias "
    "(referencia: VICON)",
    fontsize=15,
    fontweight="bold"
)

try:
    fig.canvas.manager.set_window_title(
        "QCar - VICON / LiDAR / Wheel / EKF"
    )
except (AttributeError, NotImplementedError):
    pass


# Fila 1: VICON | LiDAR | Wheel
# Fila 2: EKF   | Comparacion | Tabla de errores
NOMBRES = [
    ("VICON", axs[0, 0]),
    ("LiDAR", axs[0, 1]),
    ("Wheel", axs[0, 2]),
    ("EKF", axs[1, 0]),
]

ax_comparacion = axs[1, 1]
ax_errores = axs[1, 2]
ax_errores.axis("off")

graficas = {}

for nombre, ax in NOMBRES:

    color = COLORES[nombre]

    trayectoria, = ax.plot(
        [],
        [],
        color=color,
        linewidth=2,
        label="Trayectoria"
    )

    robot, = ax.plot(
        [],
        [],
        "o",
        markersize=7,
        color=color,
        label="Posicion actual"
    )

    direccion, = ax.plot(
        [],
        [],
        color="orange",
        linewidth=2,
        label="Orientacion"
    )

    estado = ax.text(
        0.02,
        0.02,
        "Esperando datos...",
        transform=ax.transAxes,
        fontsize=8,
        verticalalignment="bottom",
        bbox=dict(
            facecolor="white",
            alpha=0.85,
            edgecolor="none"
        )
    )

    ax.set_title(
        "EKF ICP + IMU"
        if nombre == "EKF"
        else nombre
    )

    ax.set_xlabel("X [m]")
    ax.set_ylabel("Y [m]")

    ax.set_xlim(-2, 2)
    ax.set_ylim(-2, 2)

    ax.grid(True, alpha=0.4)

    ax.set_aspect(
        "equal",
        adjustable="box"
    )

    ax.legend(
        loc="upper right",
        fontsize=8
    )

    graficas[nombre] = {
        "ax": ax,
        "trayectoria": trayectoria,
        "robot": robot,
        "direccion": direccion,
        "estado": estado,
    }


# ------------------------------------------------------------
# COMPARACION CONJUNTA
# ------------------------------------------------------------

ax_comparacion.set_title(
    "Comparacion (alineadas a VICON)"
)

ax_comparacion.set_xlabel("X [m]")
ax_comparacion.set_ylabel("Y [m]")

ax_comparacion.set_xlim(-2, 2)
ax_comparacion.set_ylim(-2, 2)

ax_comparacion.grid(
    True,
    alpha=0.4
)

ax_comparacion.set_aspect(
    "equal",
    adjustable="box"
)

lineas_comparacion = {}

for nombre in PUERTOS:

    linea, = ax_comparacion.plot(
        [],
        [],
        color=COLORES[nombre],
        linewidth=2,
        label=nombre
    )

    lineas_comparacion[nombre] = linea

ax_comparacion.legend(
    loc="upper right",
    fontsize=8
)


# ------------------------------------------------------------
# DISTRIBUCION DE VENTANA
# ------------------------------------------------------------

fig.subplots_adjust(
    left=0.06,
    right=0.97,
    top=0.90,
    bottom=0.08,
    hspace=0.35,
    wspace=0.30
)

texto_errores = ax_errores.text(
    0.0,
    0.95,
    "Esperando datos para evaluar...",
    transform=ax_errores.transAxes,
    ha="left",
    va="top",
    fontsize=9,
    family="monospace"
)

fig.text(
    0.5,
    0.025,
    "Evaluacion aproximada por tiempo de llegada; "
    "requiere sincronizacion de adquisicion "
    "para resultados experimentales definitivos.",
    ha="center",
    fontsize=8,
    color="gray"
)


# ============================================================
# 10. PANEL DE ERRORES
# ============================================================

def actualizar_panel_errores():

    lineas = []

    lineas.append("ERRORES CONTRA VICON")
    lineas.append("")
    lineas.append(
        "ODOM.   ERROR  RMSE   MAE    ANG     N"
    )
    lineas.append(
        "        [m]    [m]    [m]    [deg]"
    )

    lineas.append("-" * 40)

    ahora = time.monotonic()

    for nombre in ODOMETRIAS_EVALUADAS:

        info = evaluacion[nombre]

        if info["rmse"] is None:

            lineas.append(
                f"{nombre:<7} esperando datos"
            )

            continue

        if (
            info["ultimo_evaluado"] is None
            or ahora - info["ultimo_evaluado"]
            > TIMEOUT_DATOS
        ):

            ep = "  ---"

        else:
            ep = (
                f'{info["error_actual"]:.3f}'
            )

        angular = (
            f'{info["error_angular"]:+6.1f}'
            if info["error_angular"] is not None
            else "   N/D"
        )

        lineas.append(
            f"{nombre:<7} "
            f"{ep:>5}  "
            f'{info["rmse"]:.3f}  '
            f'{info["mae"]:.3f} '
            f"{angular}  "
            f'{len(info["registros"]):>5}'
        )

        if info["rmse_angular"] is not None:
            lineas.append(
                f"        RMSE angular: "
                f'{info["rmse_angular"]:.2f} deg'
            )

    texto_errores.set_text(
        "\n".join(lineas)
    )


# ============================================================
# 11. FUNCIONES AUXILIARES DE VISUALIZACION
# ============================================================

def limites_validos(xs, ys):
    """
    Calcula limites para dibujar solo puntos que
    se encuentran dentro del rango de visualizacion.

    Evita que un EKF divergente obligue a alejar
    el zoom de todas las trayectorias.
    """

    validos = [
        (x, y)
        for x, y in zip(xs, ys)
        if (
            math.isfinite(x)
            and math.isfinite(y)
            and abs(x) <= LIMITE_VISUAL_COORD
            and abs(y) <= LIMITE_VISUAL_COORD
        )
    ]

    if not validos:
        return None

    vx, vy = zip(*validos)

    xmin = min(vx) - 0.3
    xmax = max(vx) + 0.3

    ymin = min(vy) - 0.3
    ymax = max(vy) + 0.3

    if xmax - xmin < 1.0:

        cx = (xmin + xmax) / 2

        xmin = cx - 0.5
        xmax = cx + 0.5

    if ymax - ymin < 1.0:

        cy = (ymin + ymax) / 2

        ymin = cy - 0.5
        ymax = cy + 0.5

    return xmin, xmax, ymin, ymax


def datos_para_grafica(xs, ys):
    """
    Los valores que exceden el rango permitido
    se representan como NaN para que Matplotlib
    no dibuje lineas gigantes.

    Los datos originales no se modifican.
    """

    xx = np.asarray(
        xs,
        dtype=np.float64
    ).copy()

    yy = np.asarray(
        ys,
        dtype=np.float64
    ).copy()

    invalidos = (
        ~np.isfinite(xx)
        | ~np.isfinite(yy)
        | (np.abs(xx) > LIMITE_VISUAL_COORD)
        | (np.abs(yy) > LIMITE_VISUAL_COORD)
    )

    xx[invalidos] = np.nan
    yy[invalidos] = np.nan

    return xx, yy


# ============================================================
# 12. ACTUALIZAR GRAFICAS Y ERRORES
# ============================================================

def actualizar(_):

    procesados = 0

    while procesados < 5000:

        try:
            nombre, x, y, theta, ts = (
                cola.get_nowait()
            )

        except queue.Empty:
            break

        datos = trayectorias[nombre]

        # ------------------------------------------
        # GUARDAR POSE ORIGINAL
        # ------------------------------------------

        if datos["origen"] is None:
            datos["origen"] = (x, y)

        datos["muestras"] += 1

        if nombre == "VICON":

            agregar_referencia_vicon(
                ts,
                x,
                y,
                theta
            )

        else:

            pendientes.append(
                (
                    nombre,
                    x,
                    y,
                    theta,
                    ts
                )
            )

        # ------------------------------------------
        # COORDENADAS PARA LAS GRAFICAS
        # ------------------------------------------

        x_plot = x
        y_plot = y

        if ALINEAR_ORIGEN_GRAFICAS:

            ox, oy = datos["origen"]

            x_plot -= ox
            y_plot -= oy

        datos["x"].append(x_plot)
        datos["y"].append(y_plot)

        datos["pose"] = (
            x_plot,
            y_plot,
            theta
        )

        datos["tiempo"] = ts

        procesados += 1

    # Comparar contra VICON si esta disponible
    procesar_pendientes()

    ahora = time.monotonic()

    # --------------------------------------------------------
    # GRAFICAS INDIVIDUALES
    # --------------------------------------------------------

    for nombre in PUERTOS:

        datos = trayectorias[nombre]
        grafica = graficas[nombre]

        if datos["pose"] is None:
            continue

        x, y, theta = datos["pose"]

        xs = list(datos["x"])
        ys = list(datos["y"])

        xx, yy = datos_para_grafica(
            xs,
            ys
        )

        grafica["trayectoria"].set_data(
            xx,
            yy
        )

        edad = ahora - datos["tiempo"]

        # ------------------------------------------
        # POSICION Y ORIENTACION ACTUAL
        # ------------------------------------------

        posicion_visible = (
            abs(x) <= LIMITE_VISUAL_COORD
            and abs(y) <= LIMITE_VISUAL_COORD
        )

        if edad <= TIMEOUT_DATOS:

            if posicion_visible:

                grafica["robot"].set_data(
                    [x],
                    [y]
                )

                longitud = (
                    LONGITUD_ORIENTACION
                )

                conv = CONVENCION[nombre]

                if conv == "Y":

                    xf = (
                        x - longitud
                        * math.sin(theta)
                    )

                    yf = (
                        y + longitud
                        * math.cos(theta)
                    )

                elif conv == "X":

                    xf = (
                        x + longitud
                        * math.cos(theta)
                    )

                    yf = (
                        y + longitud
                        * math.sin(theta)
                    )

                else:
                    xf = None
                    yf = None

                if xf is not None:

                    grafica["direccion"].set_data(
                        [x, xf],
                        [y, yf]
                    )

                else:

                    grafica["direccion"].set_data(
                        [],
                        []
                    )

            else:

                grafica["robot"].set_data(
                    [],
                    []
                )

                grafica["direccion"].set_data(
                    [],
                    []
                )

            texto = (
                f"X: {x:.3f} m\n"
                f"Y: {y:.3f} m\n"
                f"Theta: {theta:.3f} rad\n"
                f"Puntos: {datos['muestras']}"
            )

            if not posicion_visible:
                texto += (
                    "\nFUERA DEL RANGO VISUAL"
                )

        else:

            grafica["robot"].set_data(
                [],
                []
            )

            grafica["direccion"].set_data(
                [],
                []
            )

            texto = (
                "SIN DATOS RECIENTES\n"
                f"Ultima muestra: {edad:.1f} s\n"
                f"Puntos: {datos['muestras']}"
            )

        grafica["estado"].set_text(
            texto
        )

        # ------------------------------------------
        # AJUSTAR LIMITES INDIVIDUALES
        # ------------------------------------------

        limites = limites_validos(
            xs,
            ys
        )

        if limites is not None:

            xmin, xmax, ymin, ymax = limites

            grafica["ax"].set_xlim(
                xmin,
                xmax
            )

            grafica["ax"].set_ylim(
                ymin,
                ymax
            )

    # --------------------------------------------------------
    # SEXTA GRAFICA: COMPARACION CONJUNTA
    # --------------------------------------------------------

    todos_x = []
    todos_y = []

    for nombre in PUERTOS:

        # VICON en sus coordenadas; las demas, alineadas a VICON
        # (misma alineacion que se usa para calcular el error)
        if nombre == "VICON":
            datos = trayectorias[nombre]
            xs = list(datos["x"])
            ys = list(datos["y"])
        else:
            xs = list(evaluacion[nombre]["xa"])
            ys = list(evaluacion[nombre]["ya"])

        xx, yy = datos_para_grafica(
            xs,
            ys
        )

        lineas_comparacion[nombre].set_data(
            xx,
            yy
        )

        for x, y in zip(xx, yy):

            if (
                math.isfinite(x)
                and math.isfinite(y)
            ):

                todos_x.append(x)
                todos_y.append(y)

    limites = limites_validos(
        todos_x,
        todos_y
    )

    if limites is not None:

        xmin, xmax, ymin, ymax = limites

        ax_comparacion.set_xlim(
            xmin,
            xmax
        )

        ax_comparacion.set_ylim(
            ymin,
            ymax
        )

    actualizar_panel_errores()


# ============================================================
# 13. PROGRAMA PRINCIPAL
# ============================================================

def main():

    iniciar_servidores()

    # Mantener referencia a la animacion
    animacion = FuncAnimation(
        fig,
        actualizar,
        interval=ACTUALIZACION_MS,
        blit=False,
        cache_frame_data=False
    )

    try:
        plt.show()

    finally:

        detener.set()

        if GUARDAR_CSV:
            guardar_resultados()

        print(
            "Visualizador finalizado."
        )


if __name__ == "__main__":
    main()