---
layout: default
title: "Presentación final del proyecto"
nav_order: 88
parent: "Reporte"
permalink: /docs/presentacion.html
---

<style>
.pt-hero {background:#193b49;color:#fff;padding:1.5rem 1.7rem;border-radius:12px;margin:1rem 0 1.5rem}
.pt-hero h1 {color:#fff!important;margin:.3rem 0 .6rem;line-height:1.15}
.pt-hero p {color:#e4edf0;margin:.4rem 0}
.pt-kicker {font-size:.75rem;font-weight:700;letter-spacing:.1em;text-transform:uppercase}
.pt-viewer {position:relative;width:100%;aspect-ratio:16/9;overflow:hidden;border-radius:10px;background:#edf2f4;border:1px solid #d2dfe3;margin:1rem 0}
.pt-viewer iframe {position:absolute;inset:0;width:100%;height:100%;border:0}
.pt-actions {display:flex;flex-wrap:wrap;gap:.6rem;margin:1rem 0 1.5rem}
.pt-caption {font-size:.85rem;color:inherit;opacity:.8}
.pt-note {border-left:4px solid #28616b;padding:.65rem 1rem;margin:1rem 0}
</style>

<div class="pt-hero">
  <p class="pt-kicker">Proyecto terminal · Universidad Iberoamericana CDMX · 2026</p>
  <h1>Presentación final del proyecto</h1>
  <p>Desarrollo de un sistema de asistencia a la conducción nivel 2 para la prevención de infracciones viales en conductores principiantes en CDMX.</p>
</div>

**Autores:** Emanuel Iturbe Rebolledo y Diego Márquez Esqueda.  
**Programa:** Ingeniería Mecatrónica y Sistemas Ciberfísicos.  
**Asesores:** Huber Girón Nieto y Julio Antonio Caballero Mora.  
**Fecha de presentación final:** 30 de noviembre de 2026.

## Presentación interactiva

La presentación *Proyecto Terminal V4* reúne la investigación, el diseño de la plataforma experimental, el desarrollo de los subsistemas de percepción, localización, predicción y control, y los resultados de la validación sobre el Quanser QCar 1.

El visor permite recorrer las diapositivas directamente desde esta página mediante los controles de Canva. La versión consultada el 1 de diciembre de 2026 contiene 45 páginas.

<div class="pt-viewer">
  <iframe src="https://www.canva.com/design/DAHbJGKgWIc/view?embed" title="Proyecto Terminal V4 — presentación interactiva del sistema ADAS QCar 1" loading="lazy" allow="fullscreen" allowfullscreen></iframe>
</div>
<p class="pt-caption">Presentación original del equipo · Formato panorámico 16:9 · Visor alojado por Canva.</p>

<div class="pt-actions">
  <a class="btn btn-primary" href="https://www.canva.com/d/MsNm0kcn6LY6INo" target="_blank" rel="noopener noreferrer">Abrir presentación en Canva</a>
  <a class="btn" href="https://youtu.be/4b0sfSXmBo4" target="_blank" rel="noopener noreferrer">Ver demostración del sistema</a>
</div>

<div class="pt-note">Si el visor solicita acceso o no carga, utiliza el enlace de visualización en Canva. La disponibilidad del contenido y de sus elementos multimedia depende de los permisos y del servicio de Canva.</div>

## Material complementario

| Sección | Contenido |
|---|---|
| [Contexto y problemática]({{ '/docs/contexto.html' | relative_url }}) | Seguridad vial, infracciones y motivación del proyecto. |
| [Objetivos y metodología]({{ '/docs/metodologia.html' | relative_url }}) | Fases de desarrollo, cronograma y protocolo experimental. |
| [Marco teórico]({{ '/docs/fundamentos.html' | relative_url }}) | Fundamentos científicos y tecnológicos. |
| [Plataforma y pista]({{ '/docs/pista.html' | relative_url }}) | Hardware, modelos CAD y señalización experimental. |
| [Arquitectura en Simulink]({{ '/docs/arquitectura.html' | relative_url }}) | Integración de algoritmos, sensores y actuadores. |
| [Pruebas, resultados y límites]({{ '/docs/evaluacion.html' | relative_url }}) | Métricas, comparación experimental y alcance. |
| [Demostración y evidencias]({{ '/docs/evidencias.html' | relative_url }}) | Videos de las pruebas físicas y de los subsistemas. |
| [Anexos y referencias]({{ '/docs/fuentes.html' | relative_url }}) | Código, archivos descargables y bibliografía. |

La presentación es una síntesis del proyecto; los capítulos técnicos contienen las explicaciones ampliadas, las ecuaciones y los archivos fuente. El sistema es un prototipo experimental orientado al nivel 2, no una certificación de conducción automatizada en vías públicas.
