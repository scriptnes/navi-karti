"""Прави addresses.db (SQLite) за търсене без интернет: улици, номера, фирми и места от OpenStreetMap.

Употреба: python map/addresses.py вход.osm.pbf изход.db
Търсенето е по колоната `norm`. Приложението трябва да нормализира въведеното ТОЧНО като norm().
"""
import collections, os, re, sqlite3, sys

KINDS = ("shop", "office", "craft", "amenity", "healthcare", "tourism", "industrial", "leisure")
SKIP = {"bench", "waste_basket", "parking_space", "recycling", "post_box", "vending_machine", "shelter", "hunting_stand", "pitch", "playground"}
PLACES = {"city", "town", "village", "suburb", "hamlet"}


def norm(s):
    """Kölner Straße / koelner str. / Kolner Strasse -> 'kolner str'"""
    s = s.lower().replace("ß", "ss")
    for a, b in (("ä", "a"), ("ö", "o"), ("ü", "u"), ("ae", "a"), ("oe", "o"), ("ue", "u"), ("é", "e"), ("è", "e")):
        s = s.replace(a, b)
    s = re.sub(r"(strasse|str\.?)(?=$|[^a-z])", "str", s)
    return " ".join(re.sub(r"[^a-z0-9а-я]+", " ", s).split())


def point(o):
    if o.is_node():
        return o.lat, o.lon
    if o.is_way():
        p = [(n.lat, n.lon) for n in o.nodes if n.location.valid()]
        if len(p) > 1 and p[0] == p[-1]:
            p.pop()
        if p:
            return sum(x[0] for x in p) / len(p), sum(x[1] for x in p) / len(p)
    return None


def main(src, dst):
    import osmium

    houses, pois, places = {}, [], []
    plz_city = collections.defaultdict(collections.Counter)
    for o in osmium.FileProcessor(src).with_locations():
        if o.is_relation() or not o.tags:
            continue
        t = o.tags
        st, nr, plz, city = t.get("addr:street") or t.get("addr:place"), t.get("addr:housenumber"), t.get("addr:postcode", ""), t.get("addr:city", "")
        name = t.get("name")
        kind = next((t[k] if t[k] != "yes" else k for k in KINDS if k in t), None)
        place = t.get("place") if o.is_node() else None
        if not ((st and nr) or (name and ((kind and kind not in SKIP) or place in PLACES))):
            continue
        p = point(o)
        if not p:
            continue
        if plz and city:
            plz_city[plz][city] += 1
        if st and nr:
            for n in re.split(r"\s*[;,]\s*", nr):
                if n:
                    houses.setdefault((st, plz, city, n), p)
        if name and place in PLACES:
            places.append((name, norm(name), place, *p))
        elif name and kind and kind not in SKIP:
            pois.append((name, kind, st or "", nr or "", plz, city, *p))

    def town(plz, city):
        return city or (plz_city[plz].most_common(1)[0][0] if plz_city.get(plz) else "")

    if os.path.exists(dst):
        os.remove(dst)
    db = sqlite3.connect(dst)
    db.executescript("""
      CREATE TABLE meta(key TEXT PRIMARY KEY, value TEXT);
      CREATE TABLE street(id INTEGER PRIMARY KEY, name TEXT, plz TEXT, city TEXT, lat REAL, lon REAL);
      CREATE TABLE house(street_id INTEGER, nr TEXT, lat REAL, lon REAL);
      CREATE TABLE poi(id INTEGER PRIMARY KEY, name TEXT, kind TEXT, street TEXT, nr TEXT, plz TEXT, city TEXT, lat REAL, lon REAL);
      CREATE TABLE place(id INTEGER PRIMARY KEY, name TEXT, norm TEXT, kind TEXT, lat REAL, lon REAL);
      CREATE VIRTUAL TABLE street_fts USING fts4(norm);
      CREATE VIRTUAL TABLE poi_fts USING fts4(norm);
    """)
    streets = collections.defaultdict(dict)
    for (st, plz, city, n), p in houses.items():
        streets[(st, plz, town(plz, city))].setdefault(n, p)
    for i, ((st, plz, city), hs) in enumerate(sorted(streets.items()), 1):
        ps = list(hs.values())
        db.execute("INSERT INTO street VALUES(?,?,?,?,?,?)", (i, st, plz, city, round(sum(p[0] for p in ps) / len(ps), 6), round(sum(p[1] for p in ps) / len(ps), 6)))
        db.execute("INSERT INTO street_fts(rowid,norm) VALUES(?,?)", (i, norm(f"{st} {plz} {city}")))
        db.executemany("INSERT INTO house VALUES(?,?,?,?)", [(i, n, round(p[0], 6), round(p[1], 6)) for n, p in hs.items()])
    for i, (name, kind, st, nr, plz, city, la, lo) in enumerate(pois, 1):
        city = town(plz, city)
        db.execute("INSERT INTO poi VALUES(?,?,?,?,?,?,?,?,?)", (i, name, kind, st, nr, plz, city, round(la, 6), round(lo, 6)))
        db.execute("INSERT INTO poi_fts(rowid,norm) VALUES(?,?)", (i, norm(f"{name} {st} {plz} {city}")))
    db.executemany("INSERT INTO place(name,norm,kind,lat,lon) VALUES(?,?,?,?,?)", places)
    db.executescript("CREATE INDEX house_i ON house(street_id); CREATE INDEX place_i ON place(norm);")
    db.execute("INSERT INTO meta VALUES('schema','1')")
    db.execute("INSERT INTO meta VALUES('attribution','© OpenStreetMap contributors')")
    db.execute("INSERT INTO meta VALUES('license','ODbL 1.0 https://opendatacommons.org/licenses/odbl/1-0/')")
    db.commit()
    db.execute("VACUUM")
    c = {t: db.execute(f"SELECT count(*) FROM {t}").fetchone()[0] for t in ("street", "house", "poi", "place")}
    print(dst, c, f"{os.path.getsize(dst) / 1e6:.1f} MB")
    return db


def find(db, q):
    """Примерно търсене: улица (с представки) + номер накрая."""
    w = norm(q).split()
    nr = w.pop() if len(w) > 1 and re.fullmatch(r"\d{1,3}[a-z]?", w[-1]) else None
    rows = db.execute("SELECT s.* FROM street_fts f JOIN street s ON s.id=f.rowid WHERE street_fts MATCH ? LIMIT 20", (" ".join(x + "*" for x in w),)).fetchall()
    if not nr:
        return rows
    return [(*r[1:4], h[0], h[1], h[2]) for r in rows for h in db.execute("SELECT nr,lat,lon FROM house WHERE street_id=? AND lower(replace(nr,' ',''))=?", (r[0], nr))]


if __name__ == "__main__":
    d = main(*sys.argv[1:3])
    if len(sys.argv) > 3:  # проверка: търсене, което трябва да намери нещо
        r = find(d, sys.argv[3])
        print("Търсене:", sys.argv[3], "->", r[:3])
        assert r, "Търсенето не намери нищо"
