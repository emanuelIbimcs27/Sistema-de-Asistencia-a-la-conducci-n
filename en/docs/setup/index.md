---
layout: default
title: Setup and troubleshooting
lang: en
nav_exclude: true
search_exclude: true
has_toc: false
permalink: /en/docs/setup/
---

# Setup and troubleshooting

<div class="adas-translation-note"><strong>English edition — initial release.</strong> This page is an English technical overview. The complete chapter, detailed equations, tables and source commentary remain available in Spanish. Shared figures, videos, code and embedded tools retain their original language. <a href="{{ '/docs/montaje.html' | relative_url }}">Read the original Spanish page.</a></div>



Reproduction requires the laboratory hardware, compatible software, model files and network services; GitHub Pages is documentation, not a vehicle runtime.

## Requirements

MATLAB, Simulink and QUARC; a compatible QCar and sensors; a configured VICON system; Python dependencies and trained model files; the map; and the physical steering-wheel interface.

## Startup

Verify calibration and network configuration, initialize hardware, load the map and trained models, start the required Python services, then compile and run the Simulink model in a controlled testbed.

## Troubleshooting

Check connection state, packet format, signal dimensions, frame rate, valid pose updates and logging settings. Test each subsystem before enabling shared control. Keep the driver and an immediate stop mechanism available.


## Related resources

- [Simulink model]({{ '/assets/arquitectura/descargas/QCar1_hardware_deteciones4_v6.slx' | relative_url }})
