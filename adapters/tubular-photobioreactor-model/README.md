# Tubular photobioreactor model adapter

**Status:** LINKED; adapter pending.

The pinned Julia project models a specific *Dunaliella salina* tubular CSTR-PFR loop using a 606-state method-of-lines system. Its current `PBR.jl` is a top-level script that immediately solves the model, runs sensitivity sweeps and generates plots. It does not expose a clean parameterized function or JSON runner contract.

Do not include it from the GAIAGENESIS process or claim it is integrated. A safe adapter requires a headless callable interface, explicit parameter mapping, unit conversion, output schema and a test that can run from the pinned submodule without altering upstream source. Applicability to other species/geometries remains unproven.
