import pandas as pd
from src import config
from src.raster_utils import compute_zonal_stats
from src.vector_utils import (
    add_area_km2,
    add_demographic_vulnerability,
    detect_tract_id,
    join_survey_points_to_tracts,
    join_trees_to_tracts,
    load_geojson,
)


def main():
    config.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Load vector layers
    print("Loading census tracts, tree inventory, and survey data...")
    tracts = load_geojson(config.TRACTS_GEOJSON)
    trees = load_geojson(config.TREES_GEOJSON)
    survey = load_geojson(config.SURVEY_GEOJSON)
    tract_id = detect_tract_id(tracts)
    print(f"Loaded {len(tracts)} tracts (ID: {tract_id}), {len(trees)} trees, and {len(survey)} survey records.")

    # Calculate tract area in km² (UTM Zone 12N)
    tracts = add_area_km2(tracts, config.PROJECTED_CRS)

    # 2. Compute zonal statistics from GeoTIFFs (LST, Albedo, NDVI) with nodata masking
    print("Computing LST zonal stats...")
    temp_stats = compute_zonal_stats(
        tracts, config.TEMP_TIF, prefix="lst_f", stats=["mean", "median", "min", "max"]
    )

    print("Computing albedo zonal stats...")
    albedo_stats = compute_zonal_stats(
        tracts, config.ALBEDO_TIF, prefix="albedo", stats=["mean", "median", "min", "max"]
    )

    print("Computing NDVI zonal stats...")
    ndvi_stats = compute_zonal_stats(
        tracts, config.NDVI_TIF, prefix="ndvi", stats=["mean", "median", "min", "max"]
    )

    # 3. Combine raster stats onto tracts
    dataset = pd.concat(
        [tracts.reset_index(drop=True), temp_stats, albedo_stats, ndvi_stats],
        axis=1,
    )

    # 4. Join tree inventory points and compute tree density
    print("Joining tree points to tracts...")
    dataset = join_trees_to_tracts(dataset, trees, tract_id)

    # 5. Extract demographic heat vulnerability (senior population age 65+)
    print("Adding demographic vulnerability indicators (age 65+)...")
    dataset = add_demographic_vulnerability(dataset)

    # 6. Spatial join community survey points
    if survey.geom_type.isin(["Point", "MultiPoint"]).any():
        print("Joining survey points to tracts...")
        dataset = join_survey_points_to_tracts(dataset, survey, tract_id)
    else:
        print(f"Skipping point join (survey geometry types: {survey.geom_type.unique()}).")

    # Flag core Tempe tracts vs regional buffer tracts
    if "City" in dataset.columns:
        dataset["in_tempe_city"] = dataset["City"] == "Tempe"

    # 7. Export to GeoJSON (web CRS) and CSV
    dataset.to_crs(config.WEB_CRS).to_file(config.DATASET_GEOJSON, driver="GeoJSON")
    dataset.drop(columns="geometry").to_csv(config.DATASET_CSV, index=False)

    print(f"\nSuccessfully saved:\n  - {config.DATASET_GEOJSON}\n  - {config.DATASET_CSV}")


if __name__ == "__main__":
    main()
