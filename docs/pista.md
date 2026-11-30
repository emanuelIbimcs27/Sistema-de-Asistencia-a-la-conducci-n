---
layout: default
title: "Plataforma y pista"
nav_order: 1
parent: "Documentación"
---

# Plataforma y pista
La IBERO dispone de QCar 1, una plataforma de investigación a escala 1:10 con cámara RGB-D, LiDAR 2D, IMU, encoder, actuadores y cómputo. Un volante con pedales representa las entradas humanas y un modelo Simulink/QUARC integra sensores, control y comunicación.

<figure><a href="{{ '/assets/adas-v2/pista.jpg' | relative_url }}"><img loading="lazy" src="{{ '/assets/adas-v2/pista.jpg' | relative_url }}" alt="Testbed urbano, lámina 21"></a><figcaption>Testbed urbano, lámina 21 · Presentación final del proyecto. Seleccionar para ampliar.</figcaption></figure>

<figure><a href="{{ '/assets/adas-v2/senales.jpg' | relative_url }}"><img loading="lazy" src="{{ '/assets/adas-v2/senales.jpg' | relative_url }}" alt="Señales fabricadas, lámina 22"></a><figcaption>Señales fabricadas, lámina 22 · Presentación final del proyecto. Seleccionar para ampliar.</figcaption></figure>

## Ubicación de los elementos viales
<figure class="q-evidence"><a href="{{ '/assets/adas-v2/pista-anotada.png' | relative_url }}" target="_blank" rel="noopener"><img loading="lazy" src="{{ '/assets/adas-v2/pista-anotada.png' | relative_url }}" alt="Fotografía anotada del circuito"></a><figcaption><strong>Fotografía anotada del circuito.</strong> Imagen aportada por el equipo: se identifican alto, ceda el paso, glorieta, cuatro semáforos y las señales de 20 y 50 km/h. Las flechas son anotaciones de referencia, no un mapa métrico. Seleccionar para ampliar.</figcaption></figure>

| Elemento | Cantidad | Función experimental |
|---|---:|---|
| Alto | 1 | Detención programada |
| Ceda | 2 | Reducción de velocidad |
| Glorieta | 1 | Reducción de velocidad |
| Límites 20 y 50 | 2 | Cambio de referencia ISA |
| Semáforos ESP32 | 4 | Rojo, amarillo, verde configurables |
El panel Flask (según lámina 23, puerto 5000) envía órdenes HTTP a ESP32 sobre una red Wi-Fi compartida. La presentación incluye cuatro dispositivos; el protocolo de evaluación marca tres líneas de alto. No se adjuntó el código del panel ni firmware, por lo que los detalles se documentan a nivel de presentación.

<figure><a href="{{ '/assets/adas-v2/semaforos.jpg' | relative_url }}"><img loading="lazy" src="{{ '/assets/adas-v2/semaforos.jpg' | relative_url }}" alt="Semáforos y comunicación, lámina 23"></a><figcaption>Semáforos y comunicación, lámina 23 · Presentación final del proyecto. Seleccionar para ampliar.</figcaption></figure>
