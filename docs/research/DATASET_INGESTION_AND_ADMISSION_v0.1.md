# Research dataset ingestion and admission

## User authorisation

The project owner approved the candidate research datasets for ingestion on 2026-12-29. The approved scope includes public BCO-DMO Series 4A data for *Synechococcus elongatus* CCMP1629 and public hydroponic lettuce records. This approval authorises retrieval and research use under each source's published licence; it does not waive scientific quality review or permit parameter transfer between strains.

## First ingestion batch: BCO-DMO Series 4A

The machine-readable allow-list is `data/research_dataset_catalog.json`. It includes six small primary CSV files:

| ID | Measured content | Intended first use |
|---|---|---|
| 807402 | Chlorophyll, particulate organic carbon and nitrogen | Carbon/nitrogen state response |
| 807026 | Nitrate and phosphate | Nutrient concentration response |
| 807010 | Dissolved inorganic carbon | Carbonate-system observations |
| 806998 | pH | Paired carbonate-system context |
| 808174 | Raw fluorescence | Reproducible photophysiology processing |
| 807327 | Cell abundance and size | Cell density and size response |

All six records identify *S. elongatus* CCMP1629 and report CC BY 4.0. They are from the same Series 4A project; they must be joined only through verified sample/treatment identifiers, never by row order.

## Retrieve raw files

From the repository root with Python 3.12:

```bash
python -m gaiagenesis.cli.main datasets list
python -m gaiagenesis.cli.main datasets fetch BCODMO-807402 BCODMO-807026 BCODMO-807010 BCODMO-806998 BCODMO-808174 BCODMO-807327
```

The default output is `data/raw/research/`. Each dataset gets its own directory and original filename. The retrieval manifest records source DOI, licence, organism, source/download URL, retrieval timestamp, byte count and SHA-256. Existing raw files are never overwritten. Downloads are restricted to allow-listed HTTPS hosts and a 10 MiB per-file limit.

## Processing and calibration sequence

1. Freeze the downloaded raw files and retrieval manifest.
2. Inspect every CSV's metadata header, units, missing-value codes, replicate IDs, treatment IDs and sampling phase.
3. Build a versioned parser that removes only documented metadata/header rows; retain raw bytes and hash the processed derivative.
4. Reconcile Series 4A datasets by explicit treatment, tube, phase and day identifiers; quantify unmatched records.
5. Calculate only measured endpoints supported by the data. Do not infer oxygen production, crop nutrient demand or gas-transfer coefficients from POC, pH or fluorescence alone.
6. Fit a CCMP1629-specific response model using independent treatment groups; reserve whole treatment combinations or experimental batches for holdout evaluation.
7. Keep the existing PCC 7942 model separate. CCMP1629 calibration cannot silently calibrate PCC 7942.

## Crop datasets

The approved crop branch includes the 2025 UC Davis butterhead lettuce NFT dataset (Zenodo DOI 10.5281/zenodo.17041810; CC BY 4.0) and the USDA Ag Data Commons Bibb lettuce NPK-limitation dataset (DOI 10.15482/USDA/ADC/28801286.v1; CC0 1.0). A separate hydroponic Bibb lettuce validation record is also identified in the associated 2025 modelling paper (DOI 10.15482/USDA/ADC/29646779). The downloader currently implements the BCO-DMO CSV batch first; the Zenodo/Figshare file APIs are a subsequent adapter, so those crop records remain approved but not yet ingested.

## Attribution

BCO-DMO recommends dataset-specific citation and attribution and identifies CC BY 4.0 for the Series 4A files. Retain the DOI, authors, licence, original source URL and any modifications in every processed derivative and publication.
