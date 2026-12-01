---
layout: default
title: Technical consistency and scope
lang: en
nav_exclude: true
search_exclude: true
has_toc: false
permalink: /en/docs/technical-scope/
---

# Technical consistency and scope

<div class="adas-translation-note"><strong>English edition — initial release.</strong> This page is an English technical overview. The complete chapter, detailed equations, tables and source commentary remain available in Spanish. Shared figures, videos, code and embedded tools retain their original language. <a href="{{ '/docs/auditoria.html' | relative_url }}">Read the original Spanish page.</a></div>



The audit distinguishes the implemented architecture from conceptual diagrams and development branches.

## Final model

The inspected SLX revision (6) uses VICON for lane assistance and a separate EKF for state estimation. Visual odometry and the cone-assistance branch are disabled; lateral audible alerts are disconnected in the inspected configuration.

## Verification priorities

Confirm ONNX class mapping, timing, the physical behavior of software modes, logging configuration and the performance of the speech interface.

## Scope

The repository describes research software and a laboratory prototype. No real-traffic deployment, certification or broad population-level effectiveness is established.

