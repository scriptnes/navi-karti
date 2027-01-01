"""Описание на готов файл за каталога. chast.py <област> <тип>=<файл> ... [--poly контур.geojson]"""
import hashlib, json, os, sys

a = sys.argv[1:]
box = None
if "--poly" in a:
    i = a.index("--poly")
    c = [pt for f in json.load(open(a[i + 1]))["features"] for pg in f["geometry"]["coordinates"] for pt in pg[0]]
    box = [min(p[0] for p in c), min(p[1] for p in c), max(p[0] for p in c), max(p[1] for p in c)]
    del a[i:i + 2]
files = []
for s in a[1:]:
    t, p = s.split("=", 1)
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while b := f.read(1 << 20):
            h.update(b)
    size = os.path.getsize(p)
    assert size < 2**31, f"{p} е над 2 GB и не може да се качи"
    files.append({"type": t, "name": os.path.basename(p), "size": size, "sha256": h.hexdigest()})
os.makedirs("chasti", exist_ok=True)
json.dump({"id": a[0], "bbox": box, "files": files}, open(f"chasti/{a[0]}-{files[0]['type']}.json", "w"))
print(a[0], [(f["name"], f"{f['size']/1e6:.0f} MB") for f in files])
