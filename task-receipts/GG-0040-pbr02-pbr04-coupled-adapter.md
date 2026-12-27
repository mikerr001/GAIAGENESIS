# GG-0040 — PBR-02/PBR-04 coupled reactor adapter

**Status:** IMPLEMENTED / TESTED against the pinned PBR Digital Biosphere runtime.

Added a separate process adapter for the existing coupled PBR-02/PBR-04 solver. The adapter exposes geometry closure, Beer-Lambert optics, O2 liquid/headspace transfer and lumped thermal behaviour. It deliberately marks CO2 gas transfer disabled pending carbonate speciation and alkalinity; it does not include crop growth or pressure-boundary structural modelling.

GitHub Actions ran the adapter against the pinned source submodule and returned 11 time-series rows. The synthetic configuration is a software smoke fixture only. All parameters remain NOT_ASSESSED and no biological or engineering validation is claimed.
