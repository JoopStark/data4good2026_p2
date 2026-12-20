from pathlib import Path
import numpy as np
import planetary_computer
import pystac_client
import rioxarray
from src import config


def extract_tempe_ndvi(output_path: Path = config.DATA_DIR / "tif" / "tempe_ndvi.tif"):
    """
    Extract NDVI ((NIR - Red) / (NIR + Red)) from the clearest summer Landsat scene
    over Tempe via Microsoft Planetary Computer STAC API.
    Aligns with tempe_temp.tif and tempe_albedo.tif.
    """
    catalog = pystac_client.Client.open(
        "https://planetarycomputer.microsoft.com/api/stac/v1",
        modifier=planetary_computer.sign_inplace,
    )

    tempe_bbox = [-111.979, 33.319, -111.877, 33.462]

    search = catalog.search(
        collections=["landsat-c2-l2"],
        bbox=tempe_bbox,
        datetime="2025-06-01/2026-08-31",
        query={"eo:cloud_cover": {"lt": 10}, "platform": {"in": ["landsat-8", "landsat-9"]}},
    )

    items = sorted(search.item_collection(), key=lambda i: i.properties["eo:cloud_cover"])
    if not items:
        raise RuntimeError("No cloud-free Landsat scenes found for Tempe.")

    item = items[0]
    print(f"Using Landsat scene: {item.id} ({item.datetime}) with {item.properties['eo:cloud_cover']}% cloud cover")

    def read_sr(asset_name: str):
        da = rioxarray.open_rasterio(item.assets[asset_name].href, masked=True).squeeze()
        da = da.rio.clip_box(*tempe_bbox, crs="EPSG:4326")
        return (da * 0.0000275) - 0.2

    red = read_sr("red").clip(0.0001, 1.0)
    nir = read_sr("nir08").clip(0.0001, 1.0)

    # NDVI formula: (NIR - Red) / (NIR + Red)
    denom = nir + red
    ndvi = ((nir - red) / denom).clip(-1.0, 1.0)
    ndvi = ndvi.rio.write_nodata(-9999.0, inplace=True)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    ndvi.rio.to_raster(output_path)
    print(f"Saved NDVI raster to: {output_path}")
    return output_path


if __name__ == "__main__":
    extract_tempe_ndvi()
