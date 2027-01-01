"""Сглобява областите в една папка, както телефонът, и сравнява маршрутите с общата сметка.

Употреба: check_roads.py <папка с общите плочки> <папка с .tar> <област> [<област> ...]
"""
import json, os, random, shutil, sys, tarfile
from valhalla import Actor, get_config

full, packs, names = sys.argv[1], sys.argv[2], sys.argv[3:]
VAN = {"height": 2.8, "width": 2.02, "length": 6.97, "weight": 3.5}
T = {  # публични точки в центъра на градовете
    "Andernach-Sinzig": ((50.4397, 7.4017), (50.5455, 7.2510), {"rheinland-pfalz"}),
    "Koblenz-Limburg": ((50.3569, 7.5890), (50.3836, 8.0503), {"rheinland-pfalz", "hessen"}),
    "Mainz-Wiesbaden": ((50.0020, 8.2580), (50.0700, 8.2450), {"rheinland-pfalz", "hessen"}),
    "Remagen-Bonn": ((50.5790, 7.2270), (50.7340, 7.0990), {"rheinland-pfalz", "nordrhein-westfalen"}),
    "Mannheim-Ludwigshafen": ((49.4875, 8.4660), (49.4810, 8.4460), {"rheinland-pfalz", "baden-wuerttemberg"}),
    "Frankfurt-Aschaffenburg": ((50.1109, 8.6821), (49.9740, 9.1480), {"hessen", "bayern"}),
    "Hamburg-Bremen": ((53.5500, 9.9930), (53.0790, 8.8010), {"hamburg", "bremen", "niedersachsen"}),
    "Berlin-Potsdam": ((52.5200, 13.4050), (52.3960, 13.0580), {"berlin", "brandenburg"}),
}


def actor(d):
    return Actor(get_config(tile_extract="", tile_dir=d, verbose=False))


def go(a, p, q):
    """(км, сек) или None, ако няма път между точките."""
    try:
        r = a.route({"locations": [{"lat": x[0], "lon": x[1]} for x in (p, q)], "costing": "auto",
                     "costing_options": {"auto": VAN}, "units": "kilometers", "directions_type": "none"})
    except Exception:
        return None
    s = (json.loads(r) if isinstance(r, str) else r)["trip"]["summary"]
    return s["length"], s["time"]


def same(a, b):
    return a == b if a is None or b is None else abs(a[0] - b[0]) < 0.05 and abs(a[1] - b[1]) < 5


F, bad, done = actor(full), 0, 0
for name, (p, q, need) in T.items():
    if not need <= set(names):
        continue
    d = "sglobeno"
    shutil.rmtree(d, ignore_errors=True)
    for o in sorted(need):
        with tarfile.open(f"{packs}/{o}.tar") as t:
            for m in t:
                if not m.name.endswith(".gph"):
                    continue
                path = os.path.join(d, m.name)
                if os.path.exists(path):  # общата гранична плочка трябва да е същата
                    assert open(path, "rb").read() == t.extractfile(m).read(), f"Различна плочка {m.name}"
                else:
                    t.extract(m, d, filter="data")
    A = actor(d)
    a, b = go(F, p, q), go(A, p, q)
    ok = a is not None and same(a, b)
    t = lambda x: "няма път" if x is None else f"{x[0]:.2f} км {x[1]/60:.1f} мин"
    # и случайни кратки маршрути между двата града, за да се хванат и малките пътища по границата
    rnd, diff, routes = random.Random(7), 0, 0
    for _ in range(200):
        x, y = ((rnd.uniform(min(p[0], q[0]) - .03, max(p[0], q[0]) + .03), rnd.uniform(min(p[1], q[1]) - .03, max(p[1], q[1]) + .03)) for _ in "ab")
        m, n = go(F, x, y), go(A, x, y)
        routes += m is not None
        diff += not same(m, n)
    ok = ok and routes > 100 and diff == 0
    bad += not ok
    done += 1
    print(f"{'OK ' if ok else 'ГРЕШКА'} {name}: общо {t(a)} | сглобено {t(b)} | случайни: {routes} маршрута, {diff} разлики", flush=True)
shutil.rmtree("sglobeno", ignore_errors=True)
assert done, "Нито една проверка за тези области"
sys.exit(1 if bad else 0)
