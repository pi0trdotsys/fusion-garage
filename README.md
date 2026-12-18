<p align="center">
  <img src="docs/banner.svg" alt="Fusion Garage" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/version-0.1.0-EB535B?style=flat-square&labelColor=111111" alt="version">
  <img src="https://img.shields.io/badge/platform-raspberry_pi_4-FDFDFD?style=flat-square&labelColor=111111" alt="platform">
  <img src="https://img.shields.io/badge/license-MIT-7FD69B?style=flat-square&labelColor=111111" alt="license">
  <img src="https://img.shields.io/badge/python-3.11+-A1A1A1?style=flat-square&labelColor=111111" alt="python">
</p>

<p align="center">
  <code>OBD-II ──────▸ DZIENNIK + DASHBOARD</code><br>
  <sub>Dziennik tankowań i serwisu oraz dashboard na żywo dla Forda Fusiona 1.25 (2008). Bez chmury, bez kont, działa na Raspberry Pi.</sub>
</p>

<p align="center"><sub>Polski &nbsp;·&nbsp; <a href="README.en.md">English</a></sub></p>

<br>

## `01` &nbsp;Co to jest

Dwie strony w jednej aplikacji, obie lokalne:

```
/            dziennik    tankowania · serwis · spalanie · przypomnienia · eksport
/dashboard   dashboard   prędkość · obroty · paliwo · przejazd · akumulator, odświeżane co 0,5 s
```

Dane z samochodu czyta adapter **ELM327** (USB lub Bluetooth), tylko do odczytu. Bez adaptera aplikacja
działa na symulatorze, więc dziennik i wygląd dashboardu można sprawdzić na dowolnym komputerze.

> [!NOTE]
> Odczyt z prawdziwego samochodu nie został jeszcze sprawdzony na Fusionie. Skrypt
> [`tools/scan_pids.py`](tools/scan_pids.py) pokaże, które parametry auto faktycznie zwraca. Brakujące wartości
> dashboard wyświetla jako `--`.

## `02` &nbsp;Wygląd

<p align="center">
  <img src="docs/screenshot-dashboard.png" alt="Dashboard 480×320" width="49%">
  <img src="docs/screenshot-dziennik.png" alt="Dziennik" width="49%">
</p>
<p align="center"><sub>dashboard 480×320 (symulator) &nbsp;·&nbsp; dziennik &nbsp;&nbsp;(zrzuty na danych fikcyjnych)</sub></p>

## `03` &nbsp;Szybki start

```bash
git clone https://github.com/piotr-rosinski-devqube/fusion-garage.git
cd fusion-garage
pip install -r requirements.txt
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

```
▸ http://localhost:8000/             dziennik
▸ http://localhost:8000/dashboard    dashboard (domyślnie symulator)
```

| Zmienna | Domyślnie | Znaczenie |
|---|---|---|
| `FUSION_SOURCE` | `sim` | `sim` = symulator, `obd` = adapter ELM327 |
| `FUSION_OBD_PORT` | autowykrywanie | np. `/dev/ttyUSB0`, `/dev/rfcomm0`, `COM5` |
| `FUSION_DB` | `garage.db` obok projektu | ścieżka bazy dziennika (SQLite) |

## `04` &nbsp;Dashboard

Ekran 480×320 (3,5″), jeden odcień zieleni na czerni, bez ozdobników. Kolor zmienia się na bursztynowy lub
czerwony tylko wtedy, gdy wartość wychodzi poza normę. Gdy auto przestaje odpowiadać, ekran przygasa.

| Grupa | Wskaźniki |
|---|---|
| Jazda | prędkość · obroty (z paskiem) |
| Paliwo | l/100 km · l/h · poziom paliwa · STFT · LTFT |
| Przejazd | dystans · zużycie · średnie l/100 km · koszt · czas pracy silnika |
| Akumulator i silnik | napięcie · minimum napięcia · temperatura płynu · obciążenie · przepustnica |

```
l/h        z przepływu powietrza MAF: g/s ÷ 14,7 (AFR) ÷ 745 g/l × 3600
koszt      zużycie przejazdu × cena litra z ostatniego tankowania w dzienniku
przejazd   liczy się sam, nowy po 30 min bez danych z auta;  POST /api/trip/reset zeruje ręcznie
napięcie   z ECU, a gdy auto go nie zwraca, z adaptera
```

## `05` &nbsp;Dziennik

```
✓  tankowania z pełnym i częściowym bakiem, serwis z kosztem i notatką
✓  spalanie liczone między pełnymi bakami (tankowania częściowe są dodawane)
✓  przypomnienia: olej, filtr powietrza, świece, płyn hamulcowy, przegląd
✓  koszt na kilometr w okresie objętym tankowaniami
```

**Eksport spalania do CSV:** `GET /api/export/consumption.csv`, w interfejsie link **CSV spalania**. Jeden wiersz
na odcinek między pełnymi bakami:

```
data;przebieg_km;dystans_km;paliwo_l;spalanie_l_100km;koszt_zl;koszt_zl_100km
2026-11-15;100500;500;30,00;6,00;190,00;38,00
```

Domyślnie format dla polskiego Excela (średnik, przecinek dziesiętny, UTF-8 z BOM). Z `?excel=false` dostajesz
klasyczny CSV z przecinkiem i kropką.

**Kopia dziennika:** linki **Eksport** i **Import** w nagłówku zapisują cały dziennik do pliku JSON i dodają wpisy
z takiego pliku (duplikaty są pomijane, nic nie jest kasowane).

## `06` &nbsp;Raspberry Pi w samochodzie

```
RPi 4 ─── ekran 3,5″ ─── Chromium (kiosk) ─── /dashboard
  │
  └── adapter ELM327 (USB) ─── gniazdo OBD-II w aucie
```

```bash
python tools/scan_pids.py --port /dev/ttyUSB0 --dtc      # co zwraca Twoje auto (tylko odczyt)
```

| Plik | Do czego |
|---|---|
| [`deploy/fusion-garage.service`](deploy/fusion-garage.service) | usługa systemd, start razem z systemem |
| [`deploy/kiosk.sh`](deploy/kiosk.sh) | dashboard na pełnym ekranie po starcie |
| [`deploy/setup-readonly.sh`](deploy/setup-readonly.sh) | partycja `/data` na dziennik, potem system tylko do odczytu (overlay) |
| [`docs/montaz.md`](docs/montaz.md) | montaż w aucie, zasilanie, druk 3D · [`docs/mount.scad`](docs/mount.scad) |

> [!IMPORTANT]
> System w trybie tylko do odczytu chroni kartę SD, a dziennik zapisuje się na osobnej partycji `/data`
> (`sync`, `synchronous=FULL`). Overlay włączaj dopiero jako ostatni krok, po zainstalowaniu i sprawdzeniu
> aplikacji. Skrypt wypisuje całą kolejność. Rób eksport dziennika przed aktualizacją karty.

## `07` &nbsp;Dla deweloperów

```bash
pip install -r requirements-dev.txt
ruff format . && ruff check . && pytest
```

```
fusion-garage/
├─ app/                 FastAPI: API, liczenie spalania i przejazdu
│  ├─ obd/source.py     źródła danych: symulator i adapter ELM327
│  └─ static/           dziennik (index.html) i dashboard (dashboard.html)
├─ deploy/              usługa systemd, tryb kiosk, partycja danych + overlay
├─ docs/                montaż w aucie, zrzuty ekranu, baner
├─ tools/scan_pids.py   parametry OBD obsługiwane przez auto
└─ tests/               pytest: API, spalanie, przejazd, CSV, import i eksport
```

CI (`.github/workflows/ci.yml`) uruchamia `ruff` i `pytest` na Pythonie 3.11, 3.13 i 3.14 oraz sprawdza składnię
skryptów wdrożeniowych. Zależności aktualizuje Dependabot.

## `08` &nbsp;Licencja

MIT, zobacz [`LICENSE`](LICENSE).
