import planetary_computer
import pystac_client
import rioxarray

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

item = sorted(search.item_collection(), key=lambda i: i.properties["eo:cloud_cover"])[0]


# Helper to read, clip, and scale optical bands (USGS C2 L2 reflectance formula)
def read_sr(asset_name):
  da = rioxarray.open_rasterio(item.assets[asset_name].href, masked=True).squeeze()
  da = da.rio.clip_box(*tempe_bbox, crs="EPSG:4326")
  return (da * 0.0000275) - 0.2


blue = read_sr("blue")  # Band 2
red = read_sr("red")  # Band 4
nir = read_sr("nir08")  # Band 5
swir1 = read_sr("swir16")  # Band 6
swir2 = read_sr("swir22")  # Band 7

# Liang (2001) narrowband-to-broadband shortwave albedo conversion
albedo = (
    0.356 * blue
    + 0.130 * red
    + 0.373 * nir
    + 0.085 * swir1
    + 0.072 * swir2
    - 0.0018
).clip(0.0, 1.0)

albedo.rio.to_raster("tempe_albedo.tif")
print("Saved tempe_albedo.tif")
