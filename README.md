# Navi – офлайн карти по области

Карта, пътища и адреси за приложението Navi. За всяка област в Releases има три файла:

| Файл | Какво е |
|---|---|
| `<област>.pmtiles` | карта с номера на къщите (Protomaps) |
| `<област>.tar` | пътища за маршрути (Valhalla) |
| `<област>.db` | търсене на адреси и фирми (SQLite) |

`katalog.json` изброява областите с адрес, размер и SHA-256 на всеки файл. Приложението чете само него.

Пътищата на всички области са рязани от една обща сметка. Граничните плочки са еднакви, затова няколко области се сглобяват в една папка и маршрутът минава през границата.

Новите карти се правят сами на 1-во число всеки месец. `katalog.json` се сменя последен и само ако всички проверки са минали. Пазят се последните две версии.
Ръчно: Actions -> **Карти** -> Run workflow.

## Данни и лиценз
**© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)**

- Картите в Releases и `katalog.json`: [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), подробно в [LICENSE-DATA.md](LICENSE-DATA.md).
- Кодът в `tools/` и `.github/`: [MIT](LICENSE).
- Източници: [Protomaps](https://protomaps.com) и [Geofabrik](https://download.geofabrik.de), свалян през огледалото на [GWDG](https://ftp5.gwdg.de/pub/misc/openstreetmap/). Пътищата се смятат с [Valhalla](https://github.com/valhalla/valhalla).

Който показва тези карти, трябва да показва и надписа „© OpenStreetMap contributors“.
Картите може да са непълни или остарели. Знаците на пътя винаги са с предимство.
Проектът не е свързан с OpenStreetMap Foundation, Protomaps, Geofabrik или Valhalla.

## English
Offline map packs of Germany by federal state for the Navi app: basemap (PMTiles), routing tiles (Valhalla) and
address search (SQLite). Map data © OpenStreetMap contributors, ODbL 1.0. Code: MIT.
