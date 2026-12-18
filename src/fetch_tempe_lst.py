import ee
import geopandas as gpd

# 1. Authenticate and initialize Earth Engine
# On first run, ee.Authenticate() opens a browser window to log in.
ee.Authenticate()
ee.Initialize(project="YOUR_GEE_PROJECT_ID")  # Replace with your GEE Cloud Project ID

# 2. Define Study Bounds: City of Tempe boundary & Maricopa County Census Tracts
tempe_boundary = (
    ee.FeatureCollection("TIGER/2018/Places")
    .filter(ee.Filter.eq("STATEFP", "04"))
    .filter(ee.Filter.eq("NAME", "Tempe"))
)

maricopa_tracts = (
    ee.FeatureCollection("TIGER/2020/TRACT")
    .filter(ee.Filter.eq("STATEFP", "04"))
    .filter(ee.Filter.eq("COUNTYFP", "013"))
    .filterBounds(tempe_boundary)
)

# 3. Cloud/Water Masking & LST + NDVI Calculation (Landsat 8 Collection 2 Level 2)
def prep_landsat8_c2(image: ee.Image) -> ee.Image:
    # Collection 2 QA_PIXEL bitmasks: Bit 3 = Cloud, Bit 4 = Cloud Shadow, Bit 7 = Water
    qa = image.select("QA_PIXEL")
    mask = (
        qa.bitwiseAnd(1 << 3).eq(0)
        .And(qa.bitwiseAnd(1 << 4).eq(0))
        .And(qa.bitwiseAnd(1 << 7).eq(0))
    )

    # ST_B10 is pre-calculated surface temperature; apply USGS scale/offset to Kelvin, then convert to °F
    lst_f = (
        image.select("ST_B10")
        .multiply(0.00341802)
        .add(149.0)
        .subtract(273.15)
        .multiply(9.0 / 5.0)
        .add(32.0)
        .rename("LST_F")
    )

    # Also compute NDVI from Surface Reflectance Bands 5 (NIR) and 4 (Red)
    sr_b5 = image.select("SR_B5").multiply(0.0000275).add(-0.2)
    sr_b4 = image.select("SR_B4").multiply(0.0000275).add(-0.2)
    ndvi = sr_b5.subtract(sr_b4).divide(sr_b5.add(sr_b4)).rename("NDVI")

    return image.addBands([lst_f, ndvi]).updateMask(mask)

# 4. Filter to Summer Months (June 1 - Aug 31) across 2024–2026 and take pixel-wise median
summer_composite = (
    ee.ImageCollection("LANDSAT/LC08/C02/T1_L2")
    .filterBounds(tempe_boundary)
    .filter(ee.Filter.calendarRange(2024, 2026, "year"))
    .filter(ee.Filter.dayOfYear(152, 243))
    .map(prep_landsat8_c2)
    .select(["LST_F", "NDVI"])
    .median()
)

# 5. Aggregate median LST_F and NDVI per Census Tract
tract_stats = summer_composite.reduceRegions(
    collection=maricopa_tracts,
    reducer=ee.Reducer.median(),
    scale=30,  # Landsat 30m native resolution
)

# 6. Pull directly into GeoPandas and clip cleanly to Tempe city limits
geojson_dict = tract_stats.getInfo()
tracts_gdf = gpd.GeoDataFrame.from_features(geojson_dict["features"], crs="EPSG:4326")

tempe_poly_dict = tempe_boundary.getInfo()
tempe_poly_gdf = gpd.GeoDataFrame.from_features(tempe_poly_dict["features"], crs="EPSG:4326")

# Keep only tracts intersecting Tempe and drop empty pixels
tempe_tracts_gdf = gpd.sjoin(tracts_gdf, tempe_poly_gdf[["geometry"]], predicate="intersects")
tempe_tracts_gdf = tempe_tracts_gdf.drop(columns=["index_right"]).drop_duplicates(subset=["GEOID"])

# 7. Save locally as GeoJSON
output_path = "tempe_tract_lst_2024_2026.geojson"
tempe_tracts_gdf.to_file(output_path, driver="GeoJSON")

print(f"Saved {len(tempe_tracts_gdf)} Tempe tracts to {output_path}")
print(tempe_tracts_gdf[["GEOID", "NAMELSAD", "LST_F", "NDVI"]].head())
