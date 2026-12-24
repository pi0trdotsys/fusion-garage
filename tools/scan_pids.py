#!/usr/bin/env python3
"""Sprawdza, jakie parametry OBD-II (tryb 01) obsluguje samochod. Opis dla uzytkownika: TEXTS["..."]["about"]."""

import argparse
import json
import locale
import os
import statistics
import sys
import time

# Parametry, ktorych uzywa dashboard: klucz -> nazwa komendy python-obd (opisy: TEXTS["..."]["parameters"])
DASHBOARD = {
    "speed": "SPEED",
    "rpm": "RPM",
    "coolant": "COOLANT_TEMP",
    "voltage": "CONTROL_MODULE_VOLTAGE",
    "load": "ENGINE_LOAD",
    "throttle": "THROTTLE_POS",
    "maf": "MAF",
    "fuel_level": "FUEL_LEVEL",
    "stft": "SHORT_FUEL_TRIM_1",
    "ltft": "LONG_FUEL_TRIM_1",
    "map": "INTAKE_PRESSURE",
    "iat": "INTAKE_TEMP",
}

TEXTS = {
    "pl": {
        "about": """Sprawdza, jakie parametry OBD-II (tryb 01) obsluguje Twoj samochod.

TYLKO ODCZYT - skrypt nic nie zapisuje do sterownikow. Uruchom przy wlaczonym
zaplonie (najlepiej na pracujacym silniku, wtedy wartosci sa sensowne).

    pip install obd
    python tools/scan_pids.py                      # autowykrywanie portu
    python tools/scan_pids.py --port /dev/ttyUSB0  # RPi, adapter USB
    python tools/scan_pids.py --port COM5          # Windows
    python tools/scan_pids.py --dtc                # dodatkowo odczyt kodow bledow

Wynik: tabela w konsoli + plik pids_report.json (prosze go wkleic do rozmowy).
""",
        "help_port": "port adaptera, np. /dev/ttyUSB0, /dev/rfcomm0, COM5 (domyslnie autowykrywanie)",
        "help_baud": "predkosc portu (domyslnie autowykrywanie)",
        "help_repeat": "ile razy odpytac kazdy parametr, by zmierzyc czas (domyslnie 3)",
        "help_out": "plik raportu JSON",
        "help_dtc": "odczytaj tez zapisane kody bledow (tylko odczyt)",
        "help_lang": "jezyk komunikatow: pl lub en (domyslnie jezyk systemu)",
        "no_library": "Brak biblioteki 'obd'. Zainstaluj:  pip install obd",
        "connecting": "Lacze z adapterem...",
        "not_connected": "BLAD: brak polaczenia (status: {status}).",
        "check": "Sprawdz: zaplon wlaczony? adapter wpiety? poprawny --port? (Linux: ls /dev/ttyUSB* /dev/rfcomm*)",
        "connected": "Polaczono: port={port}  protokol={protocol}  ({status})",
        "found": "Samochod zglasza {count} parametrow trybu 01. Odpytuje kazdy {repeat}x...",
        "col_name": "NAZWA",
        "col_value": "WARTOSC",
        "col_time": "CZAS",
        "no_answer": "(brak odpowiedzi)",
        "summary": "PODSUMOWANIE DLA DASHBOARDU",
        "fuel_maf": "MAF (dokladna metoda, tak jak w aplikacji)",
        "fuel_map": "brak MAF, ale jest MAP+IAT -> mozna liczyc metoda speed-density (do dopisania)",
        "fuel_none": "brak danych do spalania chwilowego - zostaje spalanie z dziennika tankowan",
        "fuel_now": "Spalanie chwilowe: {method}",
        "cycle": "Cykl dashboardu: ok. {ms} ms -> ok. {rate} odswiezen/s",
        "codes": "KODY BLEDOW (tylko odczyt)",
        "no_codes": "brak zapisanych kodow",
        "saved": "Zapisano raport: {path}",
        "parameters": {
            "speed": "predkosc",
            "rpm": "obroty",
            "coolant": "temperatura plynu",
            "voltage": "napiecie z ECU (gdy brak, dashboard uzyje napiecia z adaptera)",
            "load": "obciazenie silnika",
            "throttle": "przepustnica",
            "maf": "przeplyw powietrza (spalanie chwilowe)",
            "fuel_level": "poziom paliwa",
            "stft": "korekta mieszanki krotka (STFT)",
            "ltft": "korekta mieszanki dluga (LTFT)",
            "map": "cisnienie w kolektorze (zamiennik MAF)",
            "iat": "temperatura powietrza (dla metody MAP)",
        },
    },
    "en": {
        "about": """Shows which OBD-II parameters (mode 01) your car supports.

READ ONLY - the script writes nothing to the car. Run it with the ignition on
(best with the engine running, so the values make sense).

    pip install obd
    python tools/scan_pids.py                      # finds the port by itself
    python tools/scan_pids.py --port /dev/ttyUSB0  # RPi, USB adapter
    python tools/scan_pids.py --port COM5          # Windows
    python tools/scan_pids.py --dtc                # also reads stored fault codes

Result: a table in the console and the file pids_report.json.
""",
        "help_port": "adapter port, e.g. /dev/ttyUSB0, /dev/rfcomm0, COM5 (found automatically by default)",
        "help_baud": "port speed (found automatically by default)",
        "help_repeat": "how many times to ask for each parameter when measuring time (default 3)",
        "help_out": "JSON report file",
        "help_dtc": "also read stored fault codes (read only)",
        "help_lang": "language of the messages: pl or en (system language by default)",
        "no_library": "The 'obd' library is missing. Install it:  pip install obd",
        "connecting": "Connecting to the adapter...",
        "not_connected": "ERROR: no connection (status: {status}).",
        "check": "Check: ignition on? adapter plugged in? right --port? (Linux: ls /dev/ttyUSB* /dev/rfcomm*)",
        "connected": "Connected: port={port}  protocol={protocol}  ({status})",
        "found": "The car reports {count} mode 01 parameters. Asking for each one {repeat}x...",
        "col_name": "NAME",
        "col_value": "VALUE",
        "col_time": "TIME",
        "no_answer": "(no answer)",
        "summary": "SUMMARY FOR THE DASHBOARD",
        "fuel_maf": "MAF (the accurate method, same as in the app)",
        "fuel_map": "no MAF, but MAP+IAT are there -> speed-density would work (not written yet)",
        "fuel_none": "no data for instant fuel use - the logbook still counts it from fill-ups",
        "fuel_now": "Instant fuel use: {method}",
        "cycle": "Dashboard cycle: about {ms} ms -> about {rate} refreshes/s",
        "codes": "FAULT CODES (read only)",
        "no_codes": "no stored codes",
        "saved": "Report saved: {path}",
        "parameters": {
            "speed": "speed",
            "rpm": "engine speed",
            "coolant": "coolant temperature",
            "voltage": "voltage from the ECU (without it the dashboard uses the adapter's reading)",
            "load": "engine load",
            "throttle": "throttle position",
            "maf": "air flow (instant fuel use)",
            "fuel_level": "fuel level",
            "stft": "short-term fuel trim (STFT)",
            "ltft": "long-term fuel trim (LTFT)",
            "map": "manifold pressure (stands in for MAF)",
            "iat": "air temperature (for the MAP method)",
        },
    },
}


def system_lang():
    """Jezyk systemu: polski dla polskiego, angielski dla kazdego innego."""
    name = next((os.environ[k] for k in ("LC_ALL", "LC_MESSAGES", "LANG") if os.environ.get(k)), None)
    if name is None:
        locale.setlocale(locale.LC_CTYPE, "")
        name = locale.getlocale(locale.LC_CTYPE)[0] or ""  # Windows: "Polish_Poland"
    return "pl" if name.lower().startswith(("pl", "polish")) else "en"


def parse_args(argv=None):
    # --lang decyduje tez o jezyku pomocy, wiec trzeba go znac przed zbudowaniem reszty opcji.
    lang = {"choices": ("pl", "en"), "default": system_lang()}
    first = argparse.ArgumentParser(add_help=False)
    first.add_argument("--lang", **lang)
    t = TEXTS[first.parse_known_args(argv)[0].lang]
    ap = argparse.ArgumentParser(description=t["about"], formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--port", help=t["help_port"])
    ap.add_argument("--baud", type=int, help=t["help_baud"])
    ap.add_argument("--repeat", type=int, default=3, help=t["help_repeat"])
    ap.add_argument("--out", default="pids_report.json", help=t["help_out"])
    ap.add_argument("--dtc", action="store_true", help=t["help_dtc"])
    ap.add_argument("--lang", **lang, help=t["help_lang"])
    return ap.parse_args(argv)


def main():
    args = parse_args()
    t = TEXTS[args.lang]
    try:
        import obd
    except ImportError:
        print(t["no_library"])
        return 1

    print(t["connecting"])
    conn = obd.OBD(args.port, baudrate=args.baud) if args.baud else obd.OBD(args.port)
    if not conn.is_connected():
        print(t["not_connected"].format(status=conn.status()))
        print(t["check"])
        return 2

    report = {
        "status": str(conn.status()),
        "port": conn.port_name(),
        "protocol": conn.protocol_name(),
        "protocol_id": conn.protocol_id(),
        "parameters": [],
    }
    print(t["connected"].format(**report) + "\n")

    # Tylko tryb 01 (dane na zywo); pomijamy "PIDS_*" - to listy obslugiwanych PID-ow.
    cmds = sorted(
        (c for c in conn.supported_commands if c.command[:2] == b"01" and not c.name.startswith("PIDS_")),
        key=lambda c: c.command,
    )
    print(t["found"].format(count=len(cmds), repeat=args.repeat) + "\n")
    print(f"{'PID':<5} {t['col_name']:<28} {t['col_value']:<22} {t['col_time']:>7}")
    print("-" * 66)

    latency = {}
    for cmd in cmds:
        times, value = [], None
        for _ in range(max(1, args.repeat)):
            start = time.perf_counter()
            r = conn.query(cmd)
            times.append((time.perf_counter() - start) * 1000)
            if not r.is_null():
                value = str(r.value)
        ms = round(statistics.median(times))
        latency[cmd.name] = ms
        ok = value is not None
        report["parameters"].append(
            {
                "pid": cmd.command[2:].decode(),
                "name": cmd.name,
                "desc": cmd.desc,
                "value": value,
                "responds": ok,
                "median_ms": ms,
            }
        )
        print(f"{cmd.command[2:].decode():<5} {cmd.name:<28} {(value or t['no_answer']):<22} {ms:>5}ms")

    names = {p["name"] for p in report["parameters"] if p["responds"]}
    print(f"\n=== {t['summary']} ===")
    summary = {}
    for key, name in DASHBOARD.items():
        have = name in names
        summary[key] = have
        print(f"  [{'x' if have else ' '}] {key:<9} {t['parameters'][key]}")
    report["dashboard"] = summary

    if summary["maf"]:
        fuel = t["fuel_maf"]
    elif summary["map"] and summary["iat"]:
        fuel = t["fuel_map"]
    else:
        fuel = t["fuel_none"]
    print("\n" + t["fuel_now"].format(method=fuel))
    report["fuel_method"] = fuel

    # Dashboard czyta SPEED, RPM i MAF w kazdym cyklu, a pozostale parametry po jednym na cykl.
    fast = [n for n in ("SPEED", "RPM", "MAF") if n in names]
    slow = [
        DASHBOARD[k] for k in ("coolant", "voltage", "load", "throttle", "fuel_level", "stft", "ltft") if summary[k]
    ]
    cycle = sum(latency.get(n, 0) for n in fast) + (
        round(sum(latency.get(n, 0) for n in slow) / len(slow)) if slow else 0
    )
    if cycle:
        print(t["cycle"].format(ms=cycle, rate=round(1000 / cycle, 1)))
        report["dashboard_cycle_ms"] = cycle

    if args.dtc:
        print(f"\n=== {t['codes']} ===")
        r = conn.query(obd.commands.GET_DTC)
        dtcs = [] if r.is_null() else [{"code": c, "desc": d} for c, d in r.value]
        report["dtc"] = dtcs
        print("\n".join(f"  {d['code']}  {d['desc']}" for d in dtcs) if dtcs else f"  {t['no_codes']}")

    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print("\n" + t["saved"].format(path=args.out))
    conn.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
