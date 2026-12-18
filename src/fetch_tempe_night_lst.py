import earthaccess
import rioxarray
from pathlib import Path

# 1. Log in (prompts for Earthdata username/password once, or caches in ~/.netrc)
earthaccess.login(strategy="interactive", persist=True)

# 2. Search ECOSTRESS Collection 2 Tiled LST (ECO_L2T_LSTE) over Tempe
# Bounding box: (min_lon, min_lat, max_lon, max_lat)
tempe_bbox = (-111.979, 33.319, -111.877, 33.462)

results = earthaccess.search_data(
    short_name="ECO_L2T_LSTE",
    bounding_box=tempe_bbox,
    temporal=("2025-06-01", "2026-08-31"),
    count=20,
)

print(f"Found {len(results)} ECOSTRESS scenes over Tempe")

# 3. Inspect overpass times (UTC -> subtract 7 hrs for Phoenix MST!)
# Aim for 09:00–12:00 UTC (~2:00–5:00 AM MST) for nighttime lows,
# or 21:00–23:00 UTC (~2:00–4:00 PM MST) for peak afternoon heat.
for i, gran in enumerate(results[:10]):
    t = gran["umm"]["TemporalExtent"]["RangeDateTime"]["BeginningDateTime"]
    print(f"[{i}] {t} | {gran['meta']['native-id']}")

# 4. Download your chosen scene(s) into data/tif/
out_dir = Path("data/tif/ecostress")
out_dir.mkdir(parents=True, exist_ok=True)
files = earthaccess.download(results[:1], local_path=str(out_dir))
print("Downloaded:", files)
