"""Контурите на областите от самите данни. konturi.py <admin.geojsonseq> <папка> <област> [...]"""
import json, os, sys
from shapely.geometry import mapping, shape
from shapely.ops import unary_union

src, out, want = sys.argv[1], sys.argv[2], sys.argv[3:]
names = json.load(open("oblasti.json", encoding="utf-8"))
found = {}
for line in open(src, encoding="utf-8"):
    line = line.strip("\x1e \n")
    if not line:
        continue
    f = json.loads(line)
    p = f["properties"]
    if p.get("admin_level") == "4" and p.get("boundary") == "administrative" and p.get("name") in names.values():
        found.setdefault(p["name"], []).append(shape(f["geometry"]).buffer(0))
os.makedirs(out, exist_ok=True)
for o in want:
    assert names[o] in found, f"Няма контур за {names[o]}"
    g = unary_union(found[names[o]]).buffer(0.02).simplify(0.005)  # около 2 км запас около границата
    assert g.area > 0.03, f"Твърде малък контур за {names[o]}"
    polys = [g] if g.geom_type == "Polygon" else list(g.geoms)
    g = mapping(g) if g.geom_type == "MultiPolygon" else {"type": "MultiPolygon", "coordinates": [mapping(polys[0])["coordinates"]]}
    json.dump({"type": "FeatureCollection", "features": [{"type": "Feature", "properties": {}, "geometry": g}]}, open(f"{out}/{o}.geojson", "w"))
    print(o, [round(x, 2) for x in shape(g).bounds])
