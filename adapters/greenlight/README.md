# GreenLight adapter

This adapter exposes the pinned GreenLight tomato/greenhouse model through the GAIAGENESIS JSON subprocess contract.

## Optional environment

From the repository root, create a dedicated Python 3.12 environment and install the upstream package:

\`\`\`bash
python -m pip install -e tools/greenlight
\`\`\`

The upstream package declares NumPy, numexpr, SciPy, pandas, Matplotlib and tkcalendar. These dependencies are deliberately excluded from the GAIAGENESIS core installation.

## Request

The request envelope contains \`params.config\` with exactly:

- \`scenario_id\`: \`greenlight_tomato_exploratory\`
- \`model_profile\`: \`katzin_2021_greenhouse_tomato\` or \`vanthoor_2011_standalone_tomato\`
- \`weather_file\`: null for the upstream model's constant-weather defaults, or a workspace-relative CSV
- \`simulation_days\`: integer from 1 to 365
- \`timeout_seconds\`: integer from 1 to 3600

External weather files must be placed under \`GAIAGENESIS_WORKSPACE\` (default \`data/workspace\`). Symlinks and path traversal are rejected. The upstream GreenLight API reads weather files in its own documented format; this adapter does not convert arbitrary weather data.

Example:

\`\`\`json
{
  "contract_version": "1.0.0",
  "run_id": "greenlight-smoke-001",
  "params": {
    "config": {
      "scenario_id": "greenlight_tomato_exploratory",
      "model_profile": "katzin_2021_greenhouse_tomato",
      "weather_file": null,
      "simulation_days": 1,
      "timeout_seconds": 300
    }
  }
}
\`\`\`

Run through the bounded generic subprocess boundary. `ProcessAdapter` applies the smaller of its global timeout and the request's `timeout_seconds`; use `gaiagenesis run-model KATZIN_2021_GREENHOUSE_TOMATO REQUEST.json --timeout 300` for a registry-controlled invocation. The lower-level runner script is available for adapter development but does not impose an independent process timeout.

Example request:

\`\`\`bash
python -m pip install -e ".[dev]"
python -m pip install -e tools/greenlight
python scripts/smoke-greenlight.py
\`\`\`

## Evidence boundary

- The model profile is tomato-specific; do not relabel it as lettuce, algae or a generic crop.
- Null weather uses upstream constant defaults and is suitable only for an execution smoke, not environmental scenario analysis.
- External weather provenance, units, coverage and representativeness must be assessed independently.
- The model does not provide an explicit hydroponic nutrient-solution N/P uptake/depletion subsystem.
- Native outputs and units are preserved. Canonical C/N/P/O/H2O mapping is disabled pending equation, unit, area-basis and time-basis audit.
- Execution is \`IMPLEMENTED\`; calibration and validation remain \`NOT_ASSESSED\`.
