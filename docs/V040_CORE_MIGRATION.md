# v0.4.0 core migration receipt

**Status:** IMPLEMENTED for the first core slice; TESTED by focused regression tests in this repository. The recovered v0.4.0 source archive separately passed 119 tests locally on Python 3.13.5. The remote branch must run its own CI before that result is attributed to this checkout.

Migrated in this slice:
- package identity/version and runtime/dependency metadata;
- strict domain errors and explicit dimensional unit registry;
- analytical inventory balance and conservative multi-inventory flow accounting;
- fixed-step integer simulation clock and deterministic LCM multi-rate event planner;
- worst-case interval propagation;
- focused regression tests for inventory, conservation, clock and scheduling.

Scientific boundary: these are accounting/timekeeping primitives. They are not algal or crop kinetics, reactor physics, a coupled biological simulation, or validated performance predictions. No parameter calibration or biological validation is claimed.

Remaining v0.4.0 migration work includes the complete CLI/scenario validation/reporting/evidence registry, stoichiometric reaction extent module, full original tests and examples, then cross-checking the migrated package against the recovered distribution.
