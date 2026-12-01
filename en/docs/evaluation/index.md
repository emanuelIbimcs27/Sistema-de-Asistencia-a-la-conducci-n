---
layout: default
title: Experimental evaluation and results
lang: en
nav_exclude: true
search_exclude: true
has_toc: false
permalink: /en/docs/evaluation/
---

# Experimental evaluation and results

<div class="adas-translation-note"><strong>English edition — initial release.</strong> This page is an English technical overview. The complete chapter, detailed equations, tables and source commentary remain available in Spanish. Shared figures, videos, code and embedded tools retain their original language. <a href="{{ '/docs/evaluacion.html' | relative_url }}">Read the original Spanish page.</a></div>



Evaluation distinguishes offline learning metrics, physical intervention outcomes and qualitative demonstrations.

## Physical trials

The reported STOP-sign violation rates are 20/20 in A and 0/16 in B (different valid denominators). Red-light violations are 20/20 in A and 3/20 in B. The latter is an 85% relative reduction in the reported trials. One unnecessary intervention was reported in 50 opportunities for compliant driving.

## Offline learning

The detector notebook reports test mAP50 of 0.985. The sign model reports pass-level test F1 of 0.913 and cross-validation F1 of 0.865; the relative traffic-light model reports macro F1 of 0.789.

## Limitations

The experiment uses a controlled scale track and a single driver. Missing raw logs prevent independent recomputation of some metrics. These observations do not establish effectiveness in public traffic.

