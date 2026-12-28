"""Worker process for the CNW-Grass upstream model; stdout is not a JSON protocol."""
from __future__ import annotations
import json,sys
from pathlib import Path
def main()->int:
    payload=json.load(sys.stdin); c=payload["config"]
    root=Path(__file__).resolve().parents[2]
    sys.path.insert(0,str(root/"tools"/"cnwgrass"/"src"))
    from openalea.cnwgrass.integration import runner
    runner.run(simulation_length=c["simulation_stop_hour_exclusive"],forced_start_time=0,run_simu=True,
      run_postprocessing=False,generate_graphs=False,run_from_outputs=False,stored_times=c["stored_times"],
      show_3Dplant=False,hydraulics=True,stomatal_model_name="hydraulics",drought_trigger=None,
      rehydration_scenario=None,optimal_growth_option=False,option_static=False,external_soil_model=False,
      tillers_replications=c["tillers_replications"],heterogeneous_canopy=True,
      INPUTS_DIRPATH=payload["inputs_dir"],METEO_FILENAME="meteo_Ljutovac2002.csv",MANAGEMENT_FILENAME="management.csv",
      OUTPUTS_DIRPATH=payload["outputs_dir"],POSTPROCESSING_DIRPATH=payload["post_dir"],GRAPHS_DIRPATH=payload["graphs_dir"])
    return 0
if __name__=="__main__": raise SystemExit(main())
