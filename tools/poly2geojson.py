"""Geofabrik .poly -> GeoJSON. Употреба: poly2geojson.py вход.poly изход.geojson"""
import json, sys


def rings(text):
    out, cur = [], None
    for line in text.splitlines()[1:]:
        t = line.split()
        if not t:
            continue
        if t[0] == "END":
            if cur is None:
                break
            if cur[1][0] != cur[1][-1]:
                cur[1].append(cur[1][0])
            out.append(cur)
            cur = None
        elif cur is None:
            cur = (t[0].startswith("!"), [])
        else:
            cur[1].append([float(t[0]), float(t[1])])
    return out


polys = []
for hole, ring in rings(open(sys.argv[1], encoding="utf-8").read()):
    if hole:
        polys[-1].append(ring)
    else:
        polys.append([ring])
assert polys, "Празен контур"
g = {"type": "MultiPolygon", "coordinates": polys}
json.dump({"type": "FeatureCollection", "features": [{"type": "Feature", "properties": {}, "geometry": g}]}, open(sys.argv[2], "w"))
