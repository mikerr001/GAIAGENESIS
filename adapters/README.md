# Adapter layer

Each executable upstream project gets its own adapter directory. Adapters implement the versioned request/result contracts in `schemas/`. They are not yet assumed to be runnable.

Adapter responsibilities:
- validate request envelope and required tool parameters;
- translate canonical units to documented native units;
- invoke the upstream tool through its documented interface;
- translate results back with explicit unit and mapping metadata;
- preserve warnings, failures and provenance;
- never own canonical state, simulation time or flux sign conventions.

A tool is not integrated until it has an admitted upstream source, reproducible runtime, executable adapter, contract tests and task receipt.
