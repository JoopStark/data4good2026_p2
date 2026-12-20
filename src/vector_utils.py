from pathlib import Path
import geopandas as gpd


def load_geojson(path: Path) -> gpd.GeoDataFrame:
    """Load a GeoJSON file and drop rows with missing geometries."""
    gdf = gpd.read_file(path)
    gdf = gdf[gdf.geometry.notnull()].copy()
    return gdf


def detect_tract_id(tracts_gdf: gpd.GeoDataFrame) -> str:
    """Pick the most reliable unique tract identifier column."""
    for candidate in ["GEOID", "GEOID20", "GEOID10", "TRACTCE", "OBJECTID"]:
        if candidate in tracts_gdf.columns:
            return candidate
    raise ValueError(
        f"No standard tract ID column found. Available columns: {list(tracts_gdf.columns)}"
    )


def add_area_km2(gdf: gpd.GeoDataFrame, projected_crs: str) -> gpd.GeoDataFrame:
    """Add an accurate area_km2 column using a meter-based projection."""
    out = gdf.copy()
    out["area_km2"] = out.to_crs(projected_crs).geometry.area / 1e6
    return out


def join_survey_points_to_tracts(
    tracts_gdf: gpd.GeoDataFrame,
    survey_gdf: gpd.GeoDataFrame,
    tract_id_col: str,
) -> gpd.GeoDataFrame:
    """
    Spatially join community survey points into census tracts and
    merge back point counts.
    """
    survey_aligned = survey_gdf.to_crs(tracts_gdf.crs)

    # Rename tract ID temporarily to avoid _left / _right collision if survey also has OBJECTID
    tracts_key = tracts_gdf[[tract_id_col, "geometry"]].rename(
        columns={tract_id_col: "_tract_id"}
    )

    joined = gpd.sjoin(
        survey_aligned,
        tracts_key,
        how="inner",
        predicate="within",
    )

    counts = (
        joined.groupby("_tract_id")
        .size()
        .rename("survey_response_count")
        .reset_index()
        .rename(columns={"_tract_id": tract_id_col})
    )

    out = tracts_gdf.merge(counts, on=tract_id_col, how="left")
    out["survey_response_count"] = out["survey_response_count"].fillna(0).astype(int)
    return out


def join_trees_to_tracts(
    tracts_gdf: gpd.GeoDataFrame,
    trees_gdf: gpd.GeoDataFrame,
    tract_id_col: str,
) -> gpd.GeoDataFrame:
    """
    Spatially join city tree inventory points into census tracts and
    compute tree count and trees_per_km2.
    """
    trees_aligned = trees_gdf.to_crs(tracts_gdf.crs)

    tracts_key = tracts_gdf[[tract_id_col, "geometry"]].rename(
        columns={tract_id_col: "_tract_id"}
    )

    joined = gpd.sjoin(
        trees_aligned,
        tracts_key,
        how="inner",
        predicate="within",
    )

    counts = (
        joined.groupby("_tract_id")
        .size()
        .rename("tree_count")
        .reset_index()
        .rename(columns={"_tract_id": tract_id_col})
    )

    out = tracts_gdf.merge(counts, on=tract_id_col, how="left")
    out["tree_count"] = out["tree_count"].fillna(0).astype(int)

    if "area_km2" in out.columns:
        out["trees_per_km2"] = out["tree_count"] / out["area_km2"]

    return out


def add_demographic_vulnerability(tracts_gdf: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """
    Calculate senior (age 65+) population and percentage as heat vulnerability metrics
    from Census ACS demographics.
    """
    out = tracts_gdf.copy()
    age_65_cols = [
        "Total_population_AGE_65_to_69_y",
        "Total_population_AGE_70_to_74_y",
        "Total_population_AGE_75_to_79_y",
        "Total_population_AGE_80_to_84_y",
        "Total_population_AGE_85_years_a",
    ]

    avail_cols = [c for c in age_65_cols if c in out.columns]
    if avail_cols:
        out["pop_65_plus"] = out[avail_cols].sum(axis=1)
    elif "Total_population_SELECTED_AG_10" in out.columns:
        out["pop_65_plus"] = out["Total_population_SELECTED_AG_10"]
    else:
        out["pop_65_plus"] = 0

    if "Total_population" in out.columns:
        out["pct_65_plus"] = (
            (out["pop_65_plus"] / out["Total_population"].replace(0, float("nan"))) * 100
        ).fillna(0.0).round(2)
    else:
        out["pct_65_plus"] = 0.0

    return out