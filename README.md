# rac-test-database

A schema, loader and validator for recycled-aggregate concrete (RAC) mix and strength records.

Published RAC test results use different column names, units and conventions. This package maps a source dataset onto one
canonical set of fields, derives the quantities an engineer needs to compare mixes (binder content, water-binder ratio,
fresh density, recycled aggregate mass), and flags records that need review before they are used in any analysis.

Part of a research programme on qualifying recycled-aggregate concrete for structural use in U.S. seismic regions. Related repositories: `rac-test-database`, `rac-strength-reliability`, `cyclic-hysteresis-metrics`, `seismic-demand-lookup`, `us-seismic-exposure`.

## What it does

- `racdb/schema.py` defines 12 canonical fields and 3 derived fields, each with a unit and a screening range.
- `racdb.core.load_mendeley` reads the source workbook, renames columns, and attaches a source publication to every record
  (the source file writes the reference number only on the first record of each publication).
- `racdb.core.validate` reports missing values, values outside the screening ranges, and exact duplicate records.
- The command line writes a canonical CSV, an issue list, a summary and a data dictionary.

## Run

```
pip install -r requirements.txt
python -m racdb data/raw/compressive_strength_database.xlsx --out results
python -m pytest
```

## Result on the real dataset

Run on the 1,736-record compressive-strength database (116 source publications):

| Check | Records |
|---|---|
| Total records | 1,736 |
| Clean (no issue) | 1,654 |
| At least one issue | 82 |
| Fresh density outside 2,000–2,700 kg/m3 | 37 |
| Exact duplicate of an earlier record | 32 |
| Water-binder ratio outside 0.20–0.90 | 12 |
| Binder content outside 200–800 kg/m3 | 9 |
| Cement content outside 100–700 kg/m3 | 1 |

Mean 28-day strength by replacement ratio, before any adjustment for mix design:

| Replacement ratio | n | Mean (MPa) | SD (MPa) |
|---|---|---|---|
| 0% | 248 | 42.8 | 13.5 |
| 1–25% | 109 | 42.9 | 12.3 |
| 26–50% | 499 | 38.8 | 11.6 |
| 51–75% | 255 | 40.0 | 12.2 |
| 76–99% | 81 | 45.0 | 11.6 |
| 100% | 544 | 37.7 | 11.4 |

These raw means mix together different water-binder ratios and cannot be read as the effect of replacement ratio;
`rac-strength-reliability` makes that adjustment. A flagged record is a record to check against its source, not
necessarily an error. The screening ranges are the author's working limits and should be reviewed for each use.

## Data

Zhang, M., Liu, J., Chen, Y., Wang, Y., Kang, B., Lu, D. (2026). *Databases for synergistic multi-performance optimization of recycled aggregate concrete using explainable machine learning and NSGA-III*. Mendeley Data, V1. DOI [10.17632/3xvfyycp8d.1](https://doi.org/10.17632/3xvfyycp8d.1). Licence CC BY 4.0. The file in `data/raw/` is unmodified; `data/raw/SOURCE_README.md` is the authors' own description and reference list.

## Scope and limits

This is research software. It is not a design tool, and nothing it reports is a substitute for the judgment of the licensed engineer responsible for a structure.

