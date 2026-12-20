from pathlib import Path
import geopandas as gpd
import pandas as pd
import rasterio
from rasterstats import zonal_stats


def get_raster_crs(tif_path: Path):
    """Return the CRS of a GeoTIFF file."""
    with rasterio.open(tif_path) as src:
        return src.crs


def compute_zonal_stats(
    polygons_gdf: gpd.GeoDataFrame,
    tif_path: Path,
    prefix: str,
    stats: list[str] | None = None,
    nodata: float | None = None,
) -> pd.DataFrame:
    """
    Compute zonal statistics for polygon boundaries against a GeoTIFF.
    Automatically reprojects polygons to match the raster CRS before running.
    Ensures nodata is handled properly so unmeasured edge pixels or zero-padding
    do not distort zonal means.
    """
    if stats is None:
        stats = ["mean", "median", "min", "max"]

    with rasterio.open(tif_path) as src:
        raster_crs = src.crs
        raster_nodata = src.nodata

    # If raster metadata has no nodata tag, default to 0.0 to prevent zero-padding artifacts
    if nodata is not None:
        effective_nodata = nodata
    elif raster_nodata is not None:
        effective_nodata = raster_nodata
    else:
        effective_nodata = 0.0

    aligned = polygons_gdf.to_crs(raster_crs)

    zs = zonal_stats(aligned, str(tif_path), stats=stats, nodata=effective_nodata)
    return pd.DataFrame(zs).add_prefix(f"{prefix}_")