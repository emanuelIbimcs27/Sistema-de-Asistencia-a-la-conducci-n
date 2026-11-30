---
layout: default
title: Puesta en marcha y diagnóstico
parent: Documentación
nav_order: 60
---

# Puesta en marcha y diagnóstico

El orden siguiente reúne las dependencias de los scripts y del modelo entregados. La revisión del cableado se hizo sobre el archivo SLX guardado. La ejecución física requiere el equipo de laboratorio, su configuración de QUARC y los archivos de calibración y pesos correspondientes.

| Paso | Preparación | Señal de que el paso funciona |
|---|---|---|
| 1. Preparar el mapa | Habilitar el sujeto VICON y transmitir con `vicon.py`. Si hace falta regenerar los carriles, grabar una sesión con `qcar_map2.py` y exportar los CSV. | El mapa muestra continuidad, sentido de circulación y bifurcaciones reconocibles. |
| 2. Preparar MATLAB | Situar los dos CSV en la ruta esperada, ejecutar `cargar_mapa_qcar.m` y poner `modelo_semaforos.mat` en el path de compilación. Revisar el destino QCar y los nombres de dispositivo configurados en QUARC. | El workspace contiene `MAPA_QCAR` de cinco columnas. El modelo resuelve el bloque Constant y los pesos. |
| 3. Iniciar percepción y localización | En sus respectivos equipos, abrir el servidor ONNX y el de ICP. Para comparar trayectorias, cerrar el mapeador antes de abrir el comparador. | Llega una caja con confianza y distancia. Cambian las secuencias de barrido y la pose VICON. |
| 4. Preparar interacción | Generar los MP3 una vez. Abrir el receptor de avisos y el servicio de voz con micrófono, bocinas y la variable local `GROQ_API_KEY`. | La orden por botón cambia el modo y se oye la confirmación. Un cambio de fase produce un solo aviso. |
| 5. Comprobar mandos | En el puesto de pruebas del laboratorio, comprobar manual, dirección, pedal y luces. Seleccionar asistido y observar los selectores antes de iniciar la vuelta. | `modo_final`, pedal previo, pedal aplicado y luces muestran el cambio esperado. |
| 6. Registrar una vuelta | Elegir el bloque Host Disk según el esquema requerido, comprobar destino y anotar caso, vuelta, versión del modelo y configuración. | El MAT contiene los canales esperados. El esquema de entrenamiento puede convertirse con `exportar_vuelta_csv.m`. |

## Cuando una señal se queda en cero

| Síntoma | Primera comprobación |
|---|---|
| Hay video y faltan detecciones en Simulink | Comprobar por separado la conexión JPEG y la conexión de respuesta. Revisar proveedor CUDA, pesos y tamaño recibido. |
| Hay cajas pero falta distancia | Inspeccionar profundidad válida e intrínsecos en `ADD DISTANCE`. Comprobar si el valor representa ausencia o fuera de rango. |
| La trayectoria se ve girada | Verificar convención de ejes, rumbo inicial del segmento y orientación del vehículo en la pista. |
| El EKF sigue la rueda durante un tramo | Revisar si hay paquetes 18021, correspondencia de secuencias y rechazos por innovación. |
| No se oye el semáforo | Seguir `color_sem` y `alerta_semaforo` hasta el segundo byte del paquete en 18120. Revisar MP3 y dispositivo de salida. |
| El exportador rechaza el MAT | Identificar qué Mux alimentó Host Disk. Los registros de evaluación de 18/34 canales y el de entrenamiento tienen estructuras diferentes. |
