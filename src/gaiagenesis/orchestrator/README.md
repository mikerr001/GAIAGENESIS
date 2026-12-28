# Orchestrator

The orchestrator owns run planning, dependency ordering, adapter invocation, retries/failure policy, time coordination and run receipts. It does not implement tool-specific physics. It must record tool and adapter revisions, scenario/config hashes, execution profile, simulation clock, statuses and diagnostics.


## Registry-driven model execution

`model_runner.py` resolves a model ID through the evidence-aware model registry and executes only the registered adapter script using the active Python interpreter. It rejects missing or out-of-repository adapter paths, uses the generic JSON subprocess contract, applies the smaller of the global timeout and any request-level `config.timeout_seconds`, and validates the returned envelope. It does not install dependencies, download source, change model parameters, or infer canonical fluxes. Optional model environments must be activated explicitly by the operator. The CLI entry point is `gaiagenesis run-model MODEL_ID REQUEST.json --timeout 300 --output results/run.json`.
