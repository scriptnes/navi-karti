"""Кои версии да се изтрият: всичко освен последните две готови. Тази в каталога никога не се трие.

stari.py <versii.tsv: id, етикет, prerelease, дата> <katalog.json>  ->  редове "id етикет"
"""
import json, sys

KEEP = 2


def stale(rows, current):
    rows = sorted(rows, key=lambda r: r[3], reverse=True)
    if current not in {r[1] for r in rows if r[2] == "false"}:
        return []  # каталогът сочи към нещо неочаквано: не пипай нищо
    keep = {r[1] for r in [r for r in rows if r[2] == "false"][:KEEP]} | {current}
    newest = rows[0][3]
    # незавършените (prerelease) се трият само ако са по-стари от последната готова
    return [r for r in rows if r[1] not in keep and r[3] < newest]


if __name__ == "__main__":
    data = [l.rstrip("\n").split("\t") for l in open(sys.argv[1]) if l.strip()]
    for r in stale(data, json.load(open(sys.argv[2], encoding="utf-8"))["version"]):
        print(r[0], r[1])
