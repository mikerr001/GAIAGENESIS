# SIMOC-ABM adapter

**Status:** IMPLEMENTED (wrapper); TESTED (fake-model contract tests); upstream execution pending dependency/runtime admission.

The runner accepts the GAIAGENESIS JSON request envelope and calls the pinned SIMOC `AgentModel.from_config(**config)`, `run(dT, max_steps)`, and `get_records(static=True)` API. It must be launched as a subprocess from the repository root, for example:

```bash
python adapters/simoc-abm/runner.py < request.json > result.json
```

Initialize the pinned upstream checkout first:

```bash
git submodule update --init tools/simoc-abm
python -m pip install -e ".[simoc]"
```

The request `params` must contain a complete SIMOC configuration object as `config`; optional `dT` and `max_steps` are positive integers. `dT` uses SIMOC's hour time base. The adapter does not silently select SIMOC's Mars preset or invent a GAIAGENESIS biological configuration.

SIMOC-ABM is an agent-based ecosystem model, not a validated algae–crop reactor model. It is returned as an external model result and is not allowed to mutate the canonical GAIAGENESIS shared state. Its GPL-3.0 licence and dependency/runtime admission remain pending, so provenance reports `pending_admission` rather than `admitted`.
