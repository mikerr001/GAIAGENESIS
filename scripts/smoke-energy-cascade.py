from __future__ import annotations

import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
UPSTREAM = ROOT / "tools" / "energy-cascade-models"
sys.path.insert(0, str(UPSTREAM))

from Dynamic_ECs import AMI  # noqa: E402


def main() -> None:
    # Synthetic climate forcing is a runtime fixture, not calibration data.
    forcing = pd.DataFrame(
        [
            {
                "t": day,
                "TEMP": 21.0 + 0.2 * (day - 14),
                "RH": 65.0,
                "PPFD": 350.0,
                "CO2": 420.0,
                "H": 12.0,
                "P_ATM": 101.3,
            }
            for day in range(14, 21)
        ]
    )
    with tempfile.TemporaryDirectory(prefix="gaiagenesis-energy-cascade-") as temp:
        input_path = Path(temp) / "forcing.csv"
        forcing.to_csv(input_path, index=False)
        result = AMI(
            input_file=str(input_path),
            TCB=0.0,
            t_A=22.0,
            output=temp,
            save_output=False,
        )

    required = {"DAS", "DCG", "DOP", "CGR", "TEB", "TCB", "DTR"}
    missing = required - set(result.columns)
    if missing:
        raise SystemExit(f"Energy Cascade AMI omitted required outputs: {sorted(missing)}")
    values = result[list(required)].to_numpy(dtype=float)
    if not np.isfinite(values).all():
        raise SystemExit("Energy Cascade AMI returned non-finite values")
    if len(result) != len(forcing):
        raise SystemExit(f"Expected {len(forcing)} daily records, received {len(result)}")
    if not (result["CGR"] > 0).all() or not (result["DOP"] > 0).all():
        raise SystemExit("Energy Cascade AMI produced non-positive crop growth or O2 proxy")
    if not result["TEB"].is_monotonic_increasing:
        raise SystemExit("Energy Cascade AMI edible biomass state did not increase in smoke fixture")

    print(
        "Energy Cascade AMI runtime smoke passed:",
        f"{len(result)} daily rows;",
        "native output columns:",
        ", ".join(sorted(required)),
    )
    print(
        "Evidence boundary: execution only; no unit mapping, calibration,",
        "hydroponic nutrient uptake, or scenario validation is implied.",
    )


if __name__ == "__main__":
    main()
