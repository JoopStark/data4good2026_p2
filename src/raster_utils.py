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
) -> pd.DataFrame:
    """
    Compute zonal statistics for polygon boundaries against a GeoTIFF.
    Automatically reprojects polygons to match the raster CRS before running.
    """
    if stats is None:
        stats = ["mean", "median", "min", "max"]

    raster_crs = get_raster_crs(tif_path)
    aligned = polygons_gdf.to_crs(raster_crs)

    zs = zonal_stats(aligned, str(tif_path), stats=stats)
    return pd.DataFrame(zs).add_prefix(f"{prefix}_")