# CNW-Grass crop-model integration

## Admission record
- Repository: https://github.com/openalea/cnwgrass
- Pinned revision: b1967a170582bacf99c84646b9c7177ba732ef07
- Licence: CeCILL-C (separate admission review required)
- Runtime: Python >=3.10 with OpenAlea MTG, PlantGL, L-Py, Caribu, ADEL, ASTK and widgets; NumPy, pandas and SciPy.
- Source maturity: package metadata currently labels development status Planning.

## Model scope
The linked package exposes an ADEL-Wheat/Soissons functional-structural field-crop reference. The selected example uses soil/root hydraulics and Ljutovac2002 meteorological inputs. It is a candidate for a field-grown wheat reference profile only; it is not a generic crop model, not a hydroponic model, not an underwater greenhouse model and not a Kenyan ASAL scenario.

The source describes carbon/nitrogen metabolism and water processes, including root/shoot development, photosynthetic gas exchange, respiration and transpiration. It does not provide a phosphorus inventory/uptake state. The adapter preserves native axes, elements, hidden-zone, organ and soil output tables; it does not infer LAI, elemental mass or crop-to-algae fluxes until native output units and aggregation semantics have been independently verified.

## Adapter
The CNW-Grass runner currently exposes only the wheat_vegetative_hydraulics_reference profile. It copies the pinned example input profile to a temporary working directory, runs the upstream model, and returns the final stored native output tables with source revision and explicit scope diagnostics. No user path or arbitrary source input is accepted.

Contract tests are part of the main GAIAGENESIS suite. The separate optional micromamba environment and 24-hour runtime smoke are pending. Do not treat the adapter as runtime-integrated until that workflow passes.

## Coupling boundary
CNW-Grass remains a separate process. Its native C/N/water outputs must be mapped to the canonical C/N/O/H2O resource vector only after field-level units and biomass aggregation are checked. P remains external/unsupported. The reference profile cannot be used for underwater hydroponics. Kenya-specific meteorology, soil hydraulic properties, cultivar choice, heat/dust stress and management data require provenance and calibration.

## Next gates
1. Complete the optional conda runtime smoke.
2. Verify native output field units and aggregation for root/shoot biomass, leaf area, phenology, photosynthesis, respiration, transpiration and N uptake.
3. Select a distinct hydroponic crop model for the underwater scenario.
4. Obtain Kenya ASAL weather/soil/management data and calibrate only after the selected crop profile is agreed.
5. Add a phosphorus process model or keep P as an externally specified inventory/flux; do not invent a P uptake state.
