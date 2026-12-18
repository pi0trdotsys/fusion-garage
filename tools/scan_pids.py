#!/usr/bin/env python3
"""Sprawdza, jakie parametry OBD-II (tryb 01) obsluguje Twoj samochod.

TYLKO ODCZYT - skrypt nic nie zapisuje do sterownikow. Uruchom przy wlaczonym
zaplonie (najlepiej na pracujacym silniku, wtedy wartosci sa sensowne).

    pip install obd
    python tools/scan_pids.py                      # autowykrywanie portu
    python tools/scan_pids.py --port /dev/ttyUSB0  # RPi, adapter USB
    python tools/scan_pids.py --port COM5          # Windows
    python tools/scan_pids.py --dtc                # dodatkowo odczyt kodow bledow

Wynik: tabela w konsoli + plik pids_report.json (prosze go wkleic do rozmowy).
"""

import argparse
import json
import statistics
import sys
import time

# Parametry, ktorych uzywa dashboard: klucz -> (nazwa komendy python-obd, opis)
DASHBOARD = {
    "speed": ("SPEED", "predkosc"),
    "rpm": ("RPM", "obroty"),
    "coolant": ("COOLANT_TEMP", "temperatura plynu"),
    "voltage": ("CONTROL_MODULE_VOLTAGE", "napiecie z ECU (gdy brak, dashboard uzyje napiecia z adaptera)"),
    "load": ("ENGINE_LOAD", "obciazenie silnika"),
    "throttle": ("THROTTLE_POS", "przepustnica"),
    "maf": ("MAF", "przeplyw powietrza (spalanie chwilowe)"),
    "fuel_level": ("FUEL_LEVEL", "poziom paliwa"),
    "stft": ("SHORT_FUEL_TRIM_1", "korekta mieszanki krotka (STFT)"),
    "ltft": ("LONG_FUEL_TRIM_1", "korekta mieszanki dluga (LTFT)"),
    "map": ("INTAKE_PRESSURE", "cisnienie w kolektorze (zamiennik MAF)"),
    "iat": ("INTAKE_TEMP", "temperatura powietrza (dla metody MAP)"),
}


def parse_args():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--port", help="port adaptera, np. /dev/ttyUSB0, /dev/rfcomm0, COM5 (domyslnie autowykrywanie)")
    ap.add_argument("--baud", type=int, help="predkosc portu (domyslnie autowykrywanie)")
    ap.add_argument(
        "--repeat", type=int, default=3, help="ile razy odpytac kazdy parametr, by zmierzyc czas (domyslnie 3)"
    )
    ap.add_argument("--out", default="pids_report.json", help="plik raportu JSON")
    ap.add_argument("--dtc", action="store_true", help="odczytaj tez zapisane kody bledow (tylko odczyt)")
    return ap.parse_args()


def main():
    args = parse_args()
    try:
        import obd
    except ImportError:
        print("Brak biblioteki 'obd'. Zainstaluj:  pip install obd")
        return 1

    print("Lacze z adapterem...")
    conn = obd.OBD(args.port, baudrate=args.baud) if args.baud else obd.OBD(args.port)
    if not conn.is_connected():
        print(f"BLAD: brak polaczenia (status: {conn.status()}).")
        print("Sprawdz: zaplon wlaczony? adapter wpiety? poprawny --port? (Linux: ls /dev/ttyUSB* /dev/rfcomm*)")
        return 2

    report = {
        "status": str(conn.status()),
        "port": conn.port_name(),
        "protocol": conn.protocol_name(),
        "protocol_id": conn.protocol_id(),
        "parameters": [],
    }
    print(f"Polaczono: port={report['port']}  protokol={report['protocol']}  ({report['status']})\n")

    # Tylko tryb 01 (dane na zywo); pomijamy "PIDS_*" - to listy obslugiwanych PID-ow.
    cmds = sorted(
        (c for c in conn.supported_commands if c.command[:2] == b"01" and not c.name.startswith("PIDS_")),
        key=lambda c: c.command,
    )
    print(f"Samochod zglasza {len(cmds)} parametrow trybu 01. Odpytuje kazdy {args.repeat}x...\n")
    print(f"{'PID':<5} {'NAZWA':<28} {'WARTOSC':<22} {'CZAS':>7}")
    print("-" * 66)

    latency = {}
    for cmd in cmds:
        times, value = [], None
        for _ in range(max(1, args.repeat)):
            t = time.perf_counter()
            r = conn.query(cmd)
            times.append((time.perf_counter() - t) * 1000)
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
        print(f"{cmd.command[2:].decode():<5} {cmd.name:<28} {(value or '(brak odpowiedzi)'):<22} {ms:>5}ms")

    names = {p["name"] for p in report["parameters"] if p["responds"]}
    print("\n=== PODSUMOWANIE DLA DASHBOARDU ===")
    summary = {}
    for key, (name, desc) in DASHBOARD.items():
        have = name in names
        summary[key] = have
        print(f"  [{'x' if have else ' '}] {key:<9} {desc}")
    report["dashboard"] = summary

    if summary["maf"]:
        fuel = "MAF (dokladna metoda, tak jak w aplikacji)"
    elif summary["map"] and summary["iat"]:
        fuel = "brak MAF, ale jest MAP+IAT -> mozna liczyc metoda speed-density (do dopisania)"
    else:
        fuel = "brak danych do spalania chwilowego - zostaje spalanie z dziennika tankowan"
    print(f"\nSpalanie chwilowe: {fuel}")
    report["fuel_method"] = fuel

    # Dashboard czyta SPEED, RPM i MAF w kazdym cyklu, a pozostale parametry po jednym na cykl.
    fast = [n for n in ("SPEED", "RPM", "MAF") if n in names]
    slow = [
        DASHBOARD[k][0] for k in ("coolant", "voltage", "load", "throttle", "fuel_level", "stft", "ltft") if summary[k]
    ]
    cycle = sum(latency.get(n, 0) for n in fast) + (
        round(sum(latency.get(n, 0) for n in slow) / len(slow)) if slow else 0
    )
    if cycle:
        print(f"Cykl dashboardu: ok. {cycle} ms -> ok. {round(1000 / cycle, 1)} odswiezen/s")
        report["dashboard_cycle_ms"] = cycle

    if args.dtc:
        print("\n=== KODY BLEDOW (tylko odczyt) ===")
        r = conn.query(obd.commands.GET_DTC)
        dtcs = [] if r.is_null() else [{"code": c, "desc": d} for c, d in r.value]
        report["dtc"] = dtcs
        print("\n".join(f"  {d['code']}  {d['desc']}" for d in dtcs) if dtcs else "  brak zapisanych kodow")

    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print(f"\nZapisano raport: {args.out}")
    conn.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
