---
layout: default
title: "Puesta en marcha y diagnóstico"
nav_order: 60
parent: "Documentación"
---

# Puesta en marcha y diagnóstico
## Requisitos
MATLAB/Simulink, QUARC y soporte QCar; Python con numpy, scipy, matplotlib, opencv-python, onnxruntime-gpu, pygame, sounddevice, soundfile, groq, edge-tts; Vicon DataStream SDK en PC VICON. Instalar la versión de CUDA/cuDNN compatible con ONNX Runtime y el controlador de GPU. Pesos ONNX y MAT, CSV del mapa, MP3 y calibración VICON son necesarios; no todos se adjuntaron.
## Secuencia operativa sugerida
1. Encender QCar y PC, conectar red de laboratorio y comprobar área despejada; empezar en modo manual sin tracción.
2. Configurar VICON y ejecutar `vicon.py` en su PC; confirmar Subject/Segment y convención de ejes.
3. Si se genera mapa, ejecutar `qcar_map2.py`, recorrer la pista y cargar los CSV mediante `cargar_mapa_qcar.m` antes de compilar. No usar el puerto 18004 simultáneamente con comparador en la misma IP.
4. Iniciar comparador y `lidar_odometry.py`, verificar sockets 18000, 18020 y 18021.
5. Iniciar `servidor_qcar_best2_jpeg.py` con ONNX correcto y revisar shapes y CUDA.
6. Preparar MP3, iniciar alertas y asistente. Definir `GROQ_API_KEY` como variable de entorno local (no publicar la clave).
7. En Simulink, revisar IP, puertos, parámetros del hardware, modelos MAT, mapa, `Host Initialize` y rutas de Host Disk. Compilar con hardware seguro y comprobar manual antes de habilitar ADAS.
8. Mantener el QCar quieto al inicio para calibración; comprobar pose, velocidad, detecciones, alertas, selección de modo y salida de control.
9. Ejecutar un recorrido corto supervisado y guardar logs con versión, caso y vuelta.

## Diagnóstico
| Síntoma | Comprobación |
|---|---|
| TCP sin datos | IP, puerto, servidor activo, mismo formato y endian |
| CUDA no disponible | onnxruntime-gpu, CUDA, cuDNN, provider y versión |
| Detección 0/99/−1 | Confianza, RGB-D, intrínsecos y rango válido |
| Pose girada | Convención θ=0 +Y, calibración y sentido LiDAR |
| Error coder.load | modelo_semaforos.mat y variables requeridas |
| Compilación predictor | entradas det 7×10 y escalares velocidad/pedal |
| Modo vuelve a manual | latido de Python, timeout y estado TCP |
| Audio no se oye | carpeta audios, archivos, Pygame y estado recibido |
| Sin registro | Host Initialize, rutas, Mux, dimensiones y permiso |

## Seguridad experimental
No ensayar en vía pública. Mantener supervisión humana y espacio despejado; comprobar parada y recuperación manual. No confiar exclusivamente en voz, dada la confusión observada. No habilitar ramas no verificadas por el hecho de que existan en SLX.
