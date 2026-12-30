import planetary_computer
import pystac_client
import rioxarray

# 1. Connect anonymously to Microsoft Planetary Computer
catalog = pystac_client.Client.open(
    "https://planetarycomputer.microsoft.com/api/stac/v1",
    modifier=planetary_computer.sign_inplace,
)

# 2. Tempe, AZ bounding box [min_lon, min_lat, max_lon, max_lat]
tempe_bbox = [-111.979, 33.319, -111.877, 33.462]

# 3. Search Landsat 8/9 Collection 2 Level-2 summer scenes (< 10% clouds)
search = catalog.search(
    collections=["landsat-c2-l2"],
    bbox=tempe_bbox,
    datetime="2025-06-01/2026-08-31",
    query={"eo:cloud_cover": {"lt": 10}, "platform": {"in": ["landsat-8", "landsat-9"]}},
)

items = list(search.item_collection())
item = sorted(items, key=lambda i: i.properties["eo:cloud_cover"])[0]
print(f"Downloading scene: {item.id} ({item.properties['eo:cloud_cover']}% clouds)")

# 4. Read the thermal band (lwir11 = ST_B10), convert Kelvin -> Fahrenheit, clip, and save
lst_raw = rioxarray.open_rasterio(item.assets["lwir11"].href, masked=True).squeeze()
lst_f = ((lst_raw * 0.00341802 + 149.0) - 273.15) * 9.0 / 5.0 + 32.0

lst_clipped = lst_f.rio.clip_box(*tempe_bbox, crs="EPSG:4326")
lst_clipped.rio.to_raster("tempe_lst_f.tif")
print("Saved tempe_lst_f.tif to your current folder!")
