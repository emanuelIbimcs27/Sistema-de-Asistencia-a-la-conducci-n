---
layout: default
title: Inicio
nav_order: 1
---
<div class="q-hero">
<p class="q-kicker">Proyecto terminal / IBERO Ciudad de México / 2026</p>
<h1>Asistencia inteligente a la conducción</h1>
<p>Desarrollo de un prototipo ADAS orientado al nivel 2 para prevenir infracciones de conductores principiantes en CDMX, mediante percepción, predicción y control compartido en Quanser QCar 1.</p>
<div class="q-actions"><a class="q-button q-primary" href="{{ '/reporte/' | relative_url }}">Leer reporte</a><a class="q-button" href="{{ '/documentacion/' | relative_url }}">Explorar arquitectura</a></div>
</div>
<div class="q-grid">
<div class="q-tile"><span class="q-stat">1:10</span><span class="q-label">Testbed urbano a escala</span></div>
<div class="q-tile"><span class="q-stat">30 Hz</span><span class="q-label">Frecuencia nominal del modelo Simulink</span></div>
<div class="q-tile"><span class="q-stat">0.991</span><span class="q-label">mAP50 reportado · detector, lámina 28</span></div>
<div class="q-tile"><span class="q-stat">50</span><span class="q-label">Vueltas del protocolo A/B/C</span></div>
</div>
## El proyecto
El conductor maneja con volante y pedales. La cámara RGB-D identifica las señales y estima distancia; dos redes neuronales anticipan posibles infracciones; el sistema limita la tracción y corrige la dirección. La voz y las luces informan al conductor. El QCar permite contrastar estas funciones bajo condiciones controladas.

<figure><a href="{{ '/assets/adas-v2/pista-anotada.png' | relative_url }}"><img loading="lazy" src="{{ '/assets/adas-v2/pista-anotada.png' | relative_url }}" alt="Circuito urbano a escala con señalización anotada"></a><figcaption>Circuito urbano a escala con señalización anotada · Fotografía aportada por el equipo. Seleccionar para ampliar.</figcaption></figure>

## Demostración del sistema
<div class="q-video"><iframe src="https://www.youtube-nocookie.com/embed/4b0sfSXmBo4" title="Demostración completa del sistema ADAS QCar 1" loading="lazy" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe></div>
<p class="q-media-caption">Demostración completa del sistema. <a href="https://youtu.be/4b0sfSXmBo4" target="_blank" rel="noopener">Ver en YouTube</a>.</p>

<div class="q-actions"><a class="q-button q-primary" href="{{ '/docs/evidencias.html' | relative_url }}">Ver todas las evidencias</a><a class="q-button" href="{{ '/docs/capturas-simulink.html' | relative_url }}">Ver capturas reales de Simulink</a></div>

## Explorar la documentación
<div class="q-grid">
<div class="q-tile"><strong>01 / Reporte académico</strong><p>Contexto, problemática, objetivos, marco teórico, metodología y evaluación.</p><a href="{{ '/reporte/' | relative_url }}">Abrir reporte</a></div>
<div class="q-tile"><strong>02 / Ingeniería del sistema</strong><p>Hardware, Simulink, percepción, localización, predicción y control.</p><a href="{{ '/documentacion/' | relative_url }}">Abrir documentación</a></div>
<div class="q-tile"><strong>03 / Reproducibilidad</strong><p>Puertos, datos, dependencias y procedimiento de puesta en marcha.</p><a href="{{ '/docs/montaje.html' | relative_url }}">Ver instalación</a></div>
<div class="q-tile"><strong>04 / Resultados</strong><p>Evaluación de redes, asistencias y limitaciones observadas.</p><a href="{{ '/docs/evaluacion.html' | relative_url }}">Consultar resultados</a></div>
</div>
**Emanuel Iturbe Rebolledo · Diego Márquez Esqueda**  
Ingeniería Mecatrónica y Sistemas Ciberfísicos · Universidad Iberoamericana  
Asesores: Huber Girón Nieto y Julio Antonio Caballero Mora · 30 de noviembre de 2026.

<div class="q-note"><strong>Alcance experimental.</strong> No es un sistema certificado ni se ha validado en tráfico real. El conductor supervisa en todo momento.</div>
