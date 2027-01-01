"""Прави katalog.json от качените файлове. katalog.py <етикет> <дата на картата> <версия Valhalla> <папка с части>"""
import glob, json, os, sys

tag, date, valhalla, parts = sys.argv[1:5]
repo = os.environ["GITHUB_REPOSITORY"]
names = json.load(open("oblasti.json", encoding="utf-8"))
out = {}
for p in glob.glob(f"{parts}/**/*.json", recursive=True):
    d = json.load(open(p))
    out.setdefault(d["id"], {"bbox": None, "files": {}})
    if d.get("bbox"):
        out[d["id"]]["bbox"] = d["bbox"]
    for f in d["files"]:
        out[d["id"]]["files"][f["type"]] = {"url": f"https://github.com/{repo}/releases/download/{tag}/{f['name']}", "size": f["size"], "sha256": f["sha256"]}
regions = []
for k in sorted(out, key=lambda k: names[k]):
    assert set(out[k]["files"]) == {"map", "roads", "addresses"}, f"Липсва файл за {k}"
    regions.append({"id": k, "name": names[k], **out[k]})
assert regions, "Няма области"
json.dump({"format": 1, "version": tag, "date": date, "valhalla": valhalla, "attribution": "© OpenStreetMap contributors",
           "license": "https://opendatacommons.org/licenses/odbl/1-0/",
           "regions": regions}, open("katalog.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(regions), "области")
