# ATP3 Unified Field Study Campaign Comparison v0.1

**Purpose:** define how the six ATP3 Unified Field Studies should be acquired and analyzed as a multi-campaign algae process dataset family without pooling unlike experiments.

## Campaign map

| Campaign | Period | Organisms | Main design | Catalogue inventory | Appropriate role |
|---|---|---|---|---|---|
| UFS-1 | Oct–Dec 2013 | *Nannochloropsis oceanica* KA32 | Six-site operational protocol run-through; no harvests | 17 Data.gov resources | Site/operator/protocol and instrumentation comparability only |
| UFS-2 | Apr–May 2014 | *N. oceanica* KA32 | Inter-testbed biomass/lipid productivity; harvest and pond operation summaries | 19 Data.gov entries; 14 files; 17,983,321 bytes retrieved and profiled | Harvest/AFDW and sensor-QC profile complete; nutrient closure still unverified |
| UFS-3 | Jun–Sep 2014 | KA32 and *Chlorella vulgaris* LRB-AZ-1201 | Three harvests/week with multiple dilution rates vs one harvest/week with one dilution rate | 25 entries; 13 CSV + 7 definition PDFs | Harvest/dilution strategy, seasonal and strain-specific comparisons |
| UFS-4 | Sep–Dec 2014 | KA32 and LRB-AZ-1201 | Harvest-frequency/dilution comparison across testbeds | 25 entries; 13 CSV + 7 definition PDFs | Autumn campaign comparison |
| UFS-5 | Dec 2014–Mar 2015 | KA32 and LRB-AZ-1201 | Harvest-frequency/dilution comparison in winter conditions | 25 entries; 13 CSV + 7 definition PDFs | Winter campaign and cold-season process response |
| UFS-6 | Mar–Jun 2015 | LRB-AZ-1201 then KA32 | Part 1: Chlorella dilution 0.11 vs 0.214 day⁻¹. Part 2: Nannochloropsis nitrogen-source experiment | 25 entries; 13 CSV + 7 definition PDFs | Two separate factor studies; never one factorial dataset |

All six are public CC BY 4.0 records at Data.gov/NREL. The catalogue entry count includes reference links and landing pages; it is not the same as the number of downloadable data files.

## Common data types

The campaign records include some combination of:
- pond operational/harvest summaries: date, strain, batch, source ID, treatment, pond depth, harvest number/interval/volume/amount, AFDW, crash flag, operator comments;
- nutrient concentrations and molar N:P ratio;
- biomass concentration, dry weight, AFDW, ash, OD680/OD750;
- provider-calculated total N/P supplied/utilized, efficiency/demand and photosynthetic biomass per PAR/global light energy;
- biomass composition (lipid, protein, carbohydrate as % ash-free dry weight);
- instrumentation (pH, ORP, temperature, conductivity, DO concentration/saturation, salinity, PAR);
- weather (air temperature, RH, global light, precipitation, wind speed/direction).

## Non-negotiable interpretation rules

1. **Do not pool strains.** KA32 and LRB-AZ-1201 have separate operational and harvest records. No transfer to PCC 7942 or *Synechococcus elongatus* is justified.
2. **Do not pool campaigns as one experiment.** UFS-1 has no harvests; UFS-2 has only KA32; UFS-3/4/5 compare harvest/dilution schedules; UFS-6 contains two different interventions.
3. **Preserve site, pond, batch, treatment and harvest hierarchy.** Hold out complete testbeds/ponds/campaign blocks; never random-split rows.
4. **Treat N/P supply/utilization fields as provider-derived.** Recompute only when primary dosing, liquid volume, dilution, sample loss and harvest-removal records are available. Otherwise retain the provider values as source-reported estimates.
5. **PAR coverage is pond-limited.** Data.gov descriptions state the PAR sensor was connected to only one pond. Do not copy PAR across ponds.
6. **Composition values average technical replicates.** The CSVs include missing values due to QC failures or collection errors. Do not invent replicate variance.
7. **DO is not oxygen evolution.** DO concentration/saturation is a state measurement, not gas production flux.
8. **Open ponds are process analogues only.** They cannot validate underwater pressure, flat-panel geometry, gas-transfer design, or target-strain physiology.

## Recommended acquisition order

1. **UFS-2 acquired and profiled:** 14 files, 17,983,321 bytes. Harvest mass identity and harvest-summary join pass; nutrient closure remains unverified.
2. **UFS-3 and UFS-5 next:** retrieve the strain-specific operation/harvest summaries and harvest-event files for both strains, then composition and definitions. These provide distinct summer and winter comparisons.
3. **UFS-4:** fill the autumn campaign gap and compare with UFS-3/5.
4. **UFS-6:** keep the Chlorella dilution experiment and Nannochloropsis nitrogen-source experiment as separate analysis units.
5. **UFS-1:** use as a protocol/site comparability baseline, not productivity calibration.

## Acceptance receipt for each campaign

- source URL, licence, provider version, retrieval time, file byte counts, provider checksum and local SHA-256;
- file inventory and exact variable dictionary;
- strain/site/pond/batch/treatment hierarchy;
- join audit and missingness by variable and experimental unit;
- source-measured versus provider-derived variable labels;
- biomass/harvest reconciliation where definitions allow;
- independent-site or independent-campaign holdout metrics;
- explicit statement of which resource-cycle quantities remain unidentifiable.

**Promotion rule:** the UFS family may support an empirical open-pond algae process module. It does not validate the integrated GAIAGENESIS underwater biosphere.


## UFS-2 retrieval receipt

The UFS-2 raw package is stored under data/raw/research/OPENEI-689/ with per-file SHA-256 and byte counts in data/raw/research/retrieval_manifest.json. The first profile is stored under data/processed/research/atp3-ufs2/. The profile establishes harvest/summary join integrity and composition joins by Tracking.ID, but does not promote the dataset beyond PROFILED_NOT_CALIBRATED.
