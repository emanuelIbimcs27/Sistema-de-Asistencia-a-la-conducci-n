
# ============================================================
# VERSION JPEG
# Simulink: RGB -> Image Compress (JPEG) -> Stream Client (18006)
# Python: separa cada JPEG por sus marcadores FFD8 (inicio) y
# FFD9 (fin), decodifica solo el mas reciente, infiere y regresa
# la matriz [10x6] float32 por el puerto 18007 (igual que antes).
# ============================================================

import argparse
import os
import socket
import threading
import time

import cv2
import numpy as np
import onnxruntime as ort


# ============================================================
# CONFIGURACION
# ============================================================

MODEL_PATH = "qcar_v2_roundcdmx_best_2.onnx"

HOST = "0.0.0.0"

PORT_RX = 18006
PORT_TX = 18007

WIDTH = 640
HEIGHT = 480
CHANNELS = 3

FRAME_BYTES = WIDTH * HEIGHT * CHANNELS  # solo referencia (crudo)

RECV_CHUNK = 256 * 1024

# Si el buffer crece mas que esto sin encontrar un JPEG completo,
# algo anda mal (stream crudo, basura): se descarta.
MAX_PENDING_BYTES = 4 * 1024 * 1024

JPEG_SOI = b"\xff\xd8"
JPEG_EOI = b"\xff\xd9"

INPUT_SIZE = 640

MAX_DET = 10

CONF_THRESHOLD = 0.40
IOU_THRESHOLD = 0.45

RECEIVE_BUFFER_MB = 8

PANEL_ALPHA = 0.15


# ============================================================
# CARGAR MODELO ONNX EN GPU
# ============================================================

def load_session(model_path):

    if not os.path.isfile(model_path):
        raise FileNotFoundError(
            f"No existe el modelo: {model_path}"
        )

    if hasattr(ort, "preload_dlls"):
        ort.preload_dlls(
            cuda=True,
            cudnn=True,
            msvc=True,
            directory=""
        )

    print("ONNX Runtime:", ort.__version__)

    print(
        "Providers disponibles:",
        ort.get_available_providers()
    )

    if "CUDAExecutionProvider" not in ort.get_available_providers():
        raise RuntimeError(
            "CUDAExecutionProvider no disponible."
        )

    options = ort.SessionOptions()

    options.graph_optimization_level = (
        ort.GraphOptimizationLevel.ORT_ENABLE_ALL
    )

    session = ort.InferenceSession(
        model_path,
        sess_options=options,
        providers=["CUDAExecutionProvider"]
    )

    session.disable_fallback()

    if "CUDAExecutionProvider" not in session.get_providers():
        raise RuntimeError(
            "El modelo no esta utilizando CUDA."
        )

    input_info = session.get_inputs()[0]

    input_name = input_info.name

    print("Modelo:", model_path)

    print(
        "Entrada:",
        input_name,
        input_info.shape,
        input_info.type
    )

    print(
        "Salidas:",
        [
            (output.name, output.shape)
            for output in session.get_outputs()
        ]
    )

    if (
        input_info.type != "tensor(float)"
        or list(input_info.shape) != [1, 3, 640, 640]
    ):
        raise RuntimeError(
            "El modelo debe recibir [1,3,640,640] float32."
        )

    print("Calentando GPU...")

    dummy = np.zeros(
        (1, 3, INPUT_SIZE, INPUT_SIZE),
        dtype=np.float32
    )

    for _ in range(5):

        session.run(
            None,
            {input_name: dummy}
        )

    print("CUDA activa. GPU lista.")

    return session, input_name


# ============================================================
# PREPROCESAMIENTO
# ============================================================

def preprocess(frame_bgr):

    img = cv2.cvtColor(
        frame_bgr,
        cv2.COLOR_BGR2RGB
    )

    # Nota: esto estira 640x480 -> 640x640 (sin letterbox).
    # Se deja igual que la version original para no cambiar
    # el comportamiento del modelo.
    img = cv2.resize(
        img,
        (INPUT_SIZE, INPUT_SIZE),
        interpolation=cv2.INTER_LINEAR
    )

    img = img.astype(np.float32)

    img *= 1.0 / 255.0

    img = np.transpose(
        img,
        (2, 0, 1)
    )

    img = np.expand_dims(
        img,
        axis=0
    )

    return np.ascontiguousarray(
        img,
        dtype=np.float32
    )


# ============================================================
# POSTPROCESAMIENTO YOLO
# ============================================================

def postprocess(outputs):

    predictions = np.squeeze(outputs[0])

    # Formato esperado: [11,8400] -> [8400,11]

    if (
        predictions.ndim == 2
        and predictions.shape[0] < predictions.shape[1]
    ):
        predictions = predictions.T

    if predictions.ndim != 2:
        raise RuntimeError(
            f"Salida ONNX inesperada: {predictions.shape}"
        )

    boxes = predictions[:, :4]

    scores = predictions[:, 4:]

    class_ids = np.argmax(
        scores,
        axis=1
    )

    confidences = np.max(
        scores,
        axis=1
    )

    mask = confidences >= CONF_THRESHOLD

    boxes = boxes[mask]
    confidences = confidences[mask]
    class_ids = class_ids[mask]

    if len(boxes) == 0:
        return []

    scale_x = WIDTH / INPUT_SIZE
    scale_y = HEIGHT / INPUT_SIZE

    nms_boxes = []

    for x, y, w, h in boxes:

        x1 = int(
            np.clip(
                (x - w / 2) * scale_x,
                0,
                WIDTH - 1
            )
        )

        y1 = int(
            np.clip(
                (y - h / 2) * scale_y,
                0,
                HEIGHT - 1
            )
        )

        x2 = int(
            np.clip(
                (x + w / 2) * scale_x,
                0,
                WIDTH - 1
            )
        )

        y2 = int(
            np.clip(
                (y + h / 2) * scale_y,
                0,
                HEIGHT - 1
            )
        )

        nms_boxes.append([
            x1,
            y1,
            max(0, x2 - x1),
            max(0, y2 - y1)
        ])

    indices = cv2.dnn.NMSBoxes(
        nms_boxes,
        confidences.tolist(),
        CONF_THRESHOLD,
        IOU_THRESHOLD
    )

    if len(indices) == 0:
        return []

    indices = np.asarray(indices).flatten()

    indices = sorted(
        indices,
        key=lambda idx: float(confidences[idx]),
        reverse=True
    )

    detections = []

    for idx in indices[:MAX_DET]:

        x1, y1, w, h = nms_boxes[idx]

        if w <= 0 or h <= 0:
            continue

        detections.append((
            int(class_ids[idx]),
            float(confidences[idx]),
            x1,
            y1,
            x1 + w,
            y1 + h
        ))

    return detections


# ============================================================
# RECEPCION TCP
# ============================================================

def extract_latest_jpeg(pending):
    """
    Saca de 'pending' todos los JPEG completos y regresa
    (ultimo_jpeg, cuantos_completos). Lo que sobra (un JPEG
    a medias) se queda en 'pending' para la siguiente lectura.
    Funciona aunque QUARC mande un encabezado de dimensiones
    o relleno entre imagenes: todo lo que no esta entre
    FFD8...FFD9 se ignora.
    """

    latest = None
    count = 0

    while True:

        soi = pending.find(JPEG_SOI)

        if soi < 0:
            # conservar el ultimo byte por si es un 0xFF partido
            if len(pending) > 1:
                del pending[:-1]
            break

        eoi = pending.find(JPEG_EOI, soi + 2)

        if eoi < 0:
            if soi > 0:
                del pending[:soi]
            break

        latest = bytes(pending[soi:eoi + 2])
        del pending[:eoi + 2]
        count += 1

    if len(pending) > MAX_PENDING_BYTES:
        pending.clear()

    return latest, count


# ============================================================
# SERVIDOR TCP
# ============================================================

def listen(host, port):

    sock = socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM
    )

    sock.setsockopt(
        socket.SOL_SOCKET,
        socket.SO_REUSEADDR,
        1
    )

    sock.bind((host, port))

    sock.listen(1)

    return sock


# ============================================================
# PROGRAMA PRINCIPAL
# ============================================================

def main():

    global MODEL_PATH
    global HOST
    global RECEIVE_BUFFER_MB

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--model",
        default=MODEL_PATH
    )

    parser.add_argument(
        "--host",
        default=HOST
    )

    parser.add_argument(
        "--rcvbuf-mb",
        type=int,
        default=RECEIVE_BUFFER_MB
    )

    parser.add_argument(
        "--no-display",
        action="store_true"
    )

    parser.add_argument(
        "--swap-rb",
        action="store_true",
        help="Usar si los colores salen invertidos (rojo<->azul)."
    )

    args = parser.parse_args()

    MODEL_PATH = args.model
    HOST = args.host
    RECEIVE_BUFFER_MB = args.rcvbuf_mb

    print("======================================")
    print("SERVIDOR QCAR1 - CUDA")
    print("======================================")

    print(
        "Frame:",
        WIDTH,
        "x",
        HEIGHT
    )

    print(
        "Bytes por frame:",
        FRAME_BYTES
    )

    session, input_name = load_session(
        MODEL_PATH
    )

    latest = {
        "frame": None,
        "seq": 0,
        "rx_time": 0.0,
        "rx_fps": 0.0,
        "rx_fill_ms": 0.0,
        "rx_calls": 0,
        "jpeg_kb": 0.0,
        "total_bytes": 0
    }

    lock = threading.Lock()

    stop = threading.Event()

    frame_listener = None
    return_listener = None

    frame_conn = None
    return_conn = None

    rx_thread = None

    try:

        # ====================================================
        # CREAR SERVIDORES
        # ====================================================

        frame_listener = listen(
            HOST,
            PORT_RX
        )

        return_listener = listen(
            HOST,
            PORT_TX
        )

        print(
            f"Esperando imagen en {HOST}:{PORT_RX}..."
        )

        frame_conn, addr = frame_listener.accept()

        print(
            "Conexion de imagenes:",
            addr
        )

        frame_conn.setsockopt(
            socket.SOL_SOCKET,
            socket.SO_RCVBUF,
            RECEIVE_BUFFER_MB * 1024 * 1024
        )

        print(
            "Buffer TCP efectivo:",
            frame_conn.getsockopt(
                socket.SOL_SOCKET,
                socket.SO_RCVBUF
            )
        )

        print(
            f"Esperando retorno en {HOST}:{PORT_TX}..."
        )

        return_conn, addr = return_listener.accept()

        return_conn.setsockopt(
            socket.IPPROTO_TCP,
            socket.TCP_NODELAY,
            1
        )

        print(
            "Retorno conectado:",
            addr
        )

        # ====================================================
        # HILO DE RECEPCION
        # ====================================================

        def receiver():

            pending = bytearray()

            last_rx = None

            jpeg_count = 0
            dropped = 0
            total_bytes = 0

            try:

                while not stop.is_set():

                    chunk = frame_conn.recv(RECV_CHUNK)

                    if not chunk:
                        raise ConnectionError(
                            "Simulink cerro la conexion."
                        )

                    total_bytes += len(chunk)
                    pending += chunk

                    jpeg, n = extract_latest_jpeg(pending)

                    if jpeg is None:
                        continue

                    # Si llegaron varios juntos, solo usamos el mas nuevo
                    dropped += n - 1
                    jpeg_count += n

                    t_dec = time.perf_counter()

                    frame_bgr = cv2.imdecode(
                        np.frombuffer(jpeg, dtype=np.uint8),
                        cv2.IMREAD_COLOR
                    )

                    t = time.perf_counter()

                    if frame_bgr is None:
                        dropped += 1
                        continue

                    if args.swap_rb:
                        frame_bgr = frame_bgr[:, :, ::-1].copy()

                    if frame_bgr.shape[:2] != (HEIGHT, WIDTH):
                        frame_bgr = cv2.resize(
                            frame_bgr, (WIDTH, HEIGHT)
                        )

                    rx_fps = (
                        1.0 / (t - last_rx)
                        if last_rx is not None and t > last_rx
                        else 0.0
                    )

                    last_rx = t

                    with lock:

                        latest.update(
                            frame=frame_bgr,
                            seq=latest["seq"] + 1,
                            rx_time=t,
                            rx_fps=rx_fps,
                            rx_fill_ms=(t - t_dec) * 1000,
                            rx_calls=dropped,
                            jpeg_kb=len(jpeg) / 1024,
                            total_bytes=total_bytes
                        )

            except (OSError, ConnectionError) as exc:

                print(
                    "Recepcion finalizada:",
                    exc
                )

            finally:

                stop.set()

        rx_thread = threading.Thread(
            target=receiver,
            daemon=True
        )

        rx_thread.start()

        # ====================================================
        # VARIABLES FPS
        # ====================================================

        prev_seq = 0

        fps_smooth = 0.0
        ai_fps_smooth = 0.0
        recv_fps_smooth = 0.0

        last_processed = None

        mbps = 0.0
        last_bw_t = None
        last_bw_bytes = 0

        print(
            "Inferencia iniciada. ESC para terminar."
        )

        # ====================================================
        # LOOP PRINCIPAL
        # ====================================================

        while not stop.is_set():

            with lock:

                seq = latest["seq"]

                if seq != prev_seq:

                    frame = latest["frame"]

                    rx_t = latest["rx_time"]

                    rx_fps = latest["rx_fps"]

                    rx_fill_ms = latest["rx_fill_ms"]

                    rx_calls = latest["rx_calls"]

                    jpeg_kb = latest["jpeg_kb"]

                    total_bytes = latest["total_bytes"]

                else:

                    frame = None

            if frame is None:

                stop.wait(0.001)

                continue

            prev_seq = seq

            start = time.perf_counter()

            # =================================================
            # PREPROCESAMIENTO
            # =================================================

            tensor = preprocess(frame)

            t_pre = time.perf_counter()

            # =================================================
            # INFERENCIA GPU
            # =================================================

            outputs = session.run(
                None,
                {input_name: tensor}
            )

            t_model = time.perf_counter()

            # =================================================
            # POSTPROCESAMIENTO
            # =================================================

            detections = postprocess(outputs)

            t_post = time.perf_counter()

            # =================================================
            # RETORNO A SIMULINK
            # =================================================

            result = np.zeros(
                (MAX_DET, 6),
                dtype="<f4"
            )

            for i, det in enumerate(detections):

                result[i] = det

            return_conn.sendall(
                result.tobytes(order="C")
            )

            end = time.perf_counter()

            # =================================================
            # METRICAS
            # =================================================

            pre_ms = (
                t_pre - start
            ) * 1000

            gpu_ms = (
                t_model - t_pre
            ) * 1000

            post_ms = (
                t_post - t_model
            ) * 1000

            ai_ms = (
                t_post - start
            ) * 1000

            total_ms = (
                end - start
            ) * 1000

            current_fps = (
                1.0 / (end - last_processed)
                if last_processed is not None and end > last_processed
                else 0.0
            )

            last_processed = end

            if fps_smooth == 0:

                fps_smooth = current_fps

                ai_fps_smooth = (
                    1000.0 / max(ai_ms, 1e-6)
                )

                recv_fps_smooth = rx_fps

            else:

                fps_smooth = (
                    0.90 * fps_smooth
                    + 0.10 * current_fps
                )

                ai_fps_smooth = (
                    0.90 * ai_fps_smooth
                    + 0.10 * (
                        1000.0 / max(ai_ms, 1e-6)
                    )
                )

                recv_fps_smooth = (
                    0.90 * recv_fps_smooth
                    + 0.10 * rx_fps
                )

            now = time.perf_counter()

            if last_bw_t is None:
                last_bw_t, last_bw_bytes = now, total_bytes

            elif now - last_bw_t >= 1.0:
                mbps = (
                    (total_bytes - last_bw_bytes)
                    / (now - last_bw_t) / 1e6
                )
                last_bw_t, last_bw_bytes = now, total_bytes

            # =================================================
            # VISUALIZACION
            # =================================================

            if not args.no_display:

                annotated = frame.copy()

                for (
                    cls,
                    conf,
                    x1,
                    y1,
                    x2,
                    y2
                ) in detections:

                    cv2.rectangle(
                        annotated,
                        (x1, y1),
                        (x2, y2),
                        (0, 255, 0),
                        2
                    )

                    cv2.putText(
                        annotated,
                        f"ID:{cls} {conf:.2f}",
                        (x1, max(15, y1 - 6)),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.55,
                        (0, 255, 0),
                        2
                    )

                lines = [

                    f"RX FPS: {recv_fps_smooth:.1f} | "
                    f"Salida FPS: {fps_smooth:.1f}",

                    f"IA FPS potencial: {ai_fps_smooth:.1f}",

                    f"Pre: {pre_ms:.1f} ms | "
                    f"GPU: {gpu_ms:.1f} ms",

                    f"Post: {post_ms:.1f} ms | "
                    f"IA: {ai_ms:.1f} ms",

                    f"Total Python: {total_ms:.1f} ms | "
                    f"edad: {(start-rx_t)*1000:.1f} ms",

                    f"JPEG: {jpeg_kb:.0f} KB | "
                    f"decode: {rx_fill_ms:.1f} ms | "
                    f"descartados: {rx_calls}",

                    f"RX: {mbps:.2f} MB/s",

                    f"Detecciones: {len(detections)} | "
                    "CUDA ACTIVA"
                ]

                # PANEL TRANSPARENTE
                panel_height = min(
                    202,
                    annotated.shape[0]
                )

                panel_width = min(
                    630,
                    annotated.shape[1]
                )

                roi = annotated[
                    :panel_height,
                    :panel_width
                ]

                cv2.addWeighted(
                    roi,
                    1.0 - PANEL_ALPHA,
                    np.zeros_like(roi),
                    PANEL_ALPHA,
                    0,
                    dst=roi
                )

                for j, line in enumerate(lines):

                    cv2.putText(
                        annotated,
                        line,
                        (10, 23 + j * 24),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.55,
                        (0, 255, 0),
                        1
                    )

                cv2.imshow(
                    "QCar1 - best2.onnx - CUDA",
                    annotated
                )

                if cv2.waitKey(1) & 0xFF == 27:

                    stop.set()

                    break

            # =================================================
            # CONSOLA
            # =================================================

            if seq % 30 == 0:

                print(
                    f"RX {recv_fps_smooth:.1f} FPS | "
                    f"Salida {fps_smooth:.1f} FPS | "
                    f"JPEG {jpeg_kb:.0f} KB | "
                    f"decode {rx_fill_ms:.1f} ms | "
                    f"descartados {rx_calls} | "
                    f"{mbps:.2f} MB/s | "
                    f"GPU {gpu_ms:.1f} ms | "
                    f"Detecciones {len(detections)}"
                )

    except (OSError, ConnectionError) as exc:

        print("Error TCP:", exc)

    finally:

        stop.set()

        for sock in (
            frame_conn,
            return_conn,
            frame_listener,
            return_listener
        ):

            if sock is not None:

                try:

                    sock.shutdown(
                        socket.SHUT_RDWR
                    )

                except OSError:
                    pass

                sock.close()

        if rx_thread is not None:

            rx_thread.join(timeout=1)

        cv2.destroyAllWindows()

        print("Servidor finalizado.")


if __name__ == "__main__":
    main()
