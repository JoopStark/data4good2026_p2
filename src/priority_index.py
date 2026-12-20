from pathlib import Path
import geopandas as gpd
import pandas as pd
from src import config


def min_max_scale(series: pd.Series) -> pd.Series:
    """Scale a series to [0, 1]. Returns 0.5 if constant."""
    s_min = series.min()
    s_max = series.max()
    if s_max == s_min:
        return pd.Series(0.5, index=series.index)
    return (series - s_min) / (s_max - s_min)


def compute_priority_index(
    gdf: gpd.GeoDataFrame,
    w_lst: float = 0.35,
    w_albedo: float = 0.20,
    w_ndvi: float = 0.25,
    w_vuln: float = 0.20,
) -> gpd.GeoDataFrame:
    """
    Compute Heat Vulnerability & Priority Index for Tempe census tracts.
    Combines daytime thermal exposure (LST), surface heat absorption (1 - Albedo),
    vegetative deficit (1 - NDVI), and social vulnerability (seniors age 65+).
    """
    out = gdf.copy()

    # Normalize metrics to [0, 1]
    out["lst_norm"] = min_max_scale(out["lst_f_mean"])
    out["albedo_inv_norm"] = 1.0 - min_max_scale(out["albedo_mean"])
    out["ndvi_inv_norm"] = 1.0 - min_max_scale(out["ndvi_mean"])
    out["vuln_age65_norm"] = min_max_scale(out["pct_65_plus"])

    # Composite priority score on 0 - 100 scale
    out["priority_score"] = (
        w_lst * out["lst_norm"]
        + w_albedo * out["albedo_inv_norm"]
        + w_ndvi * out["ndvi_inv_norm"]
        + w_vuln * out["vuln_age65_norm"]
    ) * 100.0

    out["priority_score"] = out["priority_score"].round(2)
    out["priority_rank"] = out["priority_score"].rank(ascending=False, method="min").astype(int)

    # Policy Intervention Classifier matching Tempe's municipal toolsets
    def classify_intervention(row):
        high_lst = row["lst_norm"] >= 0.5
        high_vuln = row["vuln_age65_norm"] >= 0.5
        low_ndvi = row["ndvi_inv_norm"] >= 0.5
        low_albedo = row["albedo_inv_norm"] >= 0.5

        if high_vuln and high_lst:
            strategy = "Residential Energy Equity & Cooling Access"
            action = (
                "Deploy energy efficiency retrofits, air conditioning subsidies, weatherization grants, "
                "and shade structures under Tempe's Residential Energy Equity Roadmap."
            )
        elif low_albedo and low_ndvi and high_lst:
            strategy = "Integrated Cool Corridor"
            action = (
                "Combined cool pavement sealants/reflective roofs and continuous sidewalk shade tree planting "
                "along arterial pedestrian routes."
            )
        elif low_albedo and high_lst:
            strategy = "Cool Roofs & Reflective Pavements"
            action = (
                "Prioritize municipal and commercial high-albedo roof retrofits and reflective pavement coatings "
                "in dense, highly impervious parcels."
            )
        elif low_ndvi and high_lst:
            strategy = "Right-of-Way Shade & Tree Planting"
            action = (
                "Target native low-water canopy planting through Tempe Tree Stewards and urban forestry right-of-way "
                "programs where space permits."
            )
        else:
            strategy = "Preservation & Monitoring"
            action = (
                "Maintain existing tree canopy health and monitor microclimate resilience through ongoing community survey checks."
            )

        return pd.Series([strategy, action], index=["recommended_intervention", "action_rationale"])

    interventions = out.apply(classify_intervention, axis=1)
    out["recommended_intervention"] = interventions["recommended_intervention"]
    out["action_rationale"] = interventions["action_rationale"]

    return out


def generate_priority_outputs(
    input_geojson: Path = config.DATASET_GEOJSON,
    output_csv: Path = config.PRIORITY_CSV,
    output_geojson: Path = config.PRIORITY_GEOJSON,
):
    """
    Generate ranked priority tracts table and geojson for city planners.
    Filters specifically to City of Tempe tracts.
    """
    gdf = gpd.read_file(input_geojson)
    tempe = gdf[gdf["City"] == "Tempe"].copy()

    scored = compute_priority_index(tempe)
    ranked = scored.sort_values("priority_rank", ascending=True)

    # Columns of interest for planners
    planner_cols = [
        "priority_rank",
        "OBJECTID",
        "priority_score",
        "recommended_intervention",
        "action_rationale",
        "lst_f_mean",
        "albedo_mean",
        "ndvi_mean",
        "tree_count",
        "trees_per_km2",
        "Total_population",
        "pop_65_plus",
        "pct_65_plus",
        "area_km2",
        "survey_response_count",
    ]

    export_df = ranked[planner_cols].copy()
    output_csv.parent.mkdir(parents=True, exist_ok=True)
    export_df.to_csv(output_csv, index=False)
    print(f"Exported ranked priority CSV: {output_csv}")

    # Export GeoJSON
    ranked.to_file(output_geojson, driver="GeoJSON")
    print(f"Exported priority GeoJSON: {output_geojson}")

    return ranked


if __name__ == "__main__":
    generate_priority_outputs()
