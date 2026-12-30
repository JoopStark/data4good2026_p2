import nbformat as nbf
from nbclient import NotebookClient

nb = nbf.v4.new_notebook()

cells = []

# Title & Executive Summary
cells.append(nbf.v4.new_markdown_cell("""# City of Tempe: Data Quality Audit + Heat Equity Intervention Mapper
### Supporting the Tempe Climate Action Plan & 2025 Residential Energy Equity Roadmap

---

### Executive Summary
1. **Scope & Municipal Alignment:** This project audits satellite and municipal geospatial data across Tempe to support the City's Climate Action Plan and the March 2025 Residential Energy Equity Roadmap.
2. **Top Priority Neighborhoods:** Tracts 67, 72, 19, 41, and 40 face Tempe's most severe combined heat burdens, characterized by summer surface temperatures exceeding 140°F, low vegetative canopy, and up to 35.7% senior populations.
3. **Targeted Municipal Interventions:** Rather than uniform tree planting, the data prescribes specific local tools: Residential Energy Equity subsidies (AC rebates and weatherization) in senior-heavy communities, cool pavement/roof coatings in dense asphalt corridors, and Tree Stewards right-of-way shade expansion in canopy-deficient residential streets.
"""))

# Setup
cells.append(nbf.v4.new_code_cell("""import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.api as sm
from IPython.display import Image, display
from rasterstats import zonal_stats
from src import config
from src.priority_index import compute_priority_index, generate_priority_outputs

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 1000)
"""))

# Section 1: Data Quality Audit
cells.append(nbf.v4.new_markdown_cell("""---
## 1. Data Quality Audit: Catching and Correcting the Zero-Nodata Artifact

### The Portfolio Credibility Moment
Before running spatial models, we conducted a rigorous audit of the tract-level raster extraction. In an earlier iteration of the pipeline, an unmasked Ordinary Least Squares (OLS) regression between Land Surface Temperature (LST) and Albedo yielded a suspicious:
- **R² = 0.96**
- **Albedo coefficient = +673.23** (meaning higher reflectivity physically leads to extreme heating!)

### Root Cause Analysis
The regional Census ACS GeoJSON contained 73 tracts spanning the broader Phoenix-Tempe border. When zonal statistics were computed against the Tempe GeoTIFFs without explicit nodata masking:
1. Outer tracts extending beyond the raster bounds were zero-padded by `rasterstats`.
2. Both `lst_f_mean` and `albedo_mean` were artificially scaled down by the exact proportion of each tract extending outside the raster boundary.
3. Peripheral tracts showed nonsensical summer temperatures of 0°F to 46°F, creating a spurious correlation purely driven by polygon border clipping.

### The Fix
1. Explicitly masked nodata values (`nodata=0.0` or metadata nodata) during zonal aggregation.
2. Filtered analysis strictly to the 41 tracts within Tempe municipal boundaries.
"""))

cells.append(nbf.v4.new_code_cell(r"""# 1. Demonstrate the Buggy Zonal Stats (Unmasked)
tracts = gpd.read_file(config.TRACTS_GEOJSON)
trees = gpd.read_file(config.TREES_GEOJSON).to_crs(tracts.crs)

tract_key = tracts[["OBJECTID", "geometry"]].rename(columns={"OBJECTID": "_tract_id"})
joined = gpd.sjoin(trees, tract_key, how="inner", predicate="within")
tree_counts = joined.groupby("_tract_id").size().rename("tree_count").reset_index().rename(columns={"_tract_id": "OBJECTID"})
tracts = tracts.merge(tree_counts, on="OBJECTID", how="left")
tracts["tree_count"] = tracts["tree_count"].fillna(0).astype(int)
tracts["area_km2"] = tracts.to_crs(config.PROJECTED_CRS).geometry.area / 1e6
tracts["trees_per_km2"] = tracts["tree_count"] / tracts["area_km2"]

res_temp_bug = zonal_stats(tracts.to_crs(config.PROJECTED_CRS), str(config.TEMP_TIF), stats=["mean"])
res_alb_bug = zonal_stats(tracts.to_crs(config.PROJECTED_CRS), str(config.ALBEDO_TIF), stats=["mean"])

df_bug = tracts[["OBJECTID", "trees_per_km2"]].copy()
df_bug["lst_f_mean"] = [r["mean"] for r in res_temp_bug]
df_bug["albedo_mean"] = [r["mean"] for r in res_alb_bug]
df_bug_clean = df_bug.dropna()

X_bug = sm.add_constant(df_bug_clean[["trees_per_km2", "albedo_mean"]])
model_bug = sm.OLS(df_bug_clean["lst_f_mean"], X_bug).fit()

print("=== BUGGY OLS (Unmasked Nodata) ===")
print(f"R-squared: {model_bug.rsquared:.4f}")
print(model_bug.params)

# 2. Cleaned Dataset (Masked Nodata & Tempe Tracts)
clean_df = pd.read_csv(config.DATASET_CSV)
tempe_clean = clean_df[clean_df["in_tempe_city"] == True].copy()

X_clean = sm.add_constant(tempe_clean[["trees_per_km2", "albedo_mean"]])
model_clean = sm.OLS(tempe_clean["lst_f_mean"], X_clean).fit()

print("\n=== CLEANED OLS (Masked Nodata & Tempe Tracts) ===")
print(f"R-squared: {model_clean.rsquared:.4f}")
print(model_clean.params)
"""))

cells.append(nbf.v4.new_code_cell("""# Visualizing the Before vs. After Data Cleaning Moment
display(Image(filename="output/data_cleaning_audit_comparison.png"))
"""))

# Section 2: Diagnosing What Drives Heat
cells.append(nbf.v4.new_markdown_cell("""---
## 2. Diagnosing What Drives Heat in Tempe: Street Trees vs. Total Canopy vs. Albedo

Tempe's urban landscape comprises public street trees, private yards, commercial asphalt, and university campus greens. We evaluate three distinct surface metrics against cleaned summer daytime LST:
1. **`trees_per_km2`**: City-logged public right-of-way trees (Tempe 2021 tree inventory).
2. **`ndvi_mean`**: Satellite-measured greenness (Landsat Collection 2 NIR/Red bands), capturing all vegetation.
3. **`albedo_mean`**: Surface reflectivity (Landsat broadband shortwave albedo).

### Key Finding
- **Public tree inventory alone underpredicts cooling (r = -0.12):** Right-of-way tree points only capture municipal street plantings, omitting residential backyards, golf courses, and ASU green spaces.
- **Satellite NDVI reveals stronger cooling (r = -0.22, multivariate slope = -14.8°F/NDVI):** A 0.1 increase in tract-wide NDVI is associated with an estimated ~1.5°F reduction in surface temperature.
"""))

cells.append(nbf.v4.new_code_cell(r"""# Multivariate Regression: Heat Drivers
print("--- Pearson Correlation Matrix against Daytime LST (°F) ---")
corr = tempe_clean[["lst_f_mean", "trees_per_km2", "ndvi_mean", "albedo_mean"]].corr()["lst_f_mean"]
print(corr)

X_all = sm.add_constant(tempe_clean[["trees_per_km2", "ndvi_mean", "albedo_mean"]])
model_multivar = sm.OLS(tempe_clean["lst_f_mean"], X_all).fit()
print("\n" + "="*40 + " MULTIVARIATE REGRESSION " + "="*40)
print(model_multivar.summary())
"""))

cells.append(nbf.v4.new_code_cell("""# Visualizing the 3 Heat Predictors
display(Image(filename="output/heat_drivers_comparison.png"))
"""))

# Section 3: Heat Vulnerability & Priority Index
cells.append(nbf.v4.new_markdown_cell("""---
## 3. Heat Vulnerability & Priority Index

Rather than assessing heat exposure in isolation, municipal climate equity requires pairing thermal metrics with socioeconomic vulnerability. We integrate the senior demographic (residents age 65+) who face heightened physiological vulnerability during extended extreme heat events.

### Methodology
Each indicator is min-max normalized across Tempe tracts to [0, 1]:
- `LST_norm = (LST - min) / (max - min)` [Thermal exposure]
- `Albedo_inv_norm = 1.0 - (Albedo - min) / (max - min)` [Heat retention / dark surfaces]
- `NDVI_inv_norm = 1.0 - (NDVI - min) / (max - min)` [Vegetation deficit]
- `VulnAge65_norm = (Pct_65+ - min) / (max - min)` [Demographic vulnerability]

### Composite Formula (0 to 100 Scale):
`Priority = (0.35 * LST_norm + 0.20 * Albedo_inv_norm + 0.25 * NDVI_inv_norm + 0.20 * VulnAge65_norm) * 100`
"""))

cells.append(nbf.v4.new_code_cell("""# Compute Heat Equity Priority Index across Tempe tracts
priority_df = generate_priority_outputs()
priority_df[["priority_rank", "OBJECTID", "priority_score", "lst_f_mean", "albedo_mean", "ndvi_mean", "pct_65_plus"]].head(10)
"""))

# Section 4: Tailored Interventions
cells.append(nbf.v4.new_markdown_cell("""---
## 4. Matching Each Priority Tract to the Right Municipal Intervention

Instead of recommending uniform tree planting across every neighborhood, our framework classifies each tract according to its specific physical and demographic constraint profile, directly aligning with Tempe's municipal policy tools:

| Tract Profile | Municipal Strategy | Policy Tool / Program |
| :--- | :--- | :--- |
| **High LST + High Senior Population (Age 65+)** | Residential Energy Equity & Cooling Access | Tempe Residential Energy Equity Roadmap (HVAC rebates, weatherization, utility bill relief, shade structures) |
| **High LST + Very Low Albedo + Dense Asphalt** | Cool Roofs & Reflective Pavements | Commercial & industrial cool roof mandates, cool pavement sealants along high-traffic corridors |
| **High LST + Low Vegetation/NDVI + Moderate Albedo** | Right-of-Way Shade & Tree Planting | Tempe Tree Stewards / Green Team urban canopy expansion along pedestrian routes |
| **High LST + Low Albedo + Low Vegetation** | Integrated Cool Corridor | Combined cool pavement coatings + right-of-way street trees |
"""))

cells.append(nbf.v4.new_code_cell("""# 3-Panel Map: Daytime LST, Satellite NDVI, and Heat Equity Priority Ranks
display(Image(filename="output/tempe_heat_equity_3panel_map.png"))
"""))

cells.append(nbf.v4.new_code_cell("""# Top 10 Targeted Priority Tracts in Tempe
top10_table = pd.read_csv(config.PRIORITY_CSV).head(10)

cols_display = [
    "priority_rank",
    "OBJECTID",
    "priority_score",
    "recommended_intervention",
    "lst_f_mean",
    "ndvi_mean",
    "albedo_mean",
    "pct_65_plus",
    "trees_per_km2",
    "action_rationale",
]

top10_view = top10_table[cols_display].copy()
top10_view.columns = [
    "Rank",
    "Tract ID",
    "Score",
    "Recommended Intervention",
    "LST (°F)",
    "NDVI",
    "Albedo",
    "Age 65+ (%)",
    "Trees/km²",
    "Action Rationale",
]

top10_view
"""))

# Section 5: City Planner Export
cells.append(nbf.v4.new_markdown_cell("""---
## 5. Decision-Support Deliverables for City Planners

The complete ranked dataset is exported to `output/tempe_priority_tracts.csv` and `output/tempe_priority_tracts.geojson`. City sustainability coordinators, GIS analysts, and community health planners can directly load this table into Excel, ArcGIS, or QGIS.

### Strategic Recommendations:
1. **Immediate Energy Equity Deployment (Tract 67 & 66):** Tract 67 ranks #1 overall due to 139.5°F surface heat and 35.7% senior residents. Prioritize immediate outreach for Tempe's Residential Energy Equity Roadmap programs (weatherization and emergency cooling relief).
2. **Cool Pavement Pilots (Tract 72 & 19):** Tract 72 recorded the highest surface temperature in Tempe (143.6°F) and low albedo (0.183). Target reflective pavement sealants on expansive parking lots and collector roadways.
3. **Targeted Shade Corridor (Tract 41 & 40):** Combine sidewalk shade trees and bus stop shade shelters along arterial corridors where pedestrian activity intersects extreme thermal exposure.
"""))

nb.cells = cells

# Save notebook
with open("heat_equity_intervention_mapper.ipynb", "w") as f:
    nbf.write(nb, f)

print("Created heat_equity_intervention_mapper.ipynb. Now executing with nbclient...")

# Execute notebook so outputs are pre-rendered
client = NotebookClient(nb, timeout=600, kernel_name="python3")
client.execute()

with open("heat_equity_intervention_mapper.ipynb", "w") as f:
    nbf.write(nb, f)

print("Successfully executed and saved heat_equity_intervention_mapper.ipynb with pre-rendered outputs!")
