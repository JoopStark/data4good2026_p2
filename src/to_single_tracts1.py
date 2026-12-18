import geopandas as gpd
import pandas as pd
import rasterio
from rasterstats import zonal_stats

# 1. File paths
TEMP_TIF = "tempe_temp.tif"
ALBEDO_TIF = "tempe_albedo.tif"
TRACTS_PATH = "tempe_tracts.geojson"  # update if named differently
TREES_CSV = "temp_treee2021.geojson"  # update with your tree inventory CSV

# 2. Load tracts and match the raster CRS
tracts = gpd.read_file(TRACTS_PATH)
with rasterio.open(TEMP_TIF) as src:
  raster_crs = src.crs
tracts_raster_crs = tracts.to_crs(raster_crs)

# 3. Compute zonal statistics for LST and Albedo
temp_stats = pd.DataFrame(
    zonal_stats(
        tracts_raster_crs, TEMP_TIF, stats=["mean", "median", "min", "max"]
    )
).add_prefix("lst_f_")

albedo_stats = pd.DataFrame(
    zonal_stats(
        tracts_raster_crs, ALBEDO_TIF, stats=["mean", "median", "min", "max"]
    )
).add_prefix("albedo_")

# 4. Spatial join tree lat/longs to tracts
trees_df = pd.read_csv(TREES_CSV)
# Update "longitude" / "latitude" if your CSV uses "lon"/"lat" or "X"/"Y"
trees_gdf = gpd.GeoDataFrame(
    trees_df,
    geometry=gpd.points_from_xy(trees_df["longitude"], trees_df["latitude"]),
    crs="EPSG:4326",
).to_crs(raster_crs)

trees_in_tracts = gpd.sjoin(
    trees_gdf,
    tracts_raster_crs[["GEOID", "geometry"]],
    how="inner",
    predicate="within",
)
tree_counts = (
    trees_in_tracts.groupby("GEOID").size().rename("tree_count").reset_index()
)

# 5. Merge everything back together
merged = pd.concat(
    [tracts_raster_crs.reset_index(drop=True), temp_stats, albedo_stats], axis=1
)
merged = merged.merge(tree_counts, on="GEOID", how="left")
merged["tree_count"] = merged["tree_count"].fillna(0).astype(int)

# 6. Compute area in km² using UTM Zone 12N (meters) for Tempe, AZ
merged_utm = merged.to_crs("EPSG:32612")
merged["area_km2"] = merged_utm.geometry.area / 1e6
merged["trees_per_km2"] = merged["tree_count"] / merged["area_km2"]

# 7. Export GeoJSON (for mapping) and CSV (for modeling/EDA)
merged.to_crs("EPSG:4326").to_file("tempe_heat_master.geojson", driver="GeoJSON")
merged.drop(columns="geometry").to_csv("tempe_heat_master.csv", index=False)

print(f"Done! Saved {len(merged)} tracts.")
print(
    merged[[
        "GEOID",
        "lst_f_mean",
        "albedo_mean",
        "tree_count",
        "trees_per_km2",
    ]].head()
)