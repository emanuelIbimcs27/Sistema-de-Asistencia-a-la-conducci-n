
import socket
import queue
import threading
import time
from pathlib import Path
import pygame

HOST = "0.0.0.0"
PORT = 18120

CARPETA = Path(__file__).resolve().parent / "audios"

ARCHIVOS = [
    "alto.mp3",
    "semaforo.mp3",
    "ceda.mp3",
    "glorieta.mp3"
]

MANIOBRA = "maniobra.mp3"
CARRIL = {1: "carril_asistencia.mp3", 2: "carril_invasion.mp3", 3: "carril_sin_referencia.mp3"}
VELOCIDAD = {1: "velocidad_20.mp3", 2: "velocidad_50.mp3"}
N_ESTADOS = 6

cola_audio = queue.Queue(maxsize=10)


# =====================================
# REPRODUCCION DE AUDIOS
# =====================================

def reproductor():

    pygame.mixer.init()

    print("Sistema de audio listo.")

    while True:

        archivo = cola_audio.get()

        try:
            ruta = CARPETA / archivo

            if not ruta.exists():
                print("Archivo no encontrado:", ruta)
                continue

            pygame.mixer.music.load(str(ruta))
            pygame.mixer.music.play()

            print("Reproduciendo:", archivo)

            while pygame.mixer.music.get_busy():
                time.sleep(0.05)

        except Exception as e:
            print("Error de audio:", e)

        finally:
            cola_audio.task_done()


def reproducir(archivo):

    try:
        cola_audio.put_nowait(archivo)
    except queue.Full:
        print("Cola llena. Alerta omitida.")


# =====================================
# RECIBIR DATOS TCP
# =====================================

def recibir_exactos(sock, cantidad):

    datos = bytearray()

    while len(datos) < cantidad:

        bloque = sock.recv(cantidad - len(datos))

        if not bloque:
            return None

        datos.extend(bloque)

    return datos


# =====================================
# PROCESAMIENTO DE ESTADOS
# =====================================

def procesar_cliente(cliente):

    anteriores = [0] * N_ESTADOS

    with cliente:

        while True:

            datos = recibir_exactos(cliente, N_ESTADOS)

            if datos is None:
                break

            for i, estado in enumerate(datos):

                if estado not in (range(5) if i == 4 else range(4)):
                    continue

                if estado == anteriores[i]:
                    continue

                anteriores[i] = estado

                if i == 4:
                    archivo = CARRIL.get(estado)
                    if archivo:
                        print("ALERTA CARRIL:", archivo)
                        reproducir(archivo)
                    continue

                if i == 5:
                    archivo = VELOCIDAD.get(estado)
                    if archivo:
                        print("ALERTA VELOCIDAD:", archivo)
                        reproducir(archivo)
                    continue

                if estado == 1:

                    print("ALERTA:", ARCHIVOS[i])
                    reproducir(ARCHIVOS[i])

                elif estado == 2:

                    print("MANIOBRA REALIZADA")
                    reproducir(MANIOBRA)

                # Estados 0 y 3: silencio

    print("Cliente desconectado.")


# =====================================
# SERVIDOR TCP
# =====================================

def main():

    # Validar existencia de audios
    for archivo in ARCHIVOS + [MANIOBRA] + list(CARRIL.values()) + list(VELOCIDAD.values()):
        ruta = CARPETA / archivo

        if not ruta.exists():
            print("Falta el archivo:", ruta)
            return

    hilo = threading.Thread(
        target=reproductor,
        daemon=True
    )
    hilo.start()

    with socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM
    ) as servidor:

        servidor.setsockopt(
            socket.SOL_SOCKET,
            socket.SO_REUSEADDR,
            1
        )

        servidor.bind((HOST, PORT))
        servidor.listen(1)

        print("SISTEMA ADAS QCAR")
        print("Escuchando puerto:", PORT)

        while True:

            cliente, direccion = servidor.accept()

            print("Conectado:", direccion)

            try:
                procesar_cliente(cliente)

            except (OSError, ConnectionError) as e:
                print("Error TCP:", e)


if __name__ == "__main__":

    try:
        main()
    except KeyboardInterrupt:
        print("Sistema finalizado.")
