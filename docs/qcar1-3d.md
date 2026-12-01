---
layout: default
title: "QCar 1 en 3D"
parent: "Documentación"
nav_exclude: true
permalink: /qcar1-3d/
---

# Explorador interactivo del Quanser QCar 1

[Volver a Plataforma y pista]({{ '/docs/pista.html' | relative_url }})

Explora los 26 componentes del vehículo a escala 1:10. Selecciona una pieza para consultar su función, arrastra el conjunto para cambiar de perspectiva y utiliza la vista separada para reconocer los elementos internos.

<style>
.qcar-explorer-wrap{container-type:inline-size;border:1px solid #cedcde;border-radius:12px;overflow:hidden;background:#eef2ef;margin:1rem 0}
.qcar-explorer-frame{display:block;width:100%;height:650px;border:0}
@container (max-width: 650px){.qcar-explorer-frame{height:870px}}
.qcar-explorer-actions{display:flex;flex-wrap:wrap;gap:.6rem;margin:.7rem 0 1.1rem}
</style>

<div class="qcar-explorer-wrap"><iframe class="qcar-explorer-frame" title="Explorador interactivo de los componentes del Quanser QCar 1" src="{{ '/assets/qcar1/index.html' | relative_url }}" loading="lazy"></iframe></div>

[**Abrir visor sin menú lateral**]({{ '/assets/qcar1/index.html' | relative_url }}){: .btn .btn-primary }
[Descargar modelo GLB]({{ '/assets/qcar1/QCar1.glb' | relative_url }}){: .btn }

## Relación con el proyecto ADAS

La cámara RGB-D, el LiDAR, la IMU y el encoder aportan información para percepción y localización. El motor, servo y luces ejecutan las órdenes seleccionadas por Simulink. La tarjeta de E/S y la Jetson forman parte de la plataforma de adquisición y cómputo. Las cámaras CSI periféricas están representadas como equipamiento disponible, no como evidencia de que se emplearan en la cadena final.

**Alcance:** modelo didáctico de geometría aproximada, no un CAD oficial de Quanser ni un plano de montaje. Las piezas, ópticas, soportes y tarjetas están simplificados. El visor no necesita bibliotecas externas.

Referencias: [Quanser QCar](https://www.quanser.com/products/qcar/) · [Interfaces del QCar en QUARC](https://docs.quanser.com/quarc/documentation/qcar.html).
