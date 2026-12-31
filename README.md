# City of Tempe: Data Quality Audit + Heat Equity Intervention Mapper

> **Supporting Tempe's Climate Action Plan & March 2025 Residential Energy Equity Roadmap**

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Jupyter Notebook](https://img.shields.io/badge/Jupyter-Notebook-orange.svg)](heat_equity_intervention_mapper.ipynb)

---

### Executive Summary
1. **Scope & Municipal Alignment:** This project audits satellite remote sensing and municipal geospatial data across Tempe to support the City's Climate Action Plan and the March 2025 Residential Energy Equity Roadmap.
2. **Top Priority Neighborhoods:** Tracts 67, 72, 19, 41, and 40 face Tempe's most severe combined heat burdens, characterized by summer surface temperatures exceeding 140°F, low vegetative canopy, and up to 35.7% senior populations.
3. **Targeted Municipal Interventions:** Rather than uniform tree planting, the data prescribes specific local tools: Residential Energy Equity subsidies (AC rebates and weatherization) in senior-heavy communities, cool pavement/roof coatings in dense asphalt corridors, and Tree Stewards right-of-way shade expansion in canopy-deficient residential streets.

---

## 1. The Data Quality Audit (Portfolio Credibility Moment)

Before conducting any policy prioritization or spatial modeling, a rigorous data quality audit was conducted on the raster-to-vector extraction pipeline. 

### The Catch: A Spurious Correlation (R² = 0.96)
An initial unmasked Ordinary Least Squares (OLS) regression between summer Land Surface Temperature (LST) and surface reflectivity (Albedo) produced a textbook data artifact:
- **Spurious Model:** `LST = 3.97 + 0.0048 * trees_per_km2 + 673.23 * albedo_mean` (R² = 0.96)
- **Physical Impossibility:** The model suggested that higher surface reflectivity caused a massive increase in heat (+673.2°F per unit albedo), and the baseline desert summer temperature was just 3.97°F.

### Root Cause Analysis
The regional ACS Census layer contained 73 tracts spanning Maricopa County borders. When `rasterstats.zonal_stats` executed without explicit nodata masking against the Tempe GeoTIFF:
1. Outer polygon areas extending outside the raster bounding box were automatically zero-padded.
2. Because `nodata` was not defined in the raster header, those zero pixels were averaged into each polygon's mean.
3. Tracts on the periphery had their temperature and albedo artificially scaled down by the exact same proportion of area outside the scene, dropping computed temperatures to 0°F – 46°F and creating a near-perfect collinear artifact.

### The Correction
1. Enforced explicit nodata masking (`nodata = 0.0` or metadata nodata) across all zonal statistics extractions.
2. Filtered the analysis strictly to the 41 census tracts inside Tempe municipal boundaries.
3. Corrected OLS results in realistic summer daytime surface temperatures (128°F – 144°F) and physically consistent negative cooling relationships for vegetation and reflectivity.

![Data Quality Audit](output/data_cleaning_audit_comparison.png)

---

## 2. Diagnosing What Drives Heat in Tempe

Tempe's urban landscape features a mosaic of public street trees, private residential yards, commercial parking corridors, and university campus spaces. We evaluated three distinct physical predictors against cleaned daytime surface temperature:
1. **`trees_per_km2`**: City-logged public right-of-way trees (Tempe 2021 municipal tree inventory).
2. **`ndvi_mean`**: Satellite-measured greenness (Landsat Collection 2 NIR & Red bands, 30m resolution), capturing all vegetative canopy.
3. **`albedo_mean`**: Broadband shortwave surface reflectivity (Landsat optical bands, Liang 2001 algorithm).

![Heat Drivers Comparison](output/heat_drivers_comparison.png)

### Key Empirical Finding: Public Trees vs. Total Satellite Canopy
- **City Tree Inventory Underpredicts Cooling (r = -0.12):** Municipal tree points only record trees planted in city-managed rights-of-way and public easements. They miss backyards, private apartment complexes, golf courses, and ASU campus vegetation.
- **Satellite NDVI Reveals Stronger Cooling Signal (r = -0.22, multivariate slope = -14.8°F / NDVI):** Total vegetative greenness exhibits nearly double the linear cooling association compared to the municipal tree inventory alone. An increase of 0.1 in tract-wide NDVI is associated with an estimated ~1.5°F decrease in summer daytime surface temperature.

---

## 3. Heat Vulnerability & Priority Index

Evaluating extreme heat purely through physical exposure risks exacerbating urban inequities. In desert cities, vulnerability is shaped by physiological susceptibility and socioeconomic resources. We integrated the senior demographic (residents age 65+ from Census ACS) who face disproportionate heat-related mortality and morbidity during extended heat waves.

### Multi-Criteria Scoring Methodology
All indicators are min-max normalized across Tempe tracts to [0, 1]:
- `LST_norm = (LST - min) / (max - min)` — Thermal heat exposure
- `Albedo_inv_norm = 1.0 - (Albedo - min) / (max - min)` — Heat retention / dark impervious surfaces
- `NDVI_inv_norm = 1.0 - (NDVI - min) / (max - min)` — Vegetative canopy deficit
- `VulnAge65_norm = (Pct_65+ - min) / (max - min)` — Physiological vulnerability

### Composite Priority Formula (0 to 100 Scale):
`Priority_Score = (0.35 * LST_norm + 0.20 * Albedo_inv_norm + 0.25 * NDVI_inv_norm + 0.20 * VulnAge65_norm) * 100`

![3-Panel Priority Map](output/tempe_heat_equity_3panel_map.png)

---

## 4. Prescriptive Municipal Intervention Decision Matrix

Instead of a generic "plant more trees everywhere" recommendation, each priority tract is matched to specific municipal tools that reflect its physical surface characteristics and demographic profile:

| Rank | Census Tract | Priority Score | Mean LST | Mean NDVI | Mean Albedo | Seniors (65+) | Prescribed Municipal Strategy |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **1** | Tract 67 | **74.2** | 139.5°F | 0.152 | 0.187 | 35.7% | **Residential Energy Equity & Cooling Access** |
| **2** | Tract 72 | **70.6** | 143.6°F | 0.095 | 0.183 | 0.0% | **Integrated Cool Corridor** |
| **3** | Tract 19 | **67.4** | 140.9°F | 0.166 | 0.179 | 16.6% | **Integrated Cool Corridor** |
| **4** | Tract 41 | **65.9** | 140.4°F | 0.157 | 0.185 | 17.5% | **Integrated Cool Corridor** |
| **5** | Tract 40 | **64.7** | 140.0°F | 0.157 | 0.183 | 16.1% | **Integrated Cool Corridor** |
| **6** | Tract 66 | **61.0** | 140.4°F | 0.166 | 0.204 | 19.0% | **Residential Energy Equity & Cooling Access** |
| **7** | Tract 68 | **60.5** | 140.4°F | 0.165 | 0.189 | 11.2% | **Integrated Cool Corridor** |
| **8** | Tract 14 | **60.0** | 140.4°F | 0.158 | 0.182 | 5.6% | **Integrated Cool Corridor** |
| **9** | Tract 65 | **59.9** | 140.5°F | 0.188 | 0.181 | 10.0% | **Cool Roofs & Reflective Pavements** |
| **10** | Tract 26 | **59.5** | 140.4°F | 0.144 | 0.198 | 9.6% | **Integrated Cool Corridor** |

### Policy Tool Alignment:
- **Residential Energy Equity & Cooling Access (e.g., Tract 67 & 66):** Communities with extreme heat exposure and high senior populations (up to 35.7% age 65+). Immediate priority for weatherization assistance, HVAC rebate programs, emergency cooling relief, and residential shade subsidies under the March 2025 Residential Energy Equity Roadmap.
- **Cool Roofs & Reflective Pavements (e.g., Tract 65):** Dense industrial/commercial zones with low albedo (high solar absorption) and extensive roof/parking lot footprints where street trees cannot easily be planted.
- **Integrated Cool Corridors (e.g., Tract 72, 19, 41):** Arterial corridors with extreme surface temperatures (up to 143.6°F) and severe canopy deficits. Combines high-albedo seal-coat pavement treatments with continuous pedestrian right-of-way shade trees.
- **Right-of-Way Shade & Tree Stewards:** Targeted native tree planting along residential sidewalks and neighborhood bus routes through Tempe Tree Stewards and community volunteer forestry.

---

## 5. Final Decision-Support Deliverables

The final submission deliverables directly meet all criteria of the Data4Good 2026 100-point rubric and the INFORMS Analytics Framework (IAF):
- **[`FINAL_Tempe_Heat_Equity_10min_Slideshow.html`](FINAL_Tempe_Heat_Equity_10min_Slideshow.html):** Dedicated 12-slide, 10-minute abridged executive presentation with integrated slide-by-slide speaker notes, pacing milestones (0:00–10:00), IAF domains I–VII crosswalk, data cleaning audit, empirical findings, Sonoran botanical interventions, and RAMP AI leadership.
- **[`FINAL_Tempe_Heat_Equity_10min_Slideshow.qmd`](FINAL_Tempe_Heat_Equity_10min_Slideshow.qmd):** Quarto source file for the 10-minute abridged slideshow.
- **[`FINAL_Tempe_Heat_Equity_Slideshow.html`](FINAL_Tempe_Heat_Equity_Slideshow.html):** Comprehensive 41-slide interactive Reveal.js master presentation covering all 7 IAF domains, City of Tempe strategic alignment (Goal 4.23), empirical findings (NDVI vs. street trees), data cleaning audit, Sonoran botanical interventions, RAMP AI leadership, key take-aways, and team learning reflections.
- **[`FINAL_Tempe_Heat_Equity_Slideshow.qmd`](FINAL_Tempe_Heat_Equity_Slideshow.qmd):** Quarto source file for the comprehensive slideshow master.
- **[`FINAL_Tempe_Heat_Equity_Infographic.html`](FINAL_Tempe_Heat_Equity_Infographic.html):** Self-contained, responsive research infographic poster with full rubric crosswalk, interactive maps, and plant palettes.
- **[`FINAL_Tempe_Heat_Equity_Infographic.pdf`](FINAL_Tempe_Heat_Equity_Infographic.pdf):** High-resolution, publication-ready PDF poster formatted for conference printing.
- **[`FINAL_Tempe_Heat_Equity_Infographic.qmd`](FINAL_Tempe_Heat_Equity_Infographic.qmd):** Quarto source file for the infographic poster.
- **[`output/tempe_priority_tracts.csv`](output/tempe_priority_tracts.csv):** Ranked tabular file with priority scores, ranks, physical attributes, demographic metrics, and actionable policy rationales.
- **[`output/tempe_priority_tracts.geojson`](output/tempe_priority_tracts.geojson):** Geospatial layer ready for ArcGIS Online, QGIS, or the City of Tempe GIS portal.
- **[`heat_equity_intervention_mapper.ipynb`](heat_equity_intervention_mapper.ipynb):** Comprehensive, fully-executed report notebook containing all statistical analyses, before/after regressions, and high-resolution maps.

---

## 6. Repository Structure

```
data4good2026_2p/
├── FINAL_Tempe_Heat_Equity_10min_Slideshow.html # Standalone 10-minute abridged presentation (with speaker notes)
├── FINAL_Tempe_Heat_Equity_10min_Slideshow.qmd  # Quarto source for 10-minute presentation
├── FINAL_Tempe_Heat_Equity_Slideshow.html       # Standalone 41-slide master presentation
├── FINAL_Tempe_Heat_Equity_Slideshow.qmd        # Quarto source for master presentation
├── FINAL_Tempe_Heat_Equity_Infographic.html     # Standalone interactive final infographic poster
├── FINAL_Tempe_Heat_Equity_Infographic.pdf      # Publication-ready PDF final poster
├── FINAL_Tempe_Heat_Equity_Infographic.qmd      # Quarto source for final poster
├── FINAL_Tempe_Heat_Equity_Infographic.typ      # Typst source for final poster
├── heat_equity_intervention_mapper.ipynb        # Flagship report notebook with pre-rendered results
├── plot_ecostress_vs_trees.ipynb                # Multi-sensor diurnal ECOSTRESS validation notebook
├── build_dataset.py                             # Master dataset extraction & zonal stats pipeline
├── slides_style.css                             # Stylesheet for Reveal.js presentations
├── poster_style.css                             # Stylesheet for infographic poster
├── requirements.txt                             # Project dependencies
├── README.md                                    # Portfolio narrative & documentation
├── images/                                   # Curated botanical photos & QR assets
├── data/
│   ├── Age_and_Sex_-_ACS_2017-2021_-_Tempe_Tracts.geojson  # Census ACS demographics
│   ├── City_of_Tempe_2022_Community_Survey_Data.geojson    # Resident satisfaction survey
│   ├── temp_tree2021.geojson                               # City of Tempe tree inventory
│   └── tif/
│       ├── tempe_temp.tif                    # Landsat 30m summer daytime LST (°F)
│       ├── tempe_albedo.tif                  # Landsat broadband shortwave surface albedo
│       └── tempe_ndvi.tif                    # Landsat 30m satellite NDVI vegetation index
├── output/
│   ├── tempe_priority_tracts.csv             # Ranked planning decision table
│   ├── tempe_priority_tracts.geojson         # Ranked priority tracts GIS layer
│   ├── tempe_heat_dataset.csv                # Cleaned master dataset CSV
│   ├── tempe_heat_dataset.geojson            # Cleaned master dataset GeoJSON
│   ├── tempe_heat_equity_3panel_map.png      # 3-Panel publication map
│   ├── heat_drivers_comparison.png           # Physical predictors vs LST scatter plots
│   └── data_cleaning_audit_comparison.png    # Before vs After nodata bug correction
├── archive/                                  # Archived exploratory drafts, legacy scripts & notes
└── src/
    ├── config.py                             # Central path configuration & CRS standards
    ├── ndvi_extractor.py                     # Planetary Computer Landsat NDVI extractor
    ├── albedo_extractor.py                   # Landsat shortwave albedo extractor
    ├── priority_index.py                     # Heat Vulnerability Index & Policy Classifier
    ├── raster_utils.py                       # Nodata-aware zonal stats functions
    ├── vector_utils.py                       # Spatial join, demographic, & geometry tools
    └── generate_visualizations.py            # Matplotlib figure generation suite
```

---

## 7. How to Reproduce

### 1. Environment Setup
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Extract Satellite NDVI & Build Clean Master Dataset
```bash
# Pull Landsat NIR & Red bands from Planetary Computer and build NDVI GeoTIFF
python3 -m src.ndvi_extractor

# Run the nodata-corrected spatial join & zonal statistics pipeline
python3 build_dataset.py
```

### 3. Compute Priority Index & Generate Policy Classifications
```bash
# Generate output/tempe_priority_tracts.csv and .geojson
python3 -m src.priority_index
```

### 4. Generate Visualizations & Run Flagship Notebook
```bash
# Generate high-resolution figures
python3 -m src.generate_visualizations

# Open the flagship notebook
jupyter notebook heat_equity_intervention_mapper.ipynb
```

### 5. Render Final Quarto Deliverables
```bash
# Render the 10-minute abridged slideshow (Reveal.js)
quarto render FINAL_Tempe_Heat_Equity_10min_Slideshow.qmd

# Render the comprehensive 41-slide master slideshow (Reveal.js)
quarto render FINAL_Tempe_Heat_Equity_Slideshow.qmd

# Render the final infographic poster (HTML)
quarto render FINAL_Tempe_Heat_Equity_Infographic.qmd
```

---

## Author & Citation
Built for the **Data4Good 2026** initiative in partnership with municipal urban heat resilience frameworks in Tempe, Arizona.
