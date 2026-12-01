"""
Asistente de voz para cambiar el modo de manejo del ADAS, conectado a Simulink
(QCar1 con QUARC) por TCP/IP.

    modo_manejo = 0  -> normal (el usuario tiene el control)
    modo_manejo = 1  -> asistente (ADAS)
    modo_manejo = 2  -> autonomo (solo se activa por voz)

Formas de cambiar el modo:
    VOZ:
        1. Di "oye copiloto" para despertarlo.
        2. Di la orden: "activa asistente", "activa modo autonomo" o "desactiva"
           (tambien "desactiva asistente" / "desactiva modo autonomo").
           Tambien funciona todo junto: "oye copiloto, activa modo autonomo".
        3. Si en 4 s no dices nada, o dices algo que no es una orden, se ignora.
    BOTON 4 DEL VOLANTE:
        - Si esta en normal (0)            -> activa asistente (1)
        - Si esta en asistente o autonomo  -> desactiva (0)
        El asistente avisa con voz lo que hizo el boton.

Comunicacion con Simulink (este script es el SERVIDOR, Simulink es el cliente):
    PUERTO_BOTON (18130): Simulink -> Python. Un double (8 bytes, little endian)
                          con el numero de veces que se ha presionado el boton 4.
    PUERTO_MODO  (18131): Python -> Simulink. Un double (8 bytes, little endian)
                          con modo_manejo (0, 1 o 2).
Si este script no esta corriendo, Simulink recibe el valor por defecto (0 =
normal), que es el modo seguro.

Instalar:  pip install groq sounddevice soundfile numpy edge-tts
API key:   variable de entorno GROQ_API_KEY
Salir:     Ctrl+C
"""

import asyncio
import collections
import hashlib
import io
import os
import queue
import re
import socket
import struct
import threading
import time
import unicodedata

import numpy as np
import sounddevice as sd
import soundfile as sf
from groq import Groq

try:
    import edge_tts
except ImportError:          # sin edge-tts el asistente funciona, pero mudo
    edge_tts = None

# ----------------------------- Configuracion -----------------------------
NOMBRE = "copiloto"          # palabra de activacion (se dice "oye copiloto")
ESPERA_ORDEN = 4.0           # s para empezar a dar la orden tras despertarlo
MODELO = "whisper-large-v3-turbo"
FRECUENCIA = 16000           # Hz
BLOQUE = 0.03                # s de audio por bloque analizado
SILENCIO_FIN = 0.8           # s de silencio que marcan el fin de una frase
FRASE_MIN = 0.3              # s; sonidos mas cortos se descartan (golpes, clics)
FRASE_MAX = 8.0              # s; corte de seguridad
UMBRAL_MIN = 300             # volumen minimo para considerar que hay voz
FACTOR_RUIDO = 3.0           # umbral = ruido ambiente x este factor

VOZ = "es-MX-DaliaNeural"    # voz mexicana femenina; masculina: "es-MX-JorgeNeural"
VELOCIDAD = "+10%"           # que tan rapido habla ("+0%" = normal)
CARPETA_VOCES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voces_cache")

# --- TCP/IP con Simulink ---
IP_ESCUCHA = "0.0.0.0"       # escucha en todas las redes de la PC (el QCar se conecta por WiFi)
PUERTO_BOTON = 18130         # Simulink -> Python (contador de pulsos del boton 4)
PUERTO_MODO = 18131          # Python -> Simulink (modo_manejo)
PERIODO_ENVIO = 0.1          # s; se reenvia el modo aunque no cambie (latido)

NOMBRES_MODO = {0: "normal", 1: "asistente", 2: "autonomo"}

# Todo lo que dice el asistente. Cambia los textos a tu gusto: al volver a
# correr el script se genera el audio nuevo automaticamente.
FRASES = {
    "calibrar":   "Dame un segundo de silencio, estoy ajustando el micrófono.",
    "bienvenida": "¡Hola! Soy Copiloto. Cuando me necesites, solo di: oye copiloto.",
    "escucho":    "Te escucho.",
    "on_1":       "Listo, modo asistente activado.",
    "on_2":       "Listo, modo autónomo activado.",
    "off":        "Entendido, el control es todo tuyo.",
    "ya_0":       "Tú ya tienes el control.",
    "ya_1":       "Ya estamos en modo asistente.",
    "ya_2":       "Ya estamos en modo autónomo.",
    "inactivo_1": "El modo asistente no está activo.",
    "inactivo_2": "El modo autónomo no está activo.",
    "boton_on":   "Modo asistente activado desde el volante.",
    "boton_off":  "Modo desactivado desde el volante. El control es todo tuyo.",
    "no_entendi": "Perdón, no te entendí. Llámame de nuevo cuando quieras.",
    "error":      "Tuve un problema de conexión. Inténtalo otra vez.",
    "adios":      "¡Hasta luego! Buen viaje.",
}

# Pista de vocabulario para Whisper: mejora que escriba bien estas palabras.
PISTA = ("Oye copiloto. Activa asistente. Desactiva asistente. "
         "Activa modo autónomo. Desactiva modo autónomo.")

modo_manejo = 0              # <- la variable que se manda a Simulink


# ------------------------------- Pantalla --------------------------------
_lock_pantalla = threading.Lock()


def linea_estado(etiqueta):
    """Linea fija que se actualiza todo el tiempo con el modo actual."""
    texto = f"modo_manejo = {modo_manejo} ({NOMBRES_MODO[modo_manejo]}) | {etiqueta}"
    with _lock_pantalla:
        print("\r" + texto.ljust(78), end="", flush=True)


def evento(mensaje):
    """Mensaje que se queda en el historial de la terminal."""
    with _lock_pantalla:
        print("\r" + mensaje.ljust(78), flush=True)


# -------------------------------- Audio ----------------------------------
cola = queue.Queue()         # bloques de audio del microfono
eventos = queue.Queue()      # avisos de voz pendientes por el boton 4 (el modo ya se cambio)
BOTON = object()             # marca que regresa escuchar_frase cuando se presiona el boton


# ---------------------------- TCP/IP Simulink ----------------------------
modo_cambio = threading.Event()   # avisa al hilo de envio que el modo cambio
_lock_modo = threading.RLock()    # modo_manejo se toca desde 3 hilos


def _abrir_servidor(puerto):
    """Abre un socket que escucha en el puerto. Falla claro si esta ocupado."""
    servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        servidor.bind((IP_ESCUCHA, puerto))
    except OSError as error:
        raise SystemExit(
            f"El puerto {puerto} esta ocupado ({error}). Cierra la otra ventana "
            f"del asistente o cambia PUERTO_BOTON/PUERTO_MODO (y en Simulink)."
        )
    servidor.listen(1)
    return servidor


def _recibir_exacto(conexion, n):
    """Lee exactamente n bytes (TCP puede partir los datos)."""
    datos = b""
    while len(datos) < n:
        parte = conexion.recv(n - len(datos))
        if not parte:
            raise ConnectionError("Simulink cerro la conexion")
        datos += parte
    return datos


def hilo_boton(servidor):
    """Recibe de Simulink el contador de pulsos del boton 4."""
    while True:
        conexion, direccion = servidor.accept()
        conexion.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        evento(f"   [tcp] Simulink conectado al puerto {PUERTO_BOTON} (boton) desde {direccion[0]}")
        anterior = None          # el primer valor solo sirve de referencia
        try:
            while True:
                contador = struct.unpack("<d", _recibir_exacto(conexion, 8))[0]
                if anterior is not None and contador > anterior:
                    # El modo se cambia AQUI, al instante, aunque el hilo
                    # principal este hablando o transcribiendo. Solo el aviso
                    # de voz se deja en la cola para despues.
                    for _ in range(int(round(contador - anterior))):
                        eventos.put(aplicar_boton())
                anterior = contador
        except (ConnectionError, OSError):
            evento(f"   [tcp] Se desconecto Simulink del puerto {PUERTO_BOTON} (boton)")
        finally:
            conexion.close()


def hilo_modo(servidor):
    """Manda a Simulink modo_manejo cada vez que cambia y cada PERIODO_ENVIO s."""
    while True:
        conexion, direccion = servidor.accept()
        conexion.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        evento(f"   [tcp] Simulink conectado al puerto {PUERTO_MODO} (modo) desde {direccion[0]}")
        # Seguridad: cada vez que arranca el modelo se empieza en modo normal,
        # aunque en la corrida anterior se haya quedado en asistente o autonomo.
        if modo_manejo != 0:
            cambiar_modo(0)
            evento("   [tcp] Nueva corrida de Simulink: modo_manejo reiniciado a 0 (normal)")
        try:
            while True:
                modo_cambio.clear()       # antes de enviar: no se pierde un cambio
                conexion.sendall(struct.pack("<d", float(modo_manejo)))
                modo_cambio.wait(PERIODO_ENVIO)
        except OSError:
            evento(f"   [tcp] Se desconecto Simulink del puerto {PUERTO_MODO} (modo)")
        finally:
            conexion.close()


def iniciar_tcp():
    servidor_boton = _abrir_servidor(PUERTO_BOTON)
    servidor_modo = _abrir_servidor(PUERTO_MODO)
    threading.Thread(target=hilo_boton, args=(servidor_boton,), daemon=True).start()
    threading.Thread(target=hilo_modo, args=(servidor_modo,), daemon=True).start()
    print(f"Esperando a Simulink en los puertos {PUERTO_BOTON} (boton) y {PUERTO_MODO} (modo)...")


def cambiar_modo(nuevo):
    global modo_manejo
    with _lock_modo:
        modo_manejo = nuevo
    modo_cambio.set()             # se manda a Simulink de inmediato


# --------------------------------- Voz -----------------------------------
voz_activa = edge_tts is not None


def _ruta_audio(texto):
    huella = hashlib.md5(f"{VOZ}|{VELOCIDAD}|{texto}".encode("utf-8")).hexdigest()[:16]
    return os.path.join(CARPETA_VOCES, huella + ".mp3")


def preparar_voces():
    """Descarga (solo la primera vez) el audio de cada frase."""
    global voz_activa
    if not voz_activa:
        print("(Sin voz: falta instalar edge-tts con  pip install edge-tts)")
        return
    os.makedirs(CARPETA_VOCES, exist_ok=True)
    faltantes = [t for t in FRASES.values() if not os.path.exists(_ruta_audio(t))]
    if not faltantes:
        return
    print(f"Preparando la voz del asistente ({len(faltantes)} frases, solo esta vez)...")
    try:
        for texto in faltantes:
            ruta = _ruta_audio(texto)
            asyncio.run(edge_tts.Communicate(texto, VOZ, rate=VELOCIDAD).save(ruta + ".tmp"))
            os.replace(ruta + ".tmp", ruta)
    except Exception as error:
        print(f"(Sin voz: no se pudo generar el audio: {type(error).__name__}: {error})")
        voz_activa = False


def decir(clave):
    """Muestra la frase en la terminal y la dice en voz alta."""
    texto = FRASES[clave]
    evento(f"Copiloto: {texto}")
    if not voz_activa:
        return
    try:
        audio, frecuencia = sf.read(_ruta_audio(texto), dtype="float32")
        sd.play(audio, frecuencia)
        sd.wait()
    except Exception as error:
        evento(f"   [voz] {type(error).__name__}: {error}")
    # Mientras habla, el microfono oye su propia voz: se descarta ese audio
    # para que el asistente no se escuche a si mismo.
    time.sleep(0.15)
    while not cola.empty():
        try:
            cola.get_nowait()
        except queue.Empty:
            break


def _callback(indata, frames, tiempo, status):
    cola.put(indata[:, 0].copy())


def volumen(bloque):
    return float(np.sqrt(np.mean(bloque.astype(np.float32) ** 2)))


def calibrar(segundos=1.5):
    """Mide el ruido ambiente para fijar el umbral de voz."""
    niveles = [volumen(cola.get()) for _ in range(int(segundos / BLOQUE))]
    return max(UMBRAL_MIN, FACTOR_RUIDO * float(np.median(niveles)))


def escuchar_frase(umbral, espera_max, etiqueta):
    """
    Espera a que alguien hable y regresa la frase completa (hasta el silencio).
    Si espera_max no es None y nadie empieza a hablar en ese tiempo, regresa None.
    Si se presiona el boton 4 del volante, regresa BOTON de inmediato.
    """
    previo = collections.deque(maxlen=int(0.3 / BLOQUE))  # para no cortar el inicio
    frase = []
    con_voz = 0          # bloques con voz dentro de la frase
    silencio = 0         # bloques seguidos de silencio
    esperado = 0         # bloques esperando a que empiece a hablar
    hablando = False

    while True:
        if not eventos.empty():
            return BOTON          # el aviso se saca de la cola en main()

        bloque = cola.get()
        hay_voz = volumen(bloque) > umbral

        if not hablando:
            linea_estado(etiqueta)
            previo.append(bloque)
            if hay_voz:
                hablando = True
                frase = list(previo)
                con_voz = 1
                silencio = 0
            else:
                esperado += 1
                if espera_max is not None and esperado * BLOQUE >= espera_max:
                    return None
            continue

        frase.append(bloque)
        if hay_voz:
            con_voz += 1
            silencio = 0
        else:
            silencio += 1

        termino = silencio * BLOQUE >= SILENCIO_FIN
        muy_larga = len(frase) * BLOQUE >= FRASE_MAX
        if termino or muy_larga:
            if con_voz * BLOQUE >= FRASE_MIN:
                return np.concatenate(frase)
            # Era un ruido corto: se descarta y se sigue esperando.
            hablando = False
            previo.clear()


# ----------------------------- Transcripcion -----------------------------
def transcribir(cliente, audio):
    buffer = io.BytesIO()
    sf.write(buffer, audio, FRECUENCIA, format="WAV")
    respuesta = cliente.audio.transcriptions.create(
        file=("audio.wav", buffer.getvalue()),
        model=MODELO,
        language="es",
        prompt=PISTA,
        temperature=0,
    )
    return respuesta.text


def normalizar(texto):
    """Minusculas, sin acentos ni signos: 'Activa modo autónomo.' -> 'activa modo autonomo'"""
    texto = unicodedata.normalize("NFD", texto.lower())
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
    texto = re.sub(r"[^a-z0-9 ]", " ", texto)
    return re.sub(r"\s+", " ", texto).strip()


def tiene_nombre(texto):
    return re.search(r"co ?pilot", texto) is not None


def interpretar(texto):
    """
    Regresa ('activa' | 'desactiva', modo) o None si no es una orden valida.
    "desactiva" sin decir el modo regresa ('desactiva', None): apaga el modo actual.
    """
    if "autonom" in texto:
        modo = 2
    elif "asistente" in texto or "asistencia" in texto:
        modo = 1
    else:
        modo = None
    if re.search(r"des ?e? ?activ", texto):
        return ("desactiva", modo)
    if "activ" in texto and modo is not None:
        return ("activa", modo)
    return None


def aplicar(orden):
    """Cambia modo_manejo segun la orden de voz y regresa la frase con la que responde."""
    with _lock_modo:              # que el boton no cambie el modo a la mitad
        return _aplicar(orden)


def _aplicar(orden):
    accion, modo = orden
    anterior = modo_manejo

    if accion == "activa":
        frase = f"ya_{modo}" if modo_manejo == modo else f"on_{modo}"
        cambiar_modo(modo)
    elif modo_manejo == 0:
        frase = "ya_0"                   # no hay nada que desactivar
    elif modo is None or modo_manejo == modo:
        cambiar_modo(0)                  # "desactiva" a secas, o desactiva el modo actual
        frase = "off"
    else:
        frase = f"inactivo_{modo}"       # pidio desactivar un modo que no esta activo

    nombre = NOMBRES_MODO[modo] if modo is not None else "(modo actual)"
    if modo_manejo == anterior:
        evento(f"   Orden: {accion} {nombre} -> sin cambio, "
               f"modo_manejo = {modo_manejo}")
    else:
        evento(f"   Orden: {accion} {nombre} -> "
               f"modo_manejo = {anterior} -> {modo_manejo}")
    return frase


def aplicar_boton():
    """Boton 4: normal -> asistente; asistente o autonomo -> normal.
    Se llama desde el hilo TCP; regresa la clave de la frase a decir."""
    with _lock_modo:
        anterior = modo_manejo
        if modo_manejo == 0:
            cambiar_modo(1)
            frase = "boton_on"
        else:
            cambiar_modo(0)
            frase = "boton_off"
    evento(f"   Boton 4 del volante -> modo_manejo = {anterior} -> {modo_manejo}")
    return frase


# -------------------------------- Principal ------------------------------
def main():
    clave = os.environ.get("GROQ_API_KEY")
    if not clave:
        raise SystemExit("No encuentro GROQ_API_KEY. Haz setx y abre una terminal "
                         "(o reinicia MATLAB) para que la tome.")
    cliente = Groq(api_key=clave)
    despierto = False
    iniciar_tcp()
    preparar_voces()

    with sd.InputStream(samplerate=FRECUENCIA, channels=1, dtype="int16",
                        blocksize=int(FRECUENCIA * BLOQUE), callback=_callback):
        decir("calibrar")
        umbral = calibrar()
        decir("bienvenida")
        print(f"(umbral de voz = {umbral:.0f}, Ctrl+C para salir)\n")

        while True:
            if despierto:
                audio = escuchar_frase(umbral, ESPERA_ORDEN, "TE ESCUCHO, di la orden...")
                if audio is None:
                    evento(f"   Sin orden en {ESPERA_ORDEN:.0f} s, se ignora.")
                    despierto = False
                    continue
            else:
                audio = escuchar_frase(umbral, None, f"esperando \"oye {NOMBRE}\"")

            if audio is BOTON:
                # Si se presiono varias veces seguidas, solo se dice el ultimo
                # aviso (el que corresponde al modo en que quedo).
                frase = None
                while not eventos.empty():
                    frase = eventos.get_nowait()
                if frase:
                    decir(frase)
                despierto = False
                continue

            linea_estado("transcribiendo...")
            try:
                texto = normalizar(transcribir(cliente, audio))
            except Exception as error:   # red caida, limite de peticiones, etc.
                evento(f"   [error] {type(error).__name__}: {error}")
                decir("error")
                despierto = False
                continue

            llamado = tiene_nombre(texto)
            if not despierto and not llamado:
                continue                 # habla que no es para el asistente

            evento(f">> {texto}")
            orden = interpretar(texto)
            if orden:
                decir(aplicar(orden))
                despierto = False
            elif llamado:
                decir("escucho")         # dijo solo "oye copiloto"
                despierto = True
            else:
                decir("no_entendi")
                despierto = False


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print()
        cambiar_modo(0)
        time.sleep(0.3)           # deja que el hilo TCP alcance a mandar el 0
        decir("adios")
    except SystemExit as salida:
        print(f"\nERROR: {salida}")
    except Exception as error:
        print(f"\nERROR: {type(error).__name__} - {error}")