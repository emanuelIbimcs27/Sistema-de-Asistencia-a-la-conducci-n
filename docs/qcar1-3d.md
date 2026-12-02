---
layout: default
title: "QCar 1 en 3D"
parent: "Documentación"
nav_exclude: true
permalink: /qcar1-3d/
---

# Explorador interactivo del Quanser QCar 1

[Volver a Plataforma y pista]({{ '/docs/pista.html' | relative_url }})

El explorador utiliza la geometría del paquete URDF de Quanser para el QCar de primera generación, convertida de las mallas STL a GLB. El conjunto se muestra en posición neutra con colores de visualización. Una fotografía del vehículo complementa las mallas para reconocer los detalles físicos que no están representados como piezas independientes.

<style>
.qcar-explorer-wrap{container-type:inline-size;border:1px solid #cedcde;border-radius:12px;overflow:hidden;background:#eef2ef;margin:1rem 0}
.qcar-explorer-frame{display:block;width:100%;height:720px;border:0}
@container (max-width: 690px){.qcar-explorer-frame{height:920px}}
.qcar-explorer-actions{display:flex;flex-wrap:wrap;gap:.6rem;margin:.7rem 0 1.1rem}
</style>

<div class="qcar-explorer-wrap"><iframe class="qcar-explorer-frame" title="Explorador del Quanser QCar 1 basado en las mallas del fabricante" src="{{ '/assets/qcar1-real/index.html' | relative_url }}" loading="lazy" allowfullscreen></iframe></div>

[**Abrir visor sin menú lateral**]({{ '/assets/qcar1-real/index.html' | relative_url }}){: .btn .btn-primary }
[Descargar conjunto GLB]({{ '/assets/qcar1-real/QCar1.glb' | relative_url }}){: .btn }
[Descargar URDF]({{ '/assets/qcar1-real/QCar.urdf' | relative_url }}){: .btn }

## Cómo utilizar el explorador

**Cómo utilizar el explorador:** selecciona **Modelo 3D** para girar el vehículo y acercarte, o **Fotografía del vehículo** para consultar los marcadores sobre la imagen. El selector permite localizar componentes; el botón **Aislar pieza** está disponible únicamente para las ocho mallas separadas (cuerpo, LiDAR, cuatro ruedas y dos soportes de dirección). Los sensores sin malla independiente se localizan mediante marcadores basados en el URDF. No se incluye una vista explosionada.

## Componentes y relación con el proyecto ADAS

| Conjunto | Representación en el visor | Relación con el ADAS |
|:--|:--|:--|
| Estructura | Cuerpo del vehículo (malla agrupada) | Soporte mecánico y montaje de sensores |
| Rodadura y dirección | Cuatro ruedas y dos soportes de dirección (mallas aislables) | Geometría de movimiento y actuación lateral |
| LiDAR 2D | Malla independiente y marcador | Nubes de puntos para odometría ICP |
| RealSense D435 | Marcador 3D y fotografía | Detección y estimación de distancia RGB-D |
| IMU | Marcador 3D | Medición inercial y localización |
| Cámaras CSI | Cuatro marcadores 3D | Equipamiento disponible; no implica su uso en la cadena final |
| Suspensión, defensa y altavoz | Marcadores en fotografía | Identificación de detalles físicos |

## Fuente, licencias y alcance

El visor utiliza `model-viewer` 4.1.0 incluido localmente y necesita un navegador compatible con WebGL. La fuente de la geometría es el [paquete qcar de Quanser](https://github.com/quanser/urdf_representations/tree/071f9a66eada8318adff5815bb0302f38ac8b1a0/qcar). Se conservan los STL, el URDF, los GLB y las licencias: [licencia Quanser BSD-3-Clause]({{ '/assets/qcar1-real/LICENCIA-Quanser.txt' | relative_url }}) y [licencia del visor]({{ '/assets/qcar1-real/LICENCIA-visor.txt' | relative_url }}). Las mallas corresponden a una representación de simulación; no constituyen un despiece de fabricación ni garantizan que todos los componentes internos estén modelados individualmente.
