<div align="center">

<img src="docs/banner.svg" width="100%" alt="">

# Fusion Garage

**A fuel and service logbook with a live dashboard for a 2008 Ford Fusion 1.25, running on a Raspberry Pi in the car.**

🇬🇧 English · [🇵🇱 Polski](README.pl.md)

[![CI](https://github.com/pi0trdotsys/fusion-garage/actions/workflows/ci.yml/badge.svg)](https://github.com/pi0trdotsys/fusion-garage/actions/workflows/ci.yml)
![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![Raspberry Pi 4](https://img.shields.io/badge/Raspberry_Pi-4-A22846?logo=raspberrypi&logoColor=white)
[![License](https://img.shields.io/github/license/pi0trdotsys/fusion-garage)](LICENSE)

[Try it](#getting-started) · [In-car mounting guide (Polish)](docs/montaz.md) · [Report a problem](https://github.com/pi0trdotsys/fusion-garage/issues)

</div>

Fusion Garage answers two questions about an older car: what does it really cost to run, and what is it doing right now? The logbook keeps fill-ups, services and reminders. The dashboard shows speed, revs, fuel use, the current trip and the battery, refreshed twice a second.

There is no cloud and no account. Live data comes from an ELM327 adapter in the car's OBD-II socket, and the app only reads from the car. Without an adapter it runs on a simulator, so you can try everything on any computer.

> [!NOTE]
> Reading from the real car has not been tested yet. [`tools/scan_pids.py`](tools/scan_pids.py) shows which values a car returns, and the dashboard shows `--` for missing ones.

## Screenshots

| Dashboard | Logbook |
|:---:|:---:|
| <img src="docs/screenshot-dashboard.png" alt="Green on black dashboard with speed, revs, fuel use, trip and battery" width="420"> | <img src="docs/screenshot-logbook.png" alt="Logbook with totals, service reminders, a consumption chart and a list of fill-ups" width="420"> |
| 480×320 screen, simulator | Totals, reminders, consumption chart and fill-ups |

The data is made up.

## Features

- **Real fuel use,** counted between full tanks. Partial fill-ups in between are added up, so they do not spoil the result.
- **Cost per kilometre** with fuel and service, counted only for the distance covered by your fill-ups.
- **Service log and reminders** for oil, air filter, spark plugs, brake fluid and the technical inspection, by distance and time.
- **Live dashboard for a 3.5″ screen.** One shade of green, and a value turns amber or red only when it leaves the normal range.
- **Trip computer** that starts by itself: distance, fuel, average, cost and engine time.
- **Export to CSV** in the format of Polish or English Excel, and a classic CSV for other programs.
- **Backup in one file.** Export the logbook to JSON and import it again. Duplicates are skipped and nothing is deleted.
- **In Polish and English.** The app follows your browser, and a list in the logbook switches the language at once.
- **Made for a car.** Scripts for starting with the system, a full-screen dashboard and a read-only system that protects the SD card.

## Getting started

### Install

You need Python 3.11 or newer.

```bash
git clone https://github.com/pi0trdotsys/fusion-garage.git
cd fusion-garage
pip install -r requirements.txt
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Then open:

- the logbook at `http://localhost:8000/`
- the dashboard at `http://localhost:8000/dashboard` (simulator by default)

With `--host 0.0.0.0` other devices in your network can open the app too. There is no password, so use `--host 127.0.0.1` if you want it on this computer only.

### Settings

Set these environment variables before you start the server:

| Variable | Default | Meaning |
|---|---|---|
| `FUSION_SOURCE` | `sim` | `sim` for the simulator, `obd` for an ELM327 adapter |
| `FUSION_OBD_PORT` | found automatically | adapter port, for example `/dev/ttyUSB0`, `/dev/rfcomm0` or `COM5` |
| `FUSION_DB` | `garage.db` in the project folder | path of the logbook database (SQLite) |

### Language

The app is in Polish in a Polish browser and in English in any other one. The list at the top of the logbook sets the language for that browser. On a screen without a keyboard, open `/dashboard?lang=pl` or `/dashboard?lang=en` once, or set `FUSION_LANG` for `deploy/kiosk.sh`. `?lang=auto` goes back to the browser's language.

The names of the built-in reminders are stored in Polish, as before, and translated on the screen, so older logbooks and backups work without changes.

## In the car

```
RPi 4 ─── 3.5″ screen ─── Chromium (kiosk) ─── /dashboard
  │
  └── ELM327 adapter (USB or Bluetooth) ─── the car's OBD-II socket
```

First check what your car returns. The script only reads:

```bash
python tools/scan_pids.py --port /dev/ttyUSB0 --dtc
```

`--dtc` also reads stored fault codes. The result is saved to `pids_report.json`. The messages are in the language of your system, and `--lang pl` or `--lang en` changes it.

| File | What it is for |
|---|---|
| [`deploy/fusion-garage.service`](deploy/fusion-garage.service) | systemd service, starts the app with the system |
| [`deploy/kiosk.sh`](deploy/kiosk.sh) | opens the dashboard full screen after start |
| [`deploy/setup-readonly.sh`](deploy/setup-readonly.sh) | creates a `/data` partition for the logbook, before the system is made read-only |
| [`docs/montaz.md`](docs/montaz.md) | mounting, power and 3D printing (in Polish), with a model in [`docs/mount.scad`](docs/mount.scad) |

The service file expects the user `pi`, the folder `/home/pi/fusion-garage`, the system Python and the `/data` partition. Change these lines if your setup is different.

> [!IMPORTANT]
> A read-only system protects the SD card, and the logbook goes to the separate `/data` partition, which writes
> every change at once. Turn the read-only mode on as the very last step, when the app is installed and checked.
> The script prints the whole order. Export the logbook before you update the card.

> [!WARNING]
> The mounting guide was written without access to the car. Points marked **[SPRAWDŹ]** (“check”) must be
> verified on the spot. Keep the screen away from airbags and out of your view of the road.

## How it works

| Value | Where it comes from |
|---|---|
| Fuel use now (l/h) | air flow into the engine: g/s ÷ 14.7 (air-fuel ratio) ÷ 745 g/l × 3600. It reads too high while braking with the engine |
| Trip cost | fuel used × price per litre from the latest fill-up in the logbook |
| Trip | a new one starts after 30 minutes without data from the car, or by hand with `POST /api/trip/reset` |
| Battery voltage | the engine computer, or the adapter when the car does not report it |
| Fuel trims (STFT, LTFT) | short- and long-term mixture corrections reported by the car |

The dashboard also shows fuel level, minimum voltage, coolant temperature, engine load and throttle position. When the car stops answering, the screen dims.

### CSV export

`GET /api/export/consumption.csv`, or the **Fuel use CSV** link in the logbook. One row for each stretch between full tanks. The address alone gives Polish column names:

```
data;przebieg_km;dystans_km;paliwo_l;spalanie_l_100km;koszt_zl;koszt_zl_100km
2026-11-15;100500;500;30,00;6,00;190,00;38,00
```

By default it uses semicolons, a decimal comma and UTF-8 with BOM. Add `?excel=false` for commas and a decimal point.

In English the link adds `?lang=en`, which gives English column names, commas and a decimal point:

```
date,odometer_km,distance_km,fuel_l,consumption_l_100km,cost_pln,cost_pln_100km
2026-11-15,100500,500,30.00,6.00,190.00,38.00
```

## Privacy

The app sends nothing to the internet. The logbook is a SQLite file on your device, and live car data and the trip stay in memory only. The app has no login, so anyone in the same network can open and edit the logbook.

## Tech stack

- Python, FastAPI and Uvicorn
- SQLite for the logbook
- python-OBD for the ELM327 adapter
- plain HTML, CSS and JavaScript, without a framework or a build step
- systemd, Chromium in kiosk mode and OverlayFS on the Raspberry Pi

## Development

```bash
pip install -r requirements-dev.txt
ruff format . && ruff check . && pytest
```

```
fusion-garage/
├─ app/                 FastAPI: API, consumption and trip maths
│  ├─ obd/source.py     data sources: simulator and ELM327 adapter
│  ├─ i18n.py           server messages in both languages
│  └─ static/           logbook (index.html), dashboard (dashboard.html), texts (i18n.js)
├─ deploy/              systemd service, kiosk mode, data partition
├─ docs/                in-car mounting, screenshots, banner
├─ tools/scan_pids.py   values supported by the car
└─ tests/               API, consumption, trip, CSV, import and export, both languages
```

The tests use the simulator, so they need no adapter. [CI](.github/workflows/ci.yml) runs `ruff`, runs `pytest` on Python 3.11, 3.13 and 3.14, and checks the syntax of the deploy scripts. Dependabot keeps the dependencies up to date.

## Project status

The logbook and the simulator work and are covered by tests. Still to check on real hardware:

- reading from the Ford Fusion, including whether it reports fuel level and fuel trims
- the read-only system scripts on a Raspberry Pi (only their syntax has been checked)
- the 3D model of the mount, which has not been rendered yet

## License

[MIT](LICENSE)
