# NASA KSC Biomass Production Chamber — article-derived tables

**Source:** Wheeler et al., *Crop Production for Advanced Life Support Systems: Observations From the Kennedy Space Center Breadboard Project*, NASA/TM-2003-211184 (February 2003), NTRS accession 20030032422.  
**Canonical record:** https://ntrs.nasa.gov/citations/20030032422  
**PDF:** https://ntrs.nasa.gov/api/citations/20030032422/downloads/20030032422.pdf  
**Rights:** NASA NTRS describes this as a US Government work; public use permitted.  
**Evidence class:** NASA_REPORT_TABLE_TRANSCRIPTION.  
**Status:** TRANSCRIBED_FROM_PUBLISHED_REPORT_TABLES__NOT_RAW_SENSOR_DATA.

## Files

- `table6_life_support_outputs.csv`: crop-trial aggregate days, biomass, edible biomass, biomass-carbon-derived CO2/O2 estimates and condensate water.
- `table7_yields_and_PAR.csv`: photoperiod/PPF, daily PAR, biomass and edible biomass productivity and radiation-use efficiency.
- `table9_water_nutrient_acid_requirements.csv`: crop-average water use, cation replenishment, acid addition and derived resource-use efficiencies.
- `table6_total_reconciliation.csv`: arithmetic reconciliation of transcribed Table 6 rows against the report's source total.
- `README.md`: source, units, footnotes and interpretation constraints.

## Measurement and system context

The Biomass Production Chamber (BPC) was an atmospherically closed 113 m³ chamber with a nominal 20 m² growing area. Crops were grown hydroponically using nutrient film technique. Typical CO2 setpoints were 1,000 or 1,200 µmol/mol, with crop-dependent photoperiod and PAR. The report summarizes studies from the KSC Advanced Life Support programme, not one common factorial experiment.

## Critical distinctions

1. Table 6 CO2 fixed and O2 produced are **estimated from total biomass and tissue carbon content** (the report's footnote 1). They are not direct gas measurements.
2. The report separately describes whole-chamber CO2 exchange from closed-system concentration changes and semi-closed CO2 addition rates. Figures 10–16 are separate evidence and would require digitization to obtain numeric time series.
3. Table 6 water collected is condensate mass. Some values were estimated/interpolated where source data were missing (footnote 4), and some water totals were estimated from a partial chamber level (footnote 5).
4. Table 9 nutrient use is total cation replenishment expressed as mmol K, Ca and Mg; it is not an ion-specific uptake series. Acid use is mmol H+.
5. Table 9 water use includes volumes from stock solution and nitric acid.
6. Footnotes identify different growing areas, early harvests, recycled-nutrient treatments and simultaneous crop tests. Do not pool rows without retaining these flags.
7. The 418-day potato trial (BWP941) represents successive production generations, not one ordinary crop cycle.
8. BPC studies were conducted at elevated CO2 and high light; these are process analogues, not direct parameters for Kenyan ASAL lettuce or the proposed underwater structure.

## Footnote transcription

- Table 6: (2) only upper half of chamber used; (3) three-quarters of available area used and plants harvested before maturity; (4) some data missing and water totals estimated by interpolation; (5) data from level four only and water estimated pending final compilation; (6) half the plants grown on recycled nutrients from an aerobic bioreactor; (7) simultaneous tomato (10 m²) and soybean (10 m²) in chamber halves; (8) upper chamber harvested at day 84 and lower chamber at day 91.
- Table 7: (1) based on 20 m² available area; (2) seedling-cover days excluded from full-light calculations (wheat/soybean/lettuce first four days, potato first three); (3) potato photoperiod extension tests; (4) half plants grown on recycled nutrients from aerobic bioreactor.

## Intended use

Use these tables to:
- benchmark crop-specific biomass productivity, edible fraction and PAR response;
- check whether water, cation replenishment and acid additions are represented as distinct resource streams;
- test unit conversions and aggregate resource-output calculations;
- compare Table 6 biomass-derived gas estimates with separately measured whole-chamber gas exchange only after source methods are reconciled.

Do not treat Table 6 CO2/O2 estimates as gas-sensor observations, Table 9 cation additions as exact plant uptake, or any table as a validated universal crop model.
