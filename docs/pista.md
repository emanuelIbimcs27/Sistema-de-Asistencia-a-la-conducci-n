---
layout: default
title: "Plataforma y pista"
nav_order: 1
parent: "Documentación"
---

# Plataforma y pista

El QCar 1 combina cámara RGB-D, LiDAR 2D, IMU, encoder, tracción y dirección. El conductor utiliza un volante con pedales. Simulink selecciona las consignas según el modo manual o asistido y conserva señales para evaluar el recorrido.

La pista contiene un alto, dos ceda el paso, una glorieta y dos límites señalizados de 20 y 50 km/h. Los cuatro semáforos físicos tienen soportes fabricados para el circuito, luces LED y controladores ESP32. Un panel en Python/Flask coordina los colores por Wi-Fi mediante peticiones HTTP y permite establecer ciclos independientes o simultáneos. Para evaluar cruces, el proyecto identifica tres líneas de alto de semáforo.

<figure><img src="{{ '/assets/figuras/semaforo.jpg' | relative_url }}" alt="Vista frontal del semáforo construido a escala"><figcaption>Semáforo del circuito. Presentación final, lámina 23.</figcaption></figure>

## Referencia espacial

La captura con VICON permite recorrer y registrar los carriles en el mismo marco que se usa para dibujar las trayectorias. El mapa final presentado contiene 867 nodos, 877 aristas, 10 bifurcaciones y 10 uniones. La orientación asignada a los nodos ayuda a distinguir carriles próximos recorridos en sentidos opuestos.

<figure><img src="{{ '/assets/figuras/mapa.jpg' | relative_url }}" alt="Mapa dirigido de los carriles generado a partir de recorridos físicos"><figcaption>Mapa de la pista presentado en la lámina 29.</figcaption></figure>
