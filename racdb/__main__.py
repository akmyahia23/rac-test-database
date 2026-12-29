"""Command line: python -m racdb <source.xlsx> --out results"""
import argparse
import json
import os

from .core import load_mendeley, summarise, validate
from .schema import DERIVED, FIELDS


def main(argv=None):
    ap = argparse.ArgumentParser(description="Harmonise and validate a recycled-aggregate concrete dataset.")
    ap.add_argument("source", help="Mendeley Data compressive_strength_database.xlsx")
    ap.add_argument("--out", default="results", help="output folder")
    a = ap.parse_args(argv)

    df = load_mendeley(a.source)
    issues = validate(df)
    summary = summarise(df, issues)
    os.makedirs(a.out, exist_ok=True)
    df.to_csv(os.path.join(a.out, "rac_records_canonical.csv"), index=False)
    issues.to_csv(os.path.join(a.out, "validation_issues.csv"), index=False)
    with open(os.path.join(a.out, "summary.json"), "w", encoding="utf8") as fh:
        json.dump(summary, fh, indent=2)
    with open(os.path.join(a.out, "data_dictionary.csv"), "w", encoding="utf8") as fh:
        fh.write("field,unit,screening_low,screening_high,description\n")
        for f in list(FIELDS) + list(DERIVED):
            fh.write(f'{f.name},{f.unit},{f.low},{f.high},"{f.description}"\n')

    print(f"records: {summary['records']}  sources: {summary['sources']}")
    print(f"records with at least one issue: {summary['records_with_issues']}  clean: {summary['records_clean']}")
    for k, v in summary["issues_by_type"].items():
        print(f"  {v:5d}  {k}")
    print("28-day strength by replacement ratio (%):")
    for k, v in summary["strength_by_replacement_ratio"].items():
        print(f"  {k:>6}: n={v['n']:4d}  mean={v['mean_mpa']:.1f} MPa  sd={v['std_mpa']:.1f}")


if __name__ == "__main__":
    main()
