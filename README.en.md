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
  <code>OBD-II ──────▸ LOGBOOK + DASHBOARD</code><br>
  <sub>A fuel and service logbook plus a live dashboard for a 2008 Ford Fusion 1.25. No cloud, no accounts, runs on a Raspberry Pi.</sub>
</p>

<p align="center"><sub><a href="README.md">Polski</a> &nbsp;·&nbsp; English</sub></p>

<br>

## `01` &nbsp;What it is

Two pages in one app, both local:

```
/            logbook     fill-ups · service · consumption · reminders · export
/dashboard   dashboard   speed · rpm · fuel · trip · battery, refreshed every 0.5 s
```

Car data comes from an **ELM327** adapter (USB or Bluetooth), read-only. Without an adapter the app runs on a
simulator, so the logbook and the look of the dashboard can be tried on any computer.

> [!NOTE]
> Reading from a real car has not been verified on the Fusion yet. [`tools/scan_pids.py`](tools/scan_pids.py)
> shows which parameters the car actually returns. Missing values are shown as `--` on the dashboard.

## `02` &nbsp;Look

<p align="center">
  <img src="docs/screenshot-dashboard.png" alt="Dashboard 480×320" width="49%">
  <img src="docs/screenshot-dziennik.png" alt="Logbook" width="49%">
</p>
<p align="center"><sub>dashboard 480×320 (simulator) &nbsp;·&nbsp; logbook &nbsp;&nbsp;(screenshots use fictional data, UI text is in Polish)</sub></p>

## `03` &nbsp;Quick start

```bash
git clone https://github.com/piotr-rosinski-devqube/fusion-garage.git
cd fusion-garage
pip install -r requirements.txt
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

```
▸ http://localhost:8000/             logbook
▸ http://localhost:8000/dashboard    dashboard (simulator by default)
```

| Variable | Default | Meaning |
|---|---|---|
| `FUSION_SOURCE` | `sim` | `sim` = simulator, `obd` = ELM327 adapter |
| `FUSION_OBD_PORT` | auto-detect | e.g. `/dev/ttyUSB0`, `/dev/rfcomm0`, `COM5` |
| `FUSION_DB` | `garage.db` next to the project | path of the logbook database (SQLite) |

## `04` &nbsp;Dashboard

A 480×320 (3.5″) screen, one shade of green on black, no ornaments. A value turns amber or red only when it
leaves the normal range. When the car stops answering, the screen dims.

| Group | Readouts |
|---|---|
| Driving | speed · rpm (with a bar) |
| Fuel | l/100 km · l/h · fuel level · STFT · LTFT |
| Trip | distance · fuel used · average l/100 km · cost · engine time |
| Battery and engine | voltage · minimum voltage · coolant temperature · load · throttle |

```
l/h        from mass air flow: g/s ÷ 14.7 (AFR) ÷ 745 g/l × 3600
cost       trip fuel × price per litre of the latest fill-up in the logbook
trip       counts on its own, a new one starts after 30 min without car data;  POST /api/trip/reset resets it by hand
voltage    from the ECU, or from the adapter when the car does not report it
```

## `05` &nbsp;Logbook

```
✓  full and partial fill-ups, service entries with cost and a note
✓  consumption between full tanks (partial fills in between are added up)
✓  reminders: oil, air filter, spark plugs, brake fluid, inspection
✓  cost per kilometre over the period covered by fill-ups
```

**Consumption CSV export:** `GET /api/export/consumption.csv`, linked as **CSV spalania** in the UI. One row per
stretch between full tanks (columns are in Polish):

```
data;przebieg_km;dystans_km;paliwo_l;spalanie_l_100km;koszt_zl;koszt_zl_100km
2026-11-15;100500;500;30,00;6,00;190,00;38,00
```

The default targets Polish Excel (semicolon, decimal comma, UTF-8 with BOM). With `?excel=false` you get a
classic CSV with a comma and a decimal point.

**Logbook backup:** the **Eksport** and **Import** links in the header save the whole logbook to a JSON file and
add entries from such a file (duplicates are skipped, nothing is deleted).

## `06` &nbsp;Raspberry Pi in the car

```
RPi 4 ─── 3.5″ screen ─── Chromium (kiosk) ─── /dashboard
  │
  └── ELM327 adapter (USB) ─── the car's OBD-II socket
```

```bash
python tools/scan_pids.py --port /dev/ttyUSB0 --dtc      # what your car returns (read-only)
```

| File | Purpose |
|---|---|
| [`deploy/fusion-garage.service`](deploy/fusion-garage.service) | systemd service, starts with the system |
| [`deploy/kiosk.sh`](deploy/kiosk.sh) | full-screen dashboard after boot |
| [`deploy/setup-readonly.sh`](deploy/setup-readonly.sh) | `/data` partition for the logbook, then a read-only system (overlay) |
| [`docs/montaz.md`](docs/montaz.md) | in-car mounting, power, 3D printing (in Polish) · [`docs/mount.scad`](docs/mount.scad) |

> [!IMPORTANT]
> A read-only system protects the SD card, and the logbook is written to a separate `/data` partition
> (`sync`, `synchronous=FULL`). Enable the overlay as the very last step, after the app is installed and checked.
> The script prints the whole order. Export the logbook before updating the card.

## `07` &nbsp;For developers

```bash
pip install -r requirements-dev.txt
ruff format . && ruff check . && pytest
```

```
fusion-garage/
├─ app/                 FastAPI: API, consumption and trip maths
│  ├─ obd/source.py     data sources: simulator and ELM327 adapter
│  └─ static/           logbook (index.html) and dashboard (dashboard.html)
├─ deploy/              systemd service, kiosk mode, data partition + overlay
├─ docs/                in-car mounting, screenshots, banner
├─ tools/scan_pids.py   OBD parameters supported by the car
└─ tests/               pytest: API, consumption, trip, CSV, import and export
```

CI (`.github/workflows/ci.yml`) runs `ruff` and `pytest` on Python 3.11, 3.13 and 3.14 and checks the syntax of
the deploy scripts. Dependabot keeps dependencies up to date.

## `08` &nbsp;License

MIT, see [`LICENSE`](LICENSE).
