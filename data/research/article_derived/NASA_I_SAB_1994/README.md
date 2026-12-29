# NASA KSC Intermediate-Scale Aerobic Bioreactor (I-SAB) — article-derived tables

**Source:** Finger & Strayer (1994), “Development of an Intermediate-Scale Aerobic Bioreactor to Regenerate Nutrients from Inedible Crop Residues,” SAE Technical Paper 941501 / NASA-CR-202467, NTRS 19970001749.  
**Canonical record:** https://ntrs.nasa.gov/citations/19970001749  
**PDF:** https://ntrs.nasa.gov/api/citations/19970001749/downloads/19970001749.pdf  
**Evidence class:** NASA_REPORT_TABLE_TRANSCRIPTION.  
**Rights caution:** NTRS lists the record as public and displays a public-use statement, but the PDF itself carries SAE copyright/reproduction restrictions. Only factual table data are transcribed here; verify reuse permissions before redistributing the original paper or substantial expressive material.

## Files

- `table1_bioreactor_operating_response.csv`: eight short runs varying culture replacement, daily wheat-residue solids loading and solids recycle; reports dry-weight loss and carbon mineralized to CO2-C.
- `table2_mineral_content_replenishment.csv`: mineral concentrations in aerobic bioreactor effluent, aqueous leachate and Hoagland solution.
- `operating_envelope.csv`: selected reactor geometry, process and monitoring settings described in the report.
- `table1_marginal_effects_descriptive.csv`: descriptive marginal means across the eight Table 1 runs; no inferential statistics.
- `table2_ratio_reconciliation.csv`: arithmetic check of reported effluent/leachate and effluent/Hoagland concentration ratios.

## Process context

Three 8 L working-volume intermediate-scale aerobic CSTRs were developed. Mixed microbial communities degraded milled inedible crop residues. The reactor was instrumented for pH, temperature, aeration mass flow, dissolved oxygen and headspace CO2; the paper states that monitored parameters were permanently recorded at 5-minute intervals. The raw logger records are not attached to the public report.

The main process variables in the short runs were:
- culture replacement rate: 1/8 or 1/4 reactor volume per day;
- dried wheat residue feed: 20 or 40 g dry weight per day;
- solids recycling: absent or present (about one-third of harvested solids returned).

## Interpretation and non-identifiability

1. The eight runs are reported as a process-variable comparison; the paper does not establish independent replication for each cell of a fully replicated factorial design.
2. Dry-weight loss is not equal to organic decomposition. The authors explicitly state that soluble minerals remain in the measured dry mass and that dry-weight measurements include both residual crop material and microbial biomass.
3. Table 1 carbon-to-CO2-C is a calculated carbon mineralization fraction, not a direct gas sensor total; CO2 was monitored separately.
4. Table II compares concentrations, not total recovered nutrient masses. Without total effluent/leachate volumes and feed nutrient inventories, concentration ratios do not equal recovery fractions.
5. The effluent nitrate concentration exceeded leachate (145% in the table), probably because nitric acid was used for pH control; the authors explicitly discuss this.
6. Effluent contains CO2-C and microbial biomass, unlike leachate/Hoagland. This is a process difference, not a simple nutrient-solution equivalence.
7. The report describes 76-day wheat growth support, with I-SAB #2 started at day 23 using 50% inoculum from I-SAB #1; I-SAB #2 ran 47 days.
8. A one-line gassing-out equation in the paper appears to omit a minus sign: the standard dynamic relation is `ln(1-C/C*) = -kLa·t`. Preserve the printed equation in source notes and verify the original derivation before implementing any fit.

## What this can support

- A measurable waste-processing module contract: crop residue feed → microbial conversion → CO2-C output + nutrient-bearing effluent + microbial biomass.
- Process sensitivity analysis for culture replacement, solids loading and solids recycling.
- Unit tests for mineral concentration comparisons and process-parameter bookkeeping.
- A benchmark for oxygen-transfer and DO monitoring architecture.

It does not validate algal nutrient recovery, target-strain growth, or a closed system nutrient balance. The I-SAB effluent is a mixed-microbial mineralization product from crop residues, not algae-derived biomass.
