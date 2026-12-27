# GG-0030 — SIMOC-ABM process adapter

**Status:** IMPLEMENTED / TESTED (wrapper boundary); upstream runtime integration pending.

Implemented a JSON stdin/stdout runner that uses the pinned SIMOC AgentModel API without modifying upstream source. It validates the GAIAGENESIS request envelope, requires an explicit complete SIMOC configuration, runs the requested step count, serializes records with non-finite JSON values rejected, and returns run identity, diagnostics and immutable upstream provenance. Fake-model tests exercise success, partial termination and invalid-input behavior.

The adapter intentionally reports upstream_status=pending_admission. SIMOC-ABM is GPL-3.0 and its complete runtime dependency/redistribution review remains outstanding. No default Mars preset is silently selected. No SIMOC state is written into GAIAGENESIS canonical shared inventories, and no biological validation is claimed.
