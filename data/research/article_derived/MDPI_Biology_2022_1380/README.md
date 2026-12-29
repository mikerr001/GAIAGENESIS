# Article-derived transcription — Masojídek et al. (2022)

**Source:** Masojídek et al., *Biology* 11(10), 1380 (2022), DOI 10.3390/biology11101380.  
**License:** CC BY 4.0, as stated by the publisher.  
**Evidence class:** ARTICLE_TABLE_TRANSCRIPTION.  
**Status:** TRANSCRIBED_FROM_PUBLISHED_TABLES__NOT_RAW_DATA.

These CSVs transcribe the values printed in Table 1 and Table 2 of the source article. They are not original sensor exports, laboratory notebooks, or raw time series. Values are retained as printed; no additional significant digits, standard deviations or replicate counts have been invented.

## Files

- `pond_inlet_outlet_nutrients.csv`: Table 1, average wastewater inlet/outlet concentrations and reported removal percentages for RWP1 and RWP2.
- `pond_diurnal_DO_temperature_pH.csv`: Table 2, discrete DO saturation, temperature and pH measurements for two days and three times of day.
- `nutrient_removal_reconciliation.csv`: arithmetic QC comparing the published removal percentages with values recomputed from displayed, rounded inlet/outlet concentrations.
- `oxygen_evolution_summary.csv`: the published aggregate ranges for ex-situ photosynthetic oxygen evolution and dark respiration (not individual observations).

## Context and caveats

- RWP1: 10,000 m², approximately 3,000 m³, approximately 25 m³/h wastewater feed.
- RWP2: 5,000 m², approximately 1,250 m³, approximately 10 m³/h wastewater feed.
- Dominant organism reported: *Micractinium pusillum* within a wastewater-derived phytoplankton/bacterial consortium.
- The trial was conducted in mid-August 2021. Table 2 values are discrete measurements at one sampling position after the paddlewheel, not continuous daily profiles.
- Table 1 concentrations are averages. Removal percentages are source-reported; they are not a complete time-resolved nutrient mass balance.
- DO is percent saturation, not oxygen production rate. The paper separately reports ex-situ Clark-electrode oxygen evolution and respiration ranges in the text; those are summarized in the discovery report, not added as fictitious time-series rows.
- No uncertainty estimates are added where the source table does not provide them.

## Intended use

Use these transcribed tables only for:
1. reproducibility checks of the paper's reported summary values;
2. a coarse process-analogue test for nutrient removal and diurnal DO/thermal response;
3. verification that GAIAGENESIS keeps DO state observations separate from oxygen production flux.

Do not use them to calibrate PCC 7942, *Nannochloropsis*, or a flat-panel underwater reactor. Do not fit high-frequency dynamics to six discrete DO observations.
