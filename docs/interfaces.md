---
layout: default
title: "Interfaces TCP/IP y scripts"
nav_order: 55
parent: "Documentación"
---

<style>
.mod-hero{background:linear-gradient(125deg,#173842,#28616b);color:#fff;padding:1.35rem 1.55rem;border-radius:12px;margin:1rem 0 1.5rem}.mod-hero h1{color:#fff!important;margin:.25rem 0 .5rem}.mod-hero p{color:#e5f1f2;margin:.25rem 0}.mod-eq{overflow-x:auto;border-left:3px solid #82a9ad;background:#f5f9fa;color:#173c44;padding:.55rem .8rem;margin:.9rem 0;border-radius:4px}.arch-note,.arch-warn{padding:.8rem 1rem;border-left:3px solid #82a9ad;background:#eef5f5;margin:1rem 0;color:#173c44}.arch-warn{border-color:#bd8752;background:#fff6e8}.mod-steps{display:grid;gap:.5rem;grid-template-columns:repeat(auto-fit,minmax(135px,1fr));margin:1rem 0}.mod-steps div{border:1px solid #c7dadd;background:#f4f9f9;border-radius:8px;padding:.7rem}.mod-steps strong{display:block;color:#28616b}
</style>
<script>
window.MathJax = window.MathJax || {tex:{inlineMath:[['\\(','\\)']],displayMath:[['\\[','\\]']]},options:{skipHtmlTags:['script','noscript','style','textarea','pre','code']}};
</script>
<script defer src="https://cdn.jsdelivr.net/npm/mathjax@3.2.2/es5/tex-chtml.js"></script>

<div class="mod-hero"><p class="q-kicker" style="color:#b8e0df">DOCUMENTACIÓN TÉCNICA · QCAR 1</p><h1>Interfaces TCP/IP y scripts</h1><p>Contratos de datos, puertos, formatos binarios y catálogo de código descargable.</p></div>

## Interfaces de comunicación

Los paquetes tienen formatos propios; TCP transporta bytes ordenados y no preserva límites de mensaje. Los receptores deben reconstruir la longitud acordada o delimitar JPEG. Las direcciones son las guardadas en el SLX, no requisitos universales.

| TCP | Flujo | Datos |
|---:|---|---|
| 18006 | Simulink → PC visión | JPEG |
| 18007 | PC visión → Simulink | 60 float32 (6 × 10) |
| 18001 | PC VICON → Simulink | 3 doubles |
| 18003 / 18004 / 18005 | Simulink → comparador | Wheel / VICON / EKF, 3 doubles |
| 18020 | Simulink → ICP | LICP, 4332 bytes |
| 18021 | ICP → Simulink | 6 doubles |
| 18000 | ICP → comparador | Pose, 3 doubles |
| 18130 / 18131 | Simulink ↔ asistente | Pulsos / modo, 1 double |
| 18120 | Simulink → alertas | 6 uint8 |

Los servicios de visión, ICP, comparador y voz se configuran en `192.168.2.11` y VICON en `192.168.2.16`. Las ramas VO y cámara ojo de pez están comentadas. Cambiar las IP y rutas según el laboratorio.

## Contratos binarios
| Flujo | Serialización | Longitud |
|---|---|---:|
| Detección | JPEG por marcadores, respuesta 60 float32 | 240 bytes de respuesta |
| Pose | `<3d` little-endian, x/y/theta | 24 bytes |
| ICP bruto | `<4sII` + 3×360 float32 | 4332 bytes |
| ICP relativo | `<6d`: contador, ancla, actual, dx, dy, dtheta | 48 bytes |
| Modo y pulsos | double little-endian | 8 bytes |
| Alertas | 6 uint8 | 6 bytes |

En TCP la lectura puede fragmentar paquetes o juntar varios. El receptor debe acumular bytes hasta tener la longitud acordada; JPEG requiere identificar marcadores. Un timeout de lectura o pérdida de conexión no significa automáticamente que el vehículo esté detenido. Las secuencias ICP permiten asociar clones históricos; los tres doubles de pose no llevan timestamp de adquisición, por lo que el comparador utiliza el de recepción. Las direcciones IP son privadas de laboratorio y deben cambiarse al migrar de red.

## Biblioteca de código

Todos los `.m` de la tabla se extrajeron directamente de los elementos `script` de Stateflow que contienen las MATLAB Functions. No se reescribieron sus algoritmos. Las funciones auxiliares internas se conservan en el mismo archivo. Los nombres de archivo de descarga reflejan el nombre de la función; la copia alternativa de la RNA de semáforos tiene un sufijo para distinguirla. Para usar esa copia como función independiente, renombrarla al nombre de su declaración. Las funciones extraídas no sustituyen la configuración de tipos, dimensiones, bibliotecas QUARC ni las conexiones del modelo.

<div class="arch-nav"><a href="{{ '/assets/arquitectura/descargas/QCar1_hardware_deteciones4_v6.slx' | relative_url }}" download>Descargar modelo SLX</a><a href="{{ '/assets/arquitectura/descargas/codigo-arquitectura.zip' | relative_url }}" download>Descargar código completo ZIP</a></div>

| Ruta del bloque en SLX | Función descargable | Uso guardado |
|---|---|---|
| `ADD DISTANCE` | [addDepth]({{ '/assets/arquitectura/matlab/addDepth.m' | relative_url }}) | Presente en ruta habilitada |
| `Asistente de voz/MATLAB Function` | [GestorModoManejo]({{ '/assets/arquitectura/matlab/GestorModoManejo.m' | relative_url }}) | Presente en ruta habilitada |
| `Asistente de voz/MATLAB Function1` | [contar_pulsos]({{ '/assets/arquitectura/matlab/contar_pulsos.m' | relative_url }}) | Presente en ruta habilitada |
| `Eye Fish  Frontal/MATLAB Function1` | [contar_frames]({{ '/assets/arquitectura/matlab/contar_frames.m' | relative_url }}) | Rama comentada |
| `Eye Fish  Frontal/MATLAB Function2` | [contar_enviados]({{ '/assets/arquitectura/matlab/contar_enviados.m' | relative_url }}) | Rama comentada |
| `kalman pose/MATLAB Function` | [ekf_fusion]({{ '/assets/arquitectura/matlab/ekf_fusion.m' | relative_url }}) | Presente en ruta habilitada |
| `LIDAR Odometry/MATLAB Function` | [guardaRef]({{ '/assets/arquitectura/matlab/guardaRef.m' | relative_url }}) | Rama comentada |
| `LIDAR Odometry/MATLAB Function5` | [fcn]({{ '/assets/arquitectura/matlab/fcn.m' | relative_url }}) | Presente en ruta habilitada |
| `LimitadorVelocidad` | [limitador_velocidad_adas_qcar1]({{ '/assets/arquitectura/matlab/limitador_velocidad_adas_qcar1.m' | relative_url }}) | Presente en ruta habilitada |
| `MATLAB Function` | [empaquetar_estado_rna]({{ '/assets/arquitectura/matlab/empaquetar_estado_rna.m' | relative_url }}) | Presente en ruta habilitada |
| `MATLAB Function1` | [alerta_semaforo_voz]({{ '/assets/arquitectura/matlab/alerta_semaforo_voz.m' | relative_url }}) | Presente en ruta habilitada |
| `MATLAB Function2` | [adas_throttle_rna]({{ '/assets/arquitectura/matlab/adas_throttle_rna.m' | relative_url }}) | Presente en ruta habilitada |
| `MATLAB Function3` | [adas_semaforo]({{ '/assets/arquitectura/matlab/adas_semaforo.m' | relative_url }}) | Rama comentada |
| `MATLAB Function6` | [adas_carril]({{ '/assets/arquitectura/matlab/adas_carril.m' | relative_url }}) | Presente en ruta habilitada |
| `MATLAB Function7` | [adas_conos]({{ '/assets/arquitectura/matlab/adas_conos.m' | relative_url }}) | Rama comentada |
| `Red Neuronal Predictor Infracciónes Señalmientos` | [ADAS_RNA_senalamientos]({{ '/assets/arquitectura/matlab/ADAS_RNA_senalamientos.m' | relative_url }}) | Presente en ruta habilitada |
| `red neuronal semaforos prediccion` | [ADAS_RNA_semaforos]({{ '/assets/arquitectura/matlab/ADAS_RNA_semaforos.m' | relative_url }}) | Presente en ruta habilitada |
| `red neuronal semaforos prediccion1` | [ADAS_RNA_semaforos]({{ '/assets/arquitectura/matlab/ADAS_RNA_semaforos_alternativa.m' | relative_url }}) | Rama comentada |
| `Subsystem/MATLAB Function1` | [corregir_imu]({{ '/assets/arquitectura/matlab/corregir_imu.m' | relative_url }}) | Presente en ruta habilitada |
| `Subsystem/MATLAB Function2` | [estimar_yaw]({{ '/assets/arquitectura/matlab/estimar_yaw.m' | relative_url }}) | Presente en ruta habilitada |
| `VISUAL ODOMETRY/vo_depth_u8` | [vo_depth_u8]({{ '/assets/arquitectura/matlab/vo_depth_u8.m' | relative_url }}) | Rama comentada |
| `VISUAL ODOMETRY/vo_pack` | [vo_pack]({{ '/assets/arquitectura/matlab/vo_pack.m' | relative_url }}) | Rama comentada |
| `VISUAL ODOMETRY/vo_unpack` | [vo_unpack]({{ '/assets/arquitectura/matlab/vo_unpack.m' | relative_url }}) | Rama comentada |
| `volante/MATLAB Function` | [detectar_boton4]({{ '/assets/arquitectura/matlab/detectar_boton4.m' | relative_url }}) | Presente en ruta habilitada |
| `volante/MATLAB Function1` | [adaptador_qcar]({{ '/assets/arquitectura/matlab/adaptador_qcar.m' | relative_url }}) | Presente en ruta habilitada |
| `WHEEL Odometry/MATLAB Function1` | [odometria_encoder_gyro]({{ '/assets/arquitectura/matlab/odometria_encoder_gyro.m' | relative_url }}) | Presente en ruta habilitada |

### Scripts de soporte

| Programa | Propósito |
|---|---|
| [servidor_qcar_best2_jpeg.py]({{ '/assets/arquitectura/python/servidor_qcar_best2_jpeg.py' | relative_url }}) | Inferencia ONNX y transferencia JPEG |
| [lidar_odometry.py]({{ '/assets/arquitectura/python/lidar_odometry.py' | relative_url }}) | ICP point-to-line con Huber |
| [vicon.py]({{ '/assets/arquitectura/python/vicon.py' | relative_url }}) | SDK VICON y pose TCP |
| [comparar_odometrias.py]({{ '/assets/arquitectura/python/comparar_odometrias.py' | relative_url }}) | Evaluación de trayectorias |
| [qcar_map2.py]({{ '/assets/arquitectura/python/qcar_map2.py' | relative_url }}) | Construcción del grafo |
| [asistente_voz_simulink2.py]({{ '/assets/arquitectura/python/asistente_voz_simulink2.py' | relative_url }}) | Reconocimiento de voz y modo |
| [alertas_qcar_tcp.py]({{ '/assets/arquitectura/python/alertas_qcar_tcp.py' | relative_url }}) | Reproducción de audios |

### Inventario verificable del modelo

Los archivos CSV contienen el inventario estático completo: 942 entradas de bloque y 877 ramas de cable XML en 40 sistemas (incluyen adaptadores internos, bloques comentados y wrappers Stateflow). No equivalen a un número de algoritmos activos. Las conexiones Goto/From se representan por su etiqueta en el inventario de bloques, no como cables directos adicionales.

- [Inventario de bloques, etiquetas y valores]({{ '/assets/arquitectura/inventario/bloques.csv' | relative_url }})
- [Origen y destino de cada rama de cable]({{ '/assets/arquitectura/inventario/conexiones.csv' | relative_url }})
- [Resumen por sistema XML]({{ '/assets/arquitectura/inventario/sistemas.csv' | relative_url }})
- [Índice de las 26 funciones extraídas]({{ '/assets/arquitectura/inventario/funciones.csv' | relative_url }})

## Servicios separados de semáforos
La infraestructura ESP32 usa HTTP/JSON a través de Flask (puerto 5000) y servidores ESP32 (puerto 80); es independiente del TCP binario del ADAS. La cámara reconoce la señal física, no recibe directamente su estado por HTTP. Véase [Plataforma y pista]({{ '/docs/pista.html' | relative_url }}).

---
[Arquitectura general e inventario del SLX]({{ '/docs/arquitectura.html' | relative_url }}) · [Interfaces y código fuente]({{ '/docs/interfaces.html' | relative_url }})
