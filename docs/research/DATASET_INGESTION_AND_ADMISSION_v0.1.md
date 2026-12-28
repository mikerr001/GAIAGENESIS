# Research dataset ingestion and admission

## Authorisation and scope

The project owner approved the public research dataset programme for ingestion on 2026-12-29. This authorises retrieval and research use under each source's published licence. The approval does not remove the need to preserve provenance, respect experimental design or separate organism-specific parameter sets.

## First ingestion batch: BCO-DMO Series 4A

The allow-list is `data/research_dataset_catalog.json`. Six small primary CSV files are approved for retrieval:

| ID | Measured content | Intended first use |
|---|---|---|
| 807402 | Chlorophyll, particulate organic carbon and nitrogen | Cellular C/N response |
| 807026 | Nitrate and phosphate | Nutrient concentration response |
| 807010 | Dissolved inorganic carbon | Carbonate-system observations |
| 806998 | pH | Paired carbonate-system context |
| 808174 | Raw fluorescence | LC3 photophysiology processing |
| 807327 | Cell abundance and size | Cell density and size response |

All six records are from the same Series 4A project and identify *Synechococcus elongatus* CCMP1629. They report CC BY 4.0. Join records only using verified treatment, tube, phase and day identifiers; never by row order.

The related BCO-DMO record 811093 is deliberately held: its current landing page is marked under revision/not validated and does not expose an accessible primary data table. It is not part of the initial retrieval batch.

## Retrieve and verify raw files

From the repository root with Python 3.12:

```bash
python -m gaiagenesis.cli.main datasets list
python -m gaiagenesis.cli.main datasets fetch BCODMO-807402 BCODMO-807026 BCODMO-807010 BCODMO-806998 BCODMO-808174 BCODMO-807327
python -m gaiagenesis.cli.main datasets verify
```

The default output is `data/raw/research/`. Each dataset receives its own directory and original filename. The retrieval manifest records DOI, licence, organism, source/download URL, retrieval timestamp, byte count and SHA-256. Existing raw files are never overwritten. Downloads are restricted to allow-listed HTTPS hosts and a 10 MiB per-file limit.

A GitHub Actions retrieval workflow also downloads these six files and stores the raw files plus retrieval manifest as a 30-day artifact. This provides a reproducible remote retrieval path without committing unreviewed raw data into the source tree.

## Processing and calibration sequence

1. Freeze downloaded raw files and retrieval manifest.
2. Inspect each CSV metadata header, units, missing-value codes, replicate IDs, treatment IDs and sampling phase.
3. Build a versioned parser that removes only documented metadata/header rows; retain raw bytes and hash each processed derivative.
4. Reconcile Series 4A datasets by explicit treatment, tube, phase and day identifiers; quantify unmatched records.
5. Calculate only measured endpoints supported by the data. Do not infer oxygen production, crop nutrient demand or gas-transfer coefficients from POC, pH or fluorescence alone.
6. Fit a CCMP1629-specific response model using independent treatment groups; reserve whole treatment combinations or experimental batches for holdout evaluation.
7. Keep the existing PCC 7942 model separate. CCMP1629 calibration cannot silently calibrate PCC 7942.

## Crop datasets

The approved crop programme includes:
- UC Davis butterhead lettuce NFT dataset, Zenodo DOI 10.5281/zenodo.16912088, CC BY 4.0. It contains hourly canopy images, 30-minute environmental/nutrient-solution observations, and daily fresh biomass for 18 identified lettuce heads over one cultivation cycle.
- USDA Ag Data Commons Bibb lettuce NPK-limitation dataset, DOI 10.15482/USDA/ADC/28801286.v1, CC0 1.0.
- A separate Bibb lettuce validation dataset referenced in the 2025 modelling literature (DOI 10.15482/USDA/ADC/29646779); source version, file inventory and licence must be confirmed before admission as independent validation evidence.

The downloader currently implements the BCO-DMO CSV batch first. Zenodo and Figshare/Ag Data Commons file API adapters remain the next ingestion increment; those crop files are approved but not yet retrieved.

## Attribution

BCO-DMO identifies CC BY 4.0 for the Series 4A files and recommends dataset-specific citation and attribution. Retain DOI, authors, licence, original source URL and any modifications in every processed derivative and publication.
