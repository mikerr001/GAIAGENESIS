# GG-0032 — Upstream adapter triage

**Status:** IMPLEMENTED (triage and documentation).

Reviewed the actual pinned SIMOC-ABM API and identified its `AgentModel.from_config`, `run` and `get_records` boundary for a subprocess wrapper. Reviewed the tubular PBR project structure and found its Julia script executes a full solve and sensitivity sweeps at top level, without a clean callable parameterized API; it remains linked but unintegrated. Other linked projects have distinct roles (APSIM/data integration, plant architecture framework, sensor ingest and aquaponics calculators) and must not be misrepresented as crop kinetics models.

This triage narrows the implementation order and prevents superficial integrations that would be scientifically or architecturally misleading.
