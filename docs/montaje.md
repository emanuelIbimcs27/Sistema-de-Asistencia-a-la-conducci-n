---
layout: default
title: "Puesta en marcha y diagnóstico"
nav_order: 60
parent: "Documentación"
---

<style>
.mod-hero{background:linear-gradient(125deg,#173842,#28616b);color:#fff;padding:1.35rem 1.55rem;border-radius:12px;margin:1rem 0 1.5rem}.mod-hero h1{color:#fff!important;margin:.25rem 0 .5rem}.mod-hero p{color:#e5f1f2;margin:.25rem 0}.mod-eq{overflow-x:auto;border-left:3px solid #82a9ad;background:#f5f9fa;color:#173c44;padding:.55rem .8rem;margin:.9rem 0;border-radius:4px}.arch-note,.arch-warn{padding:.8rem 1rem;border-left:3px solid #82a9ad;background:#eef5f5;margin:1rem 0;color:#173c44}.arch-warn{border-color:#bd8752;background:#fff6e8}.mod-steps{display:grid;gap:.5rem;grid-template-columns:repeat(auto-fit,minmax(135px,1fr));margin:1rem 0}.mod-steps div{border:1px solid #c7dadd;background:#f4f9f9;border-radius:8px;padding:.7rem}.mod-steps strong{display:block;color:#28616b}
</style>
<script>
window.MathJax = window.MathJax || {tex:{inlineMath:[['\\(','\\)']],displayMath:[['\\[','\\]']]},options:{skipHtmlTags:['script','noscript','style','textarea','pre','code']}};
</script>
<script defer src="https://cdn.jsdelivr.net/npm/mathjax@3.2.2/es5/tex-chtml.js"></script>

<div class="mod-hero"><p class="q-kicker" style="color:#b8e0df">DOCUMENTACIÓN TÉCNICA · QCAR 1</p><h1>Puesta en marcha y diagnóstico</h1><p>Procedimiento reproducible, requisitos, comprobaciones y resolución de fallas.</p></div>

## Puesta en marcha y límites de reproducibilidad

Instalar MATLAB/Simulink y QUARC compatibles con QCar 1, preparar los CSV del mapa y cargar `MAPA_QCAR`, disponer de pesos ONNX y `modelo_semaforos.mat`, instalar los módulos Python correspondientes, configurar los audios y la clave de Groq mediante variables de entorno y comprobar los puertos de los servidores. Verificar el enlace VICON y los ejes de coordenadas antes de habilitar el movimiento. El código descargable incluye únicamente archivos disponibles; no se adjuntaron los pesos binarios, mapa CSV final, SDK propietario ni la carpeta de audios. No se han compilado o ejecutado Simulink, QUARC, Arduino ni los scripts con el hardware.

La inspección corresponde al SLX (6), no a una captura en ejecución. Las veinte capturas son evidencia visual del equipo de la versión anterior, y se interpretan junto con el archivo (6). No se recibió una vista panorámica única; el diagrama general es una síntesis propia. Las ramas comentadas (`VISUAL ODOMETRY`, `Eye Fish Frontal`, `adas_conos`, `adas_semaforo` y predictor alternativo) quedan disponibles para trazabilidad, no como funciones activas demostradas. El prototipo opera en una pista experimental; sus decisiones y límites no son una certificación SAE ni un sistema autorizado para vías públicas.

## Requisitos por equipo
| Equipo / función | Dependencias y archivos |
|---|---|
| PC Simulink | MATLAB, Simulink, QUARC compatible, SLX, CSV del mapa, modelo_semaforos.mat |
| PC inferencia | Python, OpenCV, NumPy, ONNX Runtime GPU, CUDA/cuDNN compatibles, ONNX |
| PC ICP y comparador | Python, NumPy, SciPy, Matplotlib |
| PC VICON | VICON Tracker y DataStream SDK, objeto Qcar2 configurado |
| PC voz | groq, sounddevice, soundfile, edge-tts, pygame, clave de entorno, MP3 |

Los servicios pueden convivir en una PC si los puertos y recursos no colisionan. Mantener los equipos en una red privada, no exponer los servicios 0.0.0.0 a internet.

## Secuencia de puesta en marcha
1. Con el vehículo inmovilizado, verificar alimentación, conectividad, calibración de cámara e IMU y objeto VICON sin oclusión.
2. Preparar los CSV del mapa y ejecutar `cargar_mapa_qcar.m`. Revisar el origen, convención angular y sentido del recorrido.
3. Instalar dependencias en un entorno virtual. Colocar el ONNX y `modelo_semaforos.mat` donde los scripts y el modelo puedan leerlos. Configurar clave Groq y audios.
4. Revisar los comandos del callback `InitFcn` y rutas locales; iniciar manualmente los servicios que no se levanten con él. Evitar ejecutar comparador y mapa en el mismo puerto 18004.
5. Verificar la inicialización QUARC y los estados de Stream Client; observar detecciones, distancia, pose, velocidad, modo manual y luces con el vehículo inmóvil.
6. Comprobar señales de mando, dirección y retorno manual al perder el latido del asistente. Probar a baja velocidad, con espacio libre y supervisión.
7. Habilitar únicamente el Host Disk correspondiente al ensayo, configurar la carpeta y guion. Guardar MAT con un nombre distinto por corrida.
8. Exportar el registro con el esquema adecuado y verificar unidades, número de columnas y datos nuevos. No mezclar el dataset de entrenamiento con validación final.

## Diagnóstico por síntoma
| Síntoma | Comprobación |
|---|---|
| No compila modelo | Dependencias QUARC, modelo_semaforos.mat, MAPA_QCAR y dimensiones |
| No hay cajas | Puertos 18006/18007, proveedor CUDA, ONNX, formato JPEG y RGB |
| Distancias −1 o 99 | ROI, intrínsecos, oclusión, rango y códigos de profundidad |
| No hay VICON | Tracker, objeto Qcar2, puerto 18001, ejes, oclusión |
| ICP se desvía | Orientación física, calidad de rango, correspondencias y secuencia |
| EKF rechaza mucho ICP | Clones, secuencias, covarianzas, gate y convención de giro |
| No cambia modo | Pulsos, clave Groq, heartbeat y estado TCP |
| No se oye alerta | MP3, salida de sonido, cola, transición de estado, constante de carril |
| No se guarda MAT | Host Initialize, Host Disk habilitado, ruta y guion |

## Descargas
[Modelo SLX]({{ '/assets/arquitectura/descargas/QCar1_hardware_deteciones4_v6.slx' | relative_url }}) · [Biblioteca MATLAB/Python]({{ '/assets/arquitectura/descargas/codigo-arquitectura.zip' | relative_url }}) · [Callback InitFcn]({{ '/assets/arquitectura/matlab/InitFcn_original.m' | relative_url }})

---
[Arquitectura general e inventario del SLX]({{ '/docs/arquitectura.html' | relative_url }}) · [Interfaces y código fuente]({{ '/docs/interfaces.html' | relative_url }})
