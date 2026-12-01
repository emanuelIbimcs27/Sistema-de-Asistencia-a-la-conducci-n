import socket
import struct
import time
import math
import traceback

from vicon_dssdk import ViconDataStream


# ============================================================
# 1. CONFIGURACION VICON
# ============================================================

VICON_HOST = "localhost:801"

SUBJECT = "Qcar2"
SEGMENT = "Qcar2"


# ============================================================
# 2. CONFIGURACION TCP
# ============================================================

TCP_HOST = "0.0.0.0"
TCP_PORT = 18001

SEND_HZ = 30.0
SEND_DT = 1.0 / SEND_HZ

LOG_DT = 0.5


# ============================================================
# 3. CALIBRACION DE THETA
# ============================================================

# Medicion original cuando QCar apunta hacia +Y
THETA_REFERENCIA_VICON = -3.1152

# Convencion nueva:
#
# +Y =   0 grados
# -X =  90 grados
# -Y = 180 grados
# +X = 270 grados (-90)
#
# Angulos enviados en radianes [-pi, pi]




# ============================================================
# 4. EXTRAER MEDICIONES VICON
# ============================================================

def extraer_medicion(resultado, atributo):

    if hasattr(resultado, atributo):

        valores = getattr(resultado, atributo)

        ocluido = getattr(
            resultado,
            "Occluded",
            False
        )

        return valores, bool(ocluido)

    if isinstance(resultado, (tuple, list)):

        if len(resultado) >= 2:
            return resultado[0], bool(resultado[1])

    raise ValueError(
        f"Formato VICON desconocido: {resultado!r}"
    )


# ============================================================
# 5. VALIDAR OBJETO
# ============================================================

def validar_objeto(vicon):

    vicon.GetFrame()

    subjects = vicon.GetSubjectNames()

    print("\nSUBJECTS DISPONIBLES:")

    for subject in subjects:

        print("Subject:", repr(subject))

        segments = vicon.GetSegmentNames(subject)

        for segment in segments:
            print("  Segment:", repr(segment))

    if SUBJECT not in subjects:
        raise RuntimeError(
            f"Subject no encontrado: {SUBJECT}"
        )

    segments = vicon.GetSegmentNames(SUBJECT)

    if SEGMENT not in segments:
        raise RuntimeError(
            f"Segment no encontrado: {SEGMENT}"
        )

    print("\n[VICON] Objeto validado correctamente.")


# ============================================================
# 6. CONECTAR A VICON
# ============================================================

print("=" * 60)
print("VICON SDK -> SIMULINK TCP")
print("CONVENCION QCAR: 0 GRADOS HACIA +Y")
print("=" * 60)

print("Subject:", SUBJECT)
print("Segment:", SEGMENT)

print(
    "Referencia angular:",
    THETA_REFERENCIA_VICON,
    "rad"
)

vicon = ViconDataStream.Client()

while not vicon.IsConnected():

    try:

        print("[VICON] Conectando...")

        vicon.Connect(VICON_HOST)

        if not vicon.IsConnected():
            time.sleep(1)

    except Exception as e:

        print("[VICON] Error:", repr(e))
        time.sleep(1)

vicon.EnableSegmentData()

print("[VICON] Conectado.")

validar_objeto(vicon)


# ============================================================
# 7. INICIAR SERVIDOR TCP
# ============================================================

server = socket.socket(
    socket.AF_INET,
    socket.SOCK_STREAM
)

server.setsockopt(
    socket.SOL_SOCKET,
    socket.SO_REUSEADDR,
    1
)

server.bind((TCP_HOST, TCP_PORT))
server.listen(1)

print("\n[TCP] Puerto:", TCP_PORT)
print("[TCP] Esperando conexion de Simulink...")


# ============================================================
# 8. BUCLE PRINCIPAL
# ============================================================

try:

    while True:

        connection, address = server.accept()

        connection.setsockopt(
            socket.IPPROTO_TCP,
            socket.TCP_NODELAY,
            1
        )

        print("\n[TCP] SIMULINK CONECTADO")
        print("[TCP] IP:", address[0])

        ultimo_frame = None
        ultimo_envio = 0.0
        ultimo_log = 0.0
        ultimo_error = 0.0

        try:

            while True:

                # ----------------------------------------
                # A. NUEVO FRAME
                # ----------------------------------------

                nuevo = vicon.GetFrame()

                if nuevo is False:
                    continue

                frame = vicon.GetFrameNumber()

                if frame == ultimo_frame:
                    continue

                ultimo_frame = frame

                # ----------------------------------------
                # B. LEER DATOS REALES
                # ----------------------------------------

                try:

                    translation = (
                        vicon.GetSegmentGlobalTranslation(
                            SUBJECT,
                            SEGMENT
                        )
                    )

                    rotation = (
                        vicon.GetSegmentGlobalRotationEulerXYZ(
                            SUBJECT,
                            SEGMENT
                        )
                    )

                    pos, pos_ocluida = extraer_medicion(
                        translation,
                        "Translation"
                    )

                    rot, rot_ocluida = extraer_medicion(
                        rotation,
                        "Rotation"
                    )

                    # Ignorar mediciones ocluidas
                    if pos_ocluida or rot_ocluida:
                        continue

                    # ------------------------------------
                    # C. POSICION ORIGINAL VICON
                    # ------------------------------------

                    # Milimetros a metros
                    x = float(pos[0]) / 1000.0
                    y = float(pos[1]) / 1000.0

                    # Angulo original
                    # Angulo original de VICON en radianes
                    theta = float(rot[2])

                    if not all(
                        math.isfinite(v)
                        for v in (x, y, theta)
                    ):
                        continue

                    
                except Exception as e:

                    ahora_error = time.monotonic()

                    if ahora_error - ultimo_error >= 1:

                        print(
                            "[VICON] Error:",
                            repr(e)
                        )

                        ultimo_error = ahora_error

                    continue

                # ----------------------------------------
                # E. FRECUENCIA DE ENVIO
                # ----------------------------------------

                ahora = time.monotonic()

                if ahora - ultimo_envio < SEND_DT:
                    continue

                ultimo_envio = ahora

                # ----------------------------------------
                # F. EMPAQUETAR POSE
                # ----------------------------------------

                # X, Y, theta
                # 3 doubles = 24 bytes

                paquete = struct.pack(
                    "<ddd",
                    x,
                    y,
                    theta
                )

                # ----------------------------------------
                # G. ENVIAR A SIMULINK
                # ----------------------------------------

                connection.sendall(paquete)

                # ----------------------------------------
                # H. DIAGNOSTICO
                # ----------------------------------------

                if ahora - ultimo_log >= LOG_DT:

                    print(
                            f"[VICON] Frame={frame} | "
                            f"X={x:.4f} m | "
                            f"Y={y:.4f} m | "
                            f"Theta={theta:.4f} rad"
                        )

                    ultimo_log = ahora

        except (
            BrokenPipeError,
            ConnectionResetError,
            ConnectionAbortedError
        ):

            print("\n[TCP] Simulink desconectado.")

        except Exception:

            print("\n[ERROR GENERAL]")
            traceback.print_exc()

        finally:

            connection.close()

        print("[TCP] Esperando nueva conexion...")

except KeyboardInterrupt:

    print("\nPrograma detenido.")

finally:

    server.close()

    try:
        vicon.Disconnect()
    except Exception:
        pass
