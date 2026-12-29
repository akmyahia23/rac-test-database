"""Canonical schema for recycled-aggregate concrete (RAC) mix and test records.

Each field has a canonical name, a unit, and a plausible physical range. The ranges are
screening limits used to flag records for review; they are not acceptance criteria.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Field:
    name: str          # canonical column name
    unit: str
    low: float         # values below this are flagged
    high: float        # values above this are flagged
    description: str


FIELDS = [
    Field("rca_density_kg_m3", "kg/m3", 2000, 3000, "Apparent density of the recycled coarse aggregate"),
    Field("rca_crushing_value_pct", "%", 0, 40, "Crushing value of the recycled coarse aggregate"),
    Field("rca_water_absorption_pct", "%", 0, 15, "Water absorption of the recycled coarse aggregate"),
    Field("cement_kg_m3", "kg/m3", 100, 700, "Cement content"),
    Field("fly_ash_kg_m3", "kg/m3", 0, 500, "Fly ash content"),
    Field("ggbs_kg_m3", "kg/m3", 0, 400, "Ground granulated blast-furnace slag content"),
    Field("water_kg_m3", "kg/m3", 100, 320, "Mixing water content"),
    Field("sand_kg_m3", "kg/m3", 300, 1000, "Fine aggregate content"),
    Field("coarse_aggregate_kg_m3", "kg/m3", 700, 1500, "Total coarse aggregate (natural + recycled)"),
    Field("replacement_ratio_pct", "%", 0, 100, "Recycled coarse aggregate replacement ratio by mass"),
    Field("superplasticizer_kg_m3", "kg/m3", 0, 60, "Superplasticizer content"),
    Field("compressive_strength_mpa", "MPa", 5, 120, "28-day compressive strength"),
]

FIELD_BY_NAME = {f.name: f for f in FIELDS}

# Derived quantities computed by the loader, with their own screening ranges.
DERIVED = [
    Field("binder_kg_m3", "kg/m3", 200, 800, "Cement + fly ash + GGBS"),
    Field("water_binder_ratio", "-", 0.20, 0.90, "Water / binder by mass"),
    Field("fresh_density_kg_m3", "kg/m3", 2000, 2700, "Sum of all constituent masses per cubic metre"),
]

# Mapping from the column headers of the Mendeley Data source file
# (Zhang et al. 2026, DOI 10.17632/3xvfyycp8d.1) to canonical names.
MENDELEY_3XVFYYCP8D = {
    "record_id": "record_id",
    "source_reference": "source_reference",
    "ρ-RCA (kg/m3)": "rca_density_kg_m3",
    "CV-RCA (%)": "rca_crushing_value_pct",
    "W-RCA (%)": "rca_water_absorption_pct",
    "Cement (kg/m3)": "cement_kg_m3",
    "FA (kg/m3)": "fly_ash_kg_m3",
    "GGBS (kg/m3)": "ggbs_kg_m3",
    "Water (kg/m3)": "water_kg_m3",
    "Sand (kg/m3)": "sand_kg_m3",
    "CA (kg/m3)": "coarse_aggregate_kg_m3",
    "RAR (%)": "replacement_ratio_pct",
    "SP (kg/m3)": "superplasticizer_kg_m3",
    "CS (MPa)": "compressive_strength_mpa",
    "outlier_flag": "source_outlier_flag",
}
