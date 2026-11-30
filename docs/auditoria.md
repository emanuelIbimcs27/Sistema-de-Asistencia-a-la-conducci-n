---
layout: default
title: "Consistencia y alcance técnico"
nav_order: 85
parent: "Reporte"
---

# Consistencia y alcance técnico
Esta página reúne las diferencias que deben resolverse antes de fijar una versión definitiva del reporte. No se modificaron algoritmos.

| Hallazgo | Evidencia | Acción recomendada |
|---|---|---|
| Pose lateral VICON, no EKF | SLX Mux4 recibe x/y/theta_VICON; `MATLAB Function6` | Actualizar diagrama o demostrar recableado a EKF y revalidar |
| Nueve clases vs comentario de siete | Notebook devuelve IDs 0–8; servidor comenta 11×8400 | Confirmar ONNX real, forma y orden de clases |
| Modo 2 | Python lo reconoce; switches no constituyen autonomía certificada | Describir como modo software y validar comportamiento |
| Alertas laterales | Entrada 3 de alertas_voz se conecta a constante 0 | Verificar estado y audio antes de reportar cobertura |
| Dos predictores de semáforo y rama conos/VO | Bloques adicionales en SLX | Identificar rama activa y no presentar como producto validado |
| F1 semáforo | regla base 0.860 > red relativa 0.789 | Incluir baseline y explicar selección |
| Criterios de alto | controlador intenta 2 s; juez ≥0.5 s | Diferenciar diseño vs métrica |
| Ceda/glorieta | protocolo reduce velocidad; no hay tráfico | No afirmar preferencia real verificada |
| Resultados de detección | presentación y notebook con métricas diferentes | Registrar versión/split/entorno |
| Voz | 7 acciones contrarias de 62 | Validar confirmación y respaldo físico |

La inspección es estática. No se ejecutaron QCar, Simulink/QUARC, modelos entrenados ni servicios TCP con hardware. El enlace de Drive no se abrió y falta el código de generación de MP3, VO y firmware. Las referencias legales se usan para contexto; el prototipo no cumple automáticamente normas ISO, UN ni SAE.

## Verificación visual de la revisión V3

| Captura | Observación y efecto |
|---|---|
| 01 · RGB-D | Anotación 1280 × 720 a 30 fps frente a 640 × 480 del servidor. Confirmar resolución y correspondencia de coordenadas. |
| 05 · Carril | VICON entra al control lateral; MAPA_QCAR se usa como referencia. |
| 08 · Voz | El estado lateral está sustituido por una constante cero. |
| 10 y 12 · Odometría | La rama VO aparece atenuada. No se considera evidencia de operación. |
| 11 · Ángulos | La entrada de theta_lidar aparece sin fuente conectada; comprobar el Scope. |
| 13 · EKF | theta_wheel se conecta a theta_wheel_in y yaw_imu_in. Revisar intención del diseño. |
| 15 · I/O | Los selectores activan ADAS con modo_final > 0.5; no distinguen 1 de 2. |
| 07 · Registro | El registro general aparece atenuado; verificar habilitación y archivos producidos. |

Las observaciones describen las capturas recibidas, no cambios aplicados al SLX.
