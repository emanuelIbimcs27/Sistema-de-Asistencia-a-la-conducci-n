---
layout: default
title: "Interfaces TCP/IP y scripts"
nav_order: 55
parent: "Documentación"
---

# Interfaces TCP/IP y scripts
Los siguientes contratos se extraen de scripts adjuntos y del SLX. Los puertos corresponden al servidor de cada intercambio, no siempre al mismo equipo. Ajustar IP y firewall local sin exponer servicios al Internet.

| Puerto | Productor → consumidor | Formato / contenido |
|---:|---|---|
| 18001 | PC VICON → Simulink | 3 doubles LE: x,y,theta |
| 18004 | Simulink → comparador o mapeador | 3 doubles LE de VICON |
| 18003 | Simulink → comparador | Wheel, 3 doubles LE |
| 18005 | Simulink → comparador | EKF, 3 doubles LE |
| 18000 | LiDAR Python → comparador | Pose ICP, 3 doubles LE |
| 18006 | Simulink → Python | JPEG delimitado por SOI/EOI |
| 18007 | Python → Simulink | 10×6 float32, 240 bytes |
| 18020 | Simulink → LiDAR Python | LICP, cabecera y escaneo |
| 18021 | LiDAR Python → Simulink | 6 doubles LE, 48 bytes: contador, seq_ancla, seq_actual, dx,dy,dtheta |
| 18120 | Simulink → alertas | 6 bytes de estado |
| 18130 | Simulink → asistente | double LE contador botón |
| 18131 | Asistente → Simulink | double LE modo |

## Inventario de código
| Archivo | Función | Dependencia de entrada |
|---|---|---|
| vicon.py | puente SDK a pose TCP | Tracker y Subject/Segment |
| qcar_map2.py | construcción de grafo | pose VICON retransmitida |
| cargar_mapa_qcar.m | importar nodos/aristas | CSV del mapa |
| lidar_odometry.py | ICP robusto | escaneos LICP |
| comparar_odometrias.py | visualización y error | poses vía TCP |
| servidor_qcar_best2_jpeg.py | detección GPU | ONNX y JPEG |
| asistente_voz_simulink2.py | comandos y modo | Groq, micrófono y botón |
| alertas_qcar_tcp.py | reproducción de eventos | seis estados y MP3 |
| generar_audios.py | generación de avisos (descripción del equipo) | no adjunto |
| exportar_vuelta_csv.m | MAT a CSV para predicción | Host Disk |
| entrenamiento.m | exportador de versión anterior | MAT |
| Q_car_detection_2026_v2.ipynb | YOLOv8 y ONNX | imágenes etiquetadas |
| Notebooks de predicción v3/v1 | clasificación por pasada | CSV y etiquetas |
| QCar1_hardware_deteciones4.slx | integración física | QUARC y dependencias |

Los nombres aquí se normalizaron quitando sufijos de descarga como `(1)` o `(5)`. El sitio documenta los archivos, no los redistribuye ni publica pesos, credenciales o datos privados.
