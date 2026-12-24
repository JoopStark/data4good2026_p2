# Archive

This directory stores exploratory notebooks, early prototype scripts, and legacy build assets that are no longer required to build, run, or reproduce the active project pipeline.

### Exploratory Notebooks
- **`geoeda1.ipynb`**: Early exploratory analysis of the City of Tempe municipal tree inventory.
- **`geoeda2.ipynb`**: Secondary exploratory analysis joining census tracts and raster surface temperature stats.
- **`ols_trees_vs_albedo.ipynb`**: Prototype OLS regressions testing associations between tree counts, albedo, and LST (superseded by the flagship report notebook and `src/generate_visualizations.py`).
- **`to_csv.ipynb`**: Scratch notebook exploring rasterstats zonal statistics exports to CSV and GeoJSON.

### Early Prototype Scripts
- **`to_single_tracts1.py`**: Initial prototype script for single-tract zonal statistics (superseded by `build_dataset.py` and `src/raster_utils.py`).
- **`planet_pull.py`**: Early STAC client prototype for querying Microsoft Planetary Computer (superseded by `src/ndvi_extractor.py` and `src/albedo_extractor.py`).
- **`create_flagship_notebook.py`**: Script used to programmatically generate the initial layout of `heat_equity_intervention_mapper.ipynb`.

### Legacy Presentation Assets
- **`slides_tempe_heat_kids_files/`**: Reveal.js library assets from earlier root directory builds of the kids presentation.
- **`slides_tempe_heat_technical_files/`**: Reveal.js library assets from earlier root directory builds of the technical presentation.
