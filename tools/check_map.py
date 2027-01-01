"""Картата на областта отваря ли се и има ли номера на къщи. check_map.py карта.pmtiles адреси.db"""
import gzip, math, sqlite3, sys
import mapbox_vector_tile
from pmtiles.reader import MmapSource, Reader

db = sqlite3.connect(sys.argv[2])
# улицата с най-много номера е сигурно място за проверка
lat, lon, n = db.execute("SELECT s.lat,s.lon,count(*) c FROM house h JOIN street s ON s.id=h.street_id WHERE s.plz!='' GROUP BY s.id ORDER BY c DESC LIMIT 1").fetchone()
with open(sys.argv[1], "rb") as f:
    r = Reader(MmapSource(f))
    h = r.header()
    z = h["max_zoom"]
    k, a = 2**z, math.radians(lat)
    x, y = int((lon + 180) / 360 * k), int((1 - math.asinh(math.tan(a)) / math.pi) / 2 * k)
    nums = 0
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            raw = r.get(z, x + dx, y + dy)
            if raw:
                t = mapbox_vector_tile.decode(gzip.decompress(raw) if raw[:2] == b"\x1f\x8b" else raw)
                nums += sum("addr_housenumber" in ft["properties"] for ft in t.get("buildings", {}).get("features", []))
print(f"{sys.argv[1]}: zoom {h['min_zoom']}-{z}, {nums} номера около проверката")
assert z == 15 and nums > 20
