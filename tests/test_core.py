import os

import pandas as pd
import pytest

from racdb.core import add_derived, load_mendeley, validate

REAL = os.path.join(os.path.dirname(__file__), "..", "data", "raw", "compressive_strength_database.xlsx")


def row(**kw):
    base = dict(record_id="T1", source_reference="1", rca_density_kg_m3=2500, rca_crushing_value_pct=15,
                rca_water_absorption_pct=4, cement_kg_m3=360, fly_ash_kg_m3=0, ggbs_kg_m3=0, water_kg_m3=180,
                sand_kg_m3=670, coarse_aggregate_kg_m3=1100, replacement_ratio_pct=50,
                superplasticizer_kg_m3=0, compressive_strength_mpa=35)
    base.update(kw)
    return base


def test_derived_quantities():
    df = add_derived(pd.DataFrame([row()]))
    assert df.loc[0, "water_binder_ratio"] == pytest.approx(0.5)
    assert df.loc[0, "recycled_aggregate_kg_m3"] == pytest.approx(550)
    assert df.loc[0, "fresh_density_kg_m3"] == pytest.approx(360 + 180 + 670 + 1100)


def test_clean_record_has_no_issues():
    assert validate(add_derived(pd.DataFrame([row()]))).empty


def test_out_of_range_and_duplicate_are_flagged():
    df = add_derived(pd.DataFrame([row(), row(record_id="T2"), row(record_id="T3", replacement_ratio_pct=140)]))
    issues = validate(df)
    assert ((issues.record_id == "T2") & issues.issue.str.contains("duplicate")).any()
    assert ((issues.record_id == "T3") & (issues.field == "replacement_ratio_pct")).any()


@pytest.mark.skipif(not os.path.exists(REAL), reason="real data file not present")
def test_real_dataset_loads_with_every_record_sourced():
    df = load_mendeley(REAL)
    assert len(df) == 1736
    assert df["source_reference"].notna().all()
    assert df["source_reference"].nunique() == 116
