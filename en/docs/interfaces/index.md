---
layout: default
title: TCP/IP interfaces and scripts
lang: en
nav_exclude: true
search_exclude: true
has_toc: false
permalink: /en/docs/interfaces/
---

# TCP/IP interfaces and scripts

<div class="adas-translation-note"><strong>English edition — initial release.</strong> This page is an English technical overview. The complete chapter, detailed equations, tables and source commentary remain available in Spanish. Shared figures, videos, code and embedded tools retain their original language. <a href="{{ '/docs/interfaces.html' | relative_url }}">Read the original Spanish page.</a></div>



The prototype distributes processing between Simulink/QUARC and Python services through network interfaces.

## Transport

TCP delivers an ordered byte stream. The receiver must handle packet framing and partial reads. Service-specific ports, binary formats and data types must be aligned across sender and receiver.

## Services

The code includes RGB inference, LiDAR scan matching, optical tracking, trajectory visualization, voice recognition and alert playback. Flask and ESP32 use HTTP/JSON in the separate traffic-light infrastructure.

## Configuration

Review the actual IP addresses, ports and service availability before starting the model. Private network credentials and API keys should not be committed.


## Related resources

- [Source archive]({{ '/assets/arquitectura/descargas/codigo-arquitectura.zip' | relative_url }})
