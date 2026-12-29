"""Load, harmonise and validate recycled-aggregate concrete records."""
from __future__ import annotations

import pandas as pd

from .schema import DERIVED, FIELDS, MENDELEY_3XVFYYCP8D


def load_mendeley(path: str) -> pd.DataFrame:
    """Read the Mendeley Data compressive-strength workbook and return canonical columns.

    In the source file the reference number is written only on the first record of each
    publication, so it is forward-filled here to give every record its source.
    """
    raw = pd.read_excel(path)
    missing = [c for c in MENDELEY_3XVFYYCP8D if c not in raw.columns]
    if missing:
        raise ValueError(f"source file is missing expected columns: {missing}")
    df = raw.rename(columns=MENDELEY_3XVFYYCP8D)[list(MENDELEY_3XVFYYCP8D.values())].copy()
    df["source_reference"] = df["source_reference"].ffill().astype(str).str.strip("[] ")
    return add_derived(df)


def add_derived(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["binder_kg_m3"] = df["cement_kg_m3"] + df["fly_ash_kg_m3"] + df["ggbs_kg_m3"]
    df["water_binder_ratio"] = df["water_kg_m3"] / df["binder_kg_m3"]
    df["fresh_density_kg_m3"] = (df["binder_kg_m3"] + df["water_kg_m3"] + df["sand_kg_m3"]
                                 + df["coarse_aggregate_kg_m3"] + df["superplasticizer_kg_m3"])
    df["recycled_aggregate_kg_m3"] = df["coarse_aggregate_kg_m3"] * df["replacement_ratio_pct"] / 100.0
    return df


def validate(df: pd.DataFrame) -> pd.DataFrame:
    """Return one row per issue found: record_id, field, issue, value."""
    issues = []
    for f in list(FIELDS) + list(DERIVED):
        if f.name not in df.columns:
            issues.append(("<table>", f.name, "column missing", None))
            continue
        col = pd.to_numeric(df[f.name], errors="coerce")
        for rid, v in df.loc[col.isna(), "record_id"].items():
            issues.append((df.at[rid, "record_id"], f.name, "missing or non-numeric", None))
        bad = (col < f.low) | (col > f.high)
        for idx in df.index[bad.fillna(False)]:
            issues.append((df.at[idx, "record_id"], f.name, f"outside screening range {f.low}-{f.high} {f.unit}", float(col[idx])))
    data_cols = [f.name for f in FIELDS]
    dup = df.duplicated(subset=[c for c in data_cols if c in df.columns], keep="first")
    for idx in df.index[dup]:
        issues.append((df.at[idx, "record_id"], "<record>", "exact duplicate of an earlier record", None))
    return pd.DataFrame(issues, columns=["record_id", "field", "issue", "value"])


def summarise(df: pd.DataFrame, issues: pd.DataFrame) -> dict:
    flagged = issues.loc[issues["record_id"] != "<table>", "record_id"].nunique()
    bins = pd.cut(df["replacement_ratio_pct"], [-0.1, 0, 25, 50, 75, 99.9, 100],
                  labels=["0", "1-25", "26-50", "51-75", "76-99", "100"])
    by_ratio = df.groupby(bins, observed=True)["compressive_strength_mpa"].agg(["count", "mean", "std"]).round(2)
    return {
        "records": int(len(df)),
        "sources": int(df["source_reference"].nunique()),
        "records_with_issues": int(flagged),
        "records_clean": int(len(df) - flagged),
        "issues_by_type": {f"{k[0]}: {k[1]}": int(v)
                           for k, v in issues.groupby(["field", "issue"]).size().sort_values(ascending=False).items()},
        "strength_by_replacement_ratio": {str(k): {"n": int(r["count"]), "mean_mpa": float(r["mean"]), "std_mpa": float(r["std"])}
                                          for k, r in by_ratio.iterrows()},
    }
