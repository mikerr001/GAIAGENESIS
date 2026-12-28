# SIMOC-ABM adapter

**Status:** IMPLEMENTED; TESTED with fake-model contract tests and a real two-step runtime smoke against the pinned upstream commit. Formal upstream admission remains pending.

The runner accepts the GAIAGENESIS JSON request envelope and calls the pinned SIMOC `AgentModel.from_config(**config)`, `run(dT, max_steps)`, and `get_records(static=True)` API. It is launched as an isolated subprocess from the repository root:

```bash
python adapters/simoc-abm/runner.py < request.json > result.json
```

Initialize and install the pinned runtime:

```bash
git submodule update --init tools/simoc-abm
python -m pip install -e ".[simoc]"
python -m pip install -e tools/simoc-abm
```

The request `params` must contain a complete SIMOC configuration object as `config`; optional `dT` and `max_steps` are positive integers. `dT` uses SIMOC's hour time base. The adapter does not silently select a GAIAGENESIS biological configuration.

GitHub Actions has cloned all six upstream submodules at their pinned revisions and executed this adapter against the actual SIMOC runtime. The two-step `1h` preset is used only as an upstream package/API smoke fixture; it is not an underwater or Kenyan ASAL scenario and does not establish biological performance.

SIMOC-ABM is an agent-based ecosystem model, not a validated algae–crop reactor model. It is returned as an external model result and is not allowed to mutate canonical GAIAGENESIS shared state. Its GPL-3.0 licence and redistribution obligations remain under review, so provenance continues to report `pending_admission`.
