# GAIAGENESIS

**Evidence-led digital-twin framework for enclosed agriculture in harsh environments.**

This repository is the dedicated GAIAGENESIS monorepo. It follows Chapter 15 of the Master Specification: **monorepo as container, not code-level fusion**.

The system is intended to support two co-primary scenario families:
- **UNDERWATER** enclosed agriculture systems.
- **KENYAN_ASAL** arid and semi-arid land enclosures.

Mars is a secondary closure-rigor scenario, not the primary application.

## Architecture

GAIAGENESIS owns the canonical shared state, simulation clock, flux sign conventions, coupling layer, run orchestration, evidence governance and reporting. External models remain isolated upstream projects under `tools/`, each with a separate adapter under `adapters/`. Adapters translate native inputs/outputs into versioned GAIAGENESIS contracts; they do not redefine shared state or physical accounting.

No upstream source is copied into this repository until its canonical URL, revision, licence text, runtime and redistribution conditions have been checked and recorded. The upstream directories currently contain admission records and integration boundaries, not falsely represented runnable integrations.

## Current implementation status

- **IMPLEMENTED** — repository governance and isolation layout.
- **IMPLEMENTED** — versioned JSON runner contract and source-admission schema.
- **IMPLEMENTED** — project boundary and integration policy.
- **NOT YET INTEGRATED** — upstream tools pending source and licence admission.
- **NOT VALIDATED** — no coupled biological, engineering, structural, pressure-boundary or field performance claim is made by this repository scaffold.

The previous GAIAGENESIS 0.4.0.dev0 software snapshot is the starting point for the core package migration. It is a software-development baseline, not a validated digital twin. Its source will be brought into this dedicated repository as a separately reviewed import.

## Repository map

- `spec/` — governing contracts and canonical system definitions.
- `src/gaiagenesis/` — GAIAGENESIS-owned state, timing, coupling, orchestration and verification.
- `adapters/<tool>/` — isolated JSON-in/JSON-out integration boundary for each upstream project.
- `tools/<tool>/` — separately maintained upstream source checkout/submodule/container context, admitted only after due diligence.
- `schemas/` — versioned machine-readable contracts.
- `configs/` — scenario and execution configuration.
- `evidence/` — evidence records, provenance and validation receipts.
- `tests/` — unit, contract, integration and regression tests.
- `task-receipts/` — auditable implementation receipts.

See [Chapter 15 implementation policy](docs/MONOREPO_POLICY.md), [upstream register](spec/upstream-register.yaml), and [contributing rules](CONTRIBUTING.md).

## Safety and scientific boundaries

Software tests verify software behaviour only. They do not establish organism performance, crop yield, nutrient uptake, gas exchange, pressure-vessel safety, underwater suitability, human life-support suitability or field validation. Outputs must carry their execution profile and evidence status. Synthetic examples must remain labelled synthetic.

## Development

Python package support and commands are documented in `pyproject.toml` and the core package documentation. Upstream tools are not assumed to be installed or executable by the core test suite.
