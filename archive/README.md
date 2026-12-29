# Archive

This directory stores exploratory notebooks, early prototype scripts, legacy presentations, and intermediate build assets that are no longer required to build, run, or reproduce the active project pipeline.

### Archived Drafts & Legacy Presentations
- **`slides_tempe_heat_final.qmd` / `.html`**: Preliminary presentation draft (superseded by `FINAL_Tempe_Heat_Equity_Slideshow.qmd` / `.html` which fully complies with the Data4Good 2026 100-point rubric and IAF framework).
- **`slides_tempe_heat_kids.qmd`**: Early draft presentation tailored for a 5th-grade audience.
- **`slides_tempe_heat_technical.qmd`**: Early technical presentation focusing solely on the data audit and OLS regressions.
- **`slides_tempe_heat_kids_files/`**: Reveal.js library assets from earlier root builds of the kids deck.
- **`slides_tempe_heat_technical_files/`**: Reveal.js library assets from earlier root builds of the technical deck.
- **`infographic_poster_pdf_files/`**: Mediabag build artifacts generated during typst/quarto PDF rendering.
- **`previews/`**: Historical HTML and PDF preview builds.
- **`slide_info.txt`**: Initial brainstorming notes and reference links from development.

### Exploratory Notebooks
- **`geoeda1.ipynb`**: Early exploratory analysis of the City of Tempe municipal tree inventory.
- **`geoeda2.ipynb`**: Secondary exploratory analysis joining census tracts and raster surface temperature stats.
- **`ols_trees_vs_albedo.ipynb`**: Prototype OLS regressions testing associations between tree counts, albedo, and LST (superseded by the flagship report notebook and `src/generate_visualizations.py`).
- **`to_csv.ipynb`**: Scratch notebook exploring rasterstats zonal statistics exports to CSV and GeoJSON.

### Early Prototype & Utility Scripts
- **`make_qr.py`**: One-off helper script to generate the GitHub repository QR code.
- **`to_single_tracts1.py`**: Initial prototype script for single-tract zonal statistics (superseded by `build_dataset.py` and `src/raster_utils.py`).
- **`planet_pull.py`**: Early STAC client prototype for querying Microsoft Planetary Computer (superseded by `src/ndvi_extractor.py` and `src/albedo_extractor.py`).
- **`create_flagship_notebook.py`**: Script used to programmatically generate the initial layout of `heat_equity_intervention_mapper.ipynb`.
