# PBR-05 supervisory recommendation adapter

**Status:** IMPLEMENTED; runtime smoke pending.

Consumes a synchronized sensor snapshot and explicit user-supplied operating bands. It returns bounded, dimensionless recommendations only. It is not a certified safety interlock, does not issue device commands and always requires operator confirmation. Automatic actuation is rejected by the adapter.
