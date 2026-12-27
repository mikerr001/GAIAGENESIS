# GG-0040 — PBR-02/PBR-04 coupled reactor adapter

**Status:** IMPLEMENTED; fake-runner contract tests added; pinned-runtime smoke pending.

Added a separate process adapter for the existing coupled PBR-02/PBR-04 solver. The adapter makes geometry closure, optical attenuation, O2 liquid/headspace transfer and lumped thermal behaviour explicit. It deliberately marks CO2 gas transfer disabled pending carbonate speciation and alkalinity; it does not include crop growth or pressure-boundary structural modelling.

The synthetic config is a software test fixture only. All parameters remain NOT_ASSESSED and no biological or engineering validation is claimed.
