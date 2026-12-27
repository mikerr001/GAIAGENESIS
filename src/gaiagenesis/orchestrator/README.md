# Orchestrator

The orchestrator owns run planning, dependency ordering, adapter invocation, retries/failure policy, time coordination and run receipts. It does not implement tool-specific physics. It must record tool and adapter revisions, scenario/config hashes, execution profile, simulation clock, statuses and diagnostics.
