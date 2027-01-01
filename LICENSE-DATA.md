# Map data licence / Лиценз на данните

**© OpenStreetMap contributors** – https://www.openstreetmap.org/copyright

The files in Releases (`.pmtiles`, `.tar`, `.db`) and `katalog.json` are made available under the
**Open Database License (ODbL) 1.0**: https://opendatacommons.org/licenses/odbl/1-0/
Any rights in individual contents of the database are licensed under the
Database Contents License 1.0: https://opendatacommons.org/licenses/dbcl/1-0/

You may use, copy, change and share them, if you credit OpenStreetMap and its contributors, share
changed databases under the same licence, and keep them open.

How the files are made from the source data is fully described by the scripts in this repository.

| File | Made from | Tools |
|---|---|---|
| `.pmtiles` | Protomaps basemap daily build (OpenStreetMap and public domain data) | go-pmtiles |
| `.tar` | Geofabrik extract of OpenStreetMap | Valhalla |
| `.db` | Geofabrik extract of OpenStreetMap | osmium, `tools/addresses.py` |

The code in this repository (`tools/`, `.github/`) is under the MIT licence, see `LICENSE`.
This project is not affiliated with or endorsed by the OpenStreetMap Foundation, Protomaps, Geofabrik or Valhalla.

No warranty: maps can be incomplete or out of date. Traffic signs and the situation on the road always have priority.
