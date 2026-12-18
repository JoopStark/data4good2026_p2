import pandas as pd
from src import config
from src.raster_utils import compute_zonal_stats
from src.vector_utils import (
    add_area_km2,
    detect_tract_id,
    join_survey_points_to_tracts,
    load_geojson,
)


def main():
    config.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Load vector layers
    print("Loading census tracts and survey data...")
    tracts = load_geojson(config.TRACTS_GEOJSON)
    survey = load_geojson(config.SURVEY_GEOJSON)
    tract_id = detect_tract_id(tracts)
    print(f"Loaded {len(tracts)} tracts (ID: {tract_id}) and {len(survey)} survey records.")

    # 2. Compute zonal statistics from both GeoTIFFs
    print("Computing LST zonal stats...")
    temp_stats = compute_zonal_stats(
        tracts, config.TEMP_TIF, prefix="lst_f", stats=["mean", "median", "min", "max"]
    )

    print("Computing albedo zonal stats...")
    albedo_stats = compute_zonal_stats(
        tracts, config.ALBEDO_TIF, prefix="albedo", stats=["mean", "median", "min", "max"]
    )

    # 3. Combine raster stats onto tracts
    dataset = pd.concat(
        [tracts.reset_index(drop=True), temp_stats, albedo_stats],
        axis=1,
    )
    dataset = add_area_km2(dataset, config.PROJECTED_CRS)

    # 4. Spatial join community survey points
    if survey.geom_type.isin(["Point", "MultiPoint"]).any():
        print("Joining survey points to tracts...")
        dataset = join_survey_points_to_tracts(dataset, survey, tract_id)
    else:
        print(f"Skipping point join (survey geometry types: {survey.geom_type.unique()}).")

    # 5. Export to GeoJSON (web CRS) and CSV
    dataset.to_crs(config.WEB_CRS).to_file(config.DATASET_GEOJSON, driver="GeoJSON")
    dataset.drop(columns="geometry").to_csv(config.DATASET_CSV, index=False)

    print(f"\nSaved:\n  - {config.DATASET_GEOJSON}\n  - {config.DATASET_CSV}")


if __name__ == "__main__":
    main()