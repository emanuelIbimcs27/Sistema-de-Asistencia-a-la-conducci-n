from flask import Flask, render_template, request, jsonify
import requests
import json
import os
import threading
import time

app = Flask(__name__)

CONFIG_FILE = "devices.json"
sequence_stop = {}

DEFAULT_DEVICES = [
    {"id": 1, "name": "Semáforo 1", "ip": "172.22.61.101"},
    {"id": 2, "name": "Semáforo 2", "ip": "172.22.61.102"},
    {"id": 3, "name": "Semáforo 3", "ip": "172.22.61.103"},
    {"id": 4, "name": "Semáforo 4", "ip": "172.22.61.104"},
]

# ==========================================
# CONFIGURACION DE DISPOSITIVOS
# ==========================================

def load_devices():
    if not os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(
                DEFAULT_DEVICES, f,
                indent=2, ensure_ascii=False
            )
        return DEFAULT_DEVICES

    with open(CONFIG_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_devices(devices):
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(
            devices, f,
            indent=2, ensure_ascii=False
        )


def get_device(device_id):
    for d in load_devices():
        if int(d["id"]) == int(device_id):
            return d
    return None


def url_for_device(d, path):
    ip = d["ip"].strip()

    if not ip.startswith(("http://", "https://")):
        ip = "http://" + ip

    return ip.rstrip("/") + path


# ==========================================
# COMUNICACION CON ESP32
# ==========================================

def send_color(d, color):
    try:
        r = requests.post(
            url_for_device(d, "/api/color"),
            json={"color": color},
            timeout=2
        )

        if "application/json" in r.headers.get(
            "Content-Type", ""
        ):
            data = r.json()
        else:
            data = {"raw": r.text}

        return r.ok, data

    except Exception as e:
        return False, {"error": str(e)}


def get_state(d):
    try:
        r = requests.get(
            url_for_device(d, "/api/state"),
            timeout=1.3
        )
        return r.ok, r.json()

    except Exception as e:
        return False, {"error": str(e)}


# ==========================================
# INTERFAZ FLASK
# ==========================================

@app.get("/")
def index():
    return render_template("index.html")


@app.get("/api/devices")
def devices():
    return jsonify(load_devices())


@app.post("/api/devices")
def update_devices():
    data = request.get_json(force=True)
    devices = data.get("devices", [])

    if len(devices) != 4:
        return jsonify({
            "error": "Se requieren 4 dispositivos"
        }), 400

    save_devices(devices)
    return jsonify({"ok": True})


@app.get("/api/status")
def status():
    out = []

    for d in load_devices():
        ok, state = get_state(d)

        out.append({
            "id": d["id"],
            "name": d["name"],
            "ip": d["ip"],
            "online": ok,
            "state": state
        })

    return jsonify(out)


# ==========================================
# CONTROL INDEPENDIENTE
# ==========================================

@app.post("/api/device/<int:device_id>/color")
def color(device_id):
    d = get_device(device_id)

    if not d:
        return jsonify({
            "error": "Dispositivo no encontrado"
        }), 404

    data = request.get_json(force=True)
    c = str(data.get("color", "")).lower()

    if c not in ("green", "yellow", "red", "off"):
        return jsonify({
            "error": "Color inválido"
        }), 400

    # Detener secuencia previa al usar
    # el control manual
    old = sequence_stop.get(device_id)

    if old:
        old.set()

    ok, res = send_color(d, c)

    return jsonify({
        "ok": ok,
        "result": res
    }), (200 if ok else 502)


# ==========================================
# CORRECCION DE SECUENCIA SEMAFORO
# ==========================================

def preparar_secuencia(steps, repeat):

    # Si recibimos la secuencia tradicional
    # rojo -> amarillo -> verde
    # insertamos amarillo al final.

    colores = [s["color"] for s in steps]

    if colores == ["red", "yellow", "green"]:

        tiempo_amarillo = float(
            steps[1]["seconds"]
        )

        nueva_secuencia = [
            dict(steps[0]),
            dict(steps[1]),
            dict(steps[2]),
            {
                "color": "yellow",
                "seconds": tiempo_amarillo
            }
        ]

        # Si no se repite, terminar en rojo
        if not repeat:
            nueva_secuencia.append({
                "color": "red",
                "seconds": float(
                    steps[0]["seconds"]
                )
            })

        return nueva_secuencia

    # Otras secuencias personalizadas
    # permanecen sin modificaciones
    return steps


# ==========================================
# EJECUTAR SECUENCIA
# ==========================================

def sequence_worker(device_id, steps, repeat, stop_evt):

    d = get_device(device_id)

    if not d:
        return

    steps = preparar_secuencia(steps, repeat)

    print(
        f"Semaforo {device_id}: "
        f"{[s['color'] for s in steps]}"
    )

    while not stop_evt.is_set():

        for step in steps:

            if stop_evt.is_set():
                break

            color_actual = step["color"]
            duracion = float(step["seconds"])

            print(
                f"Semaforo {device_id}: "
                f"{color_actual} durante "
                f"{duracion} segundos"
            )

            ok, resultado = send_color(
                d, color_actual
            )

            if not ok:
                print(
                    f"Error al enviar {color_actual}: "
                    f"{resultado}"
                )
                return

            # Espera interrumpible
            if stop_evt.wait(duracion):
                break

        if not repeat:
            break

    print(
        f"Secuencia finalizada: "
        f"Semaforo {device_id}"
    )


# ==========================================
# INICIAR SECUENCIA
# ==========================================

@app.post("/api/device/<int:device_id>/sequence/start")
def start_sequence(device_id):

    d = get_device(device_id)

    if not d:
        return jsonify({
            "error": "Dispositivo no encontrado"
        }), 404

    data = request.get_json(force=True)

    steps = data.get("steps", [])
    repeat = bool(data.get("repeat", False))

    if not steps:
        return jsonify({
            "error": "Secuencia vacía"
        }), 400

    for s in steps:

        if s.get("color") not in (
            "green", "yellow", "red", "off"
        ):
            return jsonify({
                "error": "Color inválido"
            }), 400

        try:
            duracion = float(
                s.get("seconds", 0)
            )

            if not (0 < duracion <= 86400):
                raise ValueError()

        except (ValueError, TypeError):
            return jsonify({
                "error": "Duración inválida"
            }), 400

    # Detener secuencia anterior
    old = sequence_stop.get(device_id)

    if old:
        old.set()

    # Crear nueva secuencia
    evt = threading.Event()
    sequence_stop[device_id] = evt

    threading.Thread(
        target=sequence_worker,
        args=(device_id, steps, repeat, evt),
        daemon=True
    ).start()

    return jsonify({
        "ok": True,
        "sequence": preparar_secuencia(
            steps, repeat
        )
    })


# ==========================================
# DETENER SECUENCIA
# ==========================================

@app.post("/api/device/<int:device_id>/sequence/stop")
def stop_sequence(device_id):

    evt = sequence_stop.get(device_id)

    if evt:
        evt.set()

    d = get_device(device_id)

    if not d:
        return jsonify({
            "error": "Dispositivo no encontrado"
        }), 404

    ok, res = send_color(d, "off")

    return jsonify({
        "ok": ok,
        "result": res
    }), (200 if ok else 502)


# ==========================================
# INICIAR FLASK
# ==========================================

if __name__ == "__main__":

    print("Panel: http://127.0.0.1:5000")

    app.run(
        host="0.0.0.0",
        port=5000,
        threaded=True
    )
