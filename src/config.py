from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
TIF_DIR = DATA_DIR / "tif"
OUTPUT_DIR = BASE_DIR / "output"

# Inputs
ALBEDO_TIF = TIF_DIR / "tempe_albedo.tif"
TEMP_TIF = TIF_DIR / "tempe_temp.tif"
NDVI_TIF = TIF_DIR / "tempe_ndvi.tif"
TRACTS_GEOJSON = DATA_DIR / "Age_and_Sex_-_ACS_2017-2021_-_Tempe_Tracts.geojson"
SURVEY_GEOJSON = DATA_DIR / "City_of_Tempe_2022_Community_Survey_Data.geojson"
TREES_GEOJSON = DATA_DIR / "temp_tree2021.geojson"

# Outputs
DATASET_GEOJSON = OUTPUT_DIR / "tempe_heat_dataset.geojson"
DATASET_CSV = OUTPUT_DIR / "tempe_heat_dataset.csv"
PRIORITY_CSV = OUTPUT_DIR / "tempe_priority_tracts.csv"
PRIORITY_GEOJSON = OUTPUT_DIR / "tempe_priority_tracts.geojson"

# Projections
# UTM Zone 12N (meters) for accurate area/density calculations in Tempe, AZ
PROJECTED_CRS = "EPSG:32612"
WEB_CRS = "EPSG:4326"
