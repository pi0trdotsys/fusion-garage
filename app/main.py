import csv
import io
import os
import time
from datetime import date, datetime
from typing import Annotated, Literal

from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import db
from .i18n import CSV_COLUMNS, TEXTS, SourceError, lang_of
from .obd.source import make_source
from .trip import Trip

HERE = os.path.dirname(__file__)
app = FastAPI(title="Fusion Garage")
db.init()
source = make_source()

AcceptLanguage = Annotated[str | None, Header()]


class Fuel(BaseModel):
    date: date
    odometer: int = Field(ge=0)
    liters: float = Field(gt=0)
    total_cost: float = Field(ge=0)
    full_tank: bool = True
    note: str = ""


class Service(BaseModel):
    date: date
    odometer: int = Field(ge=0)
    kind: str = Field(min_length=1)
    cost: float = Field(ge=0, default=0)
    note: str = ""


def _rows(table: str, order: str = "date DESC, odometer DESC"):
    with db.conn() as c:
        return [dict(r) for r in c.execute(f"SELECT * FROM {table} ORDER BY {order}")]


def _delete(table: str, item_id: int, accept_language: str | None):
    with db.conn() as c:
        cur = c.execute(f"DELETE FROM {table} WHERE id=?", (item_id,))
        if cur.rowcount == 0:
            raise HTTPException(404, TEXTS[lang_of(accept_language)]["not_found"])
    return {"ok": True}


@app.get("/api/fuel")
def list_fuel():
    return _rows("fuel")


@app.post("/api/fuel", status_code=201)
def add_fuel(f: Fuel):
    with db.conn() as c:
        cur = c.execute(
            "INSERT INTO fuel(date, odometer, liters, total_cost, full_tank, note) VALUES (?,?,?,?,?,?)",
            (f.date.isoformat(), f.odometer, f.liters, f.total_cost, int(f.full_tank), f.note),
        )
        return {"id": cur.lastrowid}


@app.delete("/api/fuel/{item_id}")
def delete_fuel(item_id: int, accept_language: AcceptLanguage = None):
    return _delete("fuel", item_id, accept_language)


@app.get("/api/service")
def list_service():
    return _rows("service")


@app.post("/api/service", status_code=201)
def add_service(s: Service):
    with db.conn() as c:
        cur = c.execute(
            "INSERT INTO service(date, odometer, kind, cost, note) VALUES (?,?,?,?,?)",
            (s.date.isoformat(), s.odometer, s.kind.strip(), s.cost, s.note),
        )
        return {"id": cur.lastrowid}


@app.delete("/api/service/{item_id}")
def delete_service(item_id: int, accept_language: AcceptLanguage = None):
    return _delete("service", item_id, accept_language)


class ImportData(BaseModel):
    fuel: list[Fuel] = []
    service: list[Service] = []


@app.get("/api/export")
def export_journal():
    """The whole journal as one JSON file - a backup that lives outside the car."""
    fuel = [{k: v for k, v in r.items() if k != "id"} for r in _rows("fuel", "date, odometer")]
    for r in fuel:
        r["full_tank"] = bool(r["full_tank"])
    service = [{k: v for k, v in r.items() if k != "id"} for r in _rows("service", "date, odometer")]
    name = f"fusion-garage-{date.today().isoformat()}.json"
    return JSONResponse(
        {"version": 1, "exported": datetime.now().isoformat(timespec="seconds"), "fuel": fuel, "service": service},
        headers={"Content-Disposition": f'attachment; filename="{name}"'},
    )


@app.post("/api/import")
def import_journal(data: ImportData):
    """Adds entries from an export; entries already in the journal are skipped, nothing is deleted."""
    added = {"fuel": 0, "service": 0}
    skipped = {"fuel": 0, "service": 0}
    with db.conn() as c:
        for f in data.fuel:
            dup = c.execute(
                "SELECT 1 FROM fuel WHERE date=? AND odometer=? AND liters=?",
                (f.date.isoformat(), f.odometer, f.liters),
            ).fetchone()
            if dup:
                skipped["fuel"] += 1
                continue
            c.execute(
                "INSERT INTO fuel(date, odometer, liters, total_cost, full_tank, note) VALUES (?,?,?,?,?,?)",
                (f.date.isoformat(), f.odometer, f.liters, f.total_cost, int(f.full_tank), f.note),
            )
            added["fuel"] += 1
        for s in data.service:
            dup = c.execute(
                "SELECT 1 FROM service WHERE date=? AND odometer=? AND kind=?",
                (s.date.isoformat(), s.odometer, s.kind.strip()),
            ).fetchone()
            if dup:
                skipped["service"] += 1
                continue
            c.execute(
                "INSERT INTO service(date, odometer, kind, cost, note) VALUES (?,?,?,?,?)",
                (s.date.isoformat(), s.odometer, s.kind.strip(), s.cost, s.note),
            )
            added["service"] += 1
    return {"added": added, "skipped": skipped}


def consumption_series(fuel_rows):
    """One entry per stretch between consecutive full-tank fills (partial fills in between are added up)."""
    rows = sorted(fuel_rows, key=lambda r: r["odometer"])
    anchor = None
    liters = 0.0
    cost = 0.0
    out = []
    for r in rows:
        if anchor is not None:
            liters += r["liters"]
            cost += r["total_cost"]
        if r["full_tank"]:
            if anchor is not None and r["odometer"] > anchor["odometer"]:
                km = r["odometer"] - anchor["odometer"]
                out.append(
                    {
                        "date": r["date"],
                        "odometer": r["odometer"],
                        "km": km,
                        "liters": round(liters, 2),
                        "cost": round(cost, 2),
                        "l100": round(liters / km * 100, 2),
                        "cost100": round(cost / km * 100, 2),
                    }
                )
            anchor = r
            liters = 0.0
            cost = 0.0
    return out


@app.get("/api/export/consumption.csv")
def export_consumption_csv(excel: bool = True, lang: Literal["pl", "en"] = "pl"):
    """Consumption per stretch between full tanks as CSV.

    excel=true (default): `;` separator, decimal comma, UTF-8 BOM - opens correctly in Polish Excel.
    excel=false: classic `,` separator, decimal point, no BOM.
    lang=en: English column names; with excel=true also `,` and a decimal point, as English Excel expects.
    """
    polish_excel = excel and lang == "pl"
    sep = ";" if polish_excel else ","

    def num(x):
        s = f"{x:.2f}"
        return s.replace(".", ",") if polish_excel else s

    buf = io.StringIO()
    w = csv.writer(buf, delimiter=sep, lineterminator="\r\n")
    w.writerow(CSV_COLUMNS[lang])
    for s in consumption_series(_rows("fuel")):
        w.writerow(
            [s["date"], s["odometer"], s["km"], num(s["liters"]), num(s["l100"]), num(s["cost"]), num(s["cost100"])]
        )
    body = ("\ufeff" if excel else "") + buf.getvalue()
    name = f"{'spalanie' if lang == 'pl' else 'consumption'}-{date.today().isoformat()}.csv"
    return Response(
        body, media_type="text/csv; charset=utf-8", headers={"Content-Disposition": f'attachment; filename="{name}"'}
    )


@app.get("/api/stats")
def stats():
    fuel = _rows("fuel")
    service = _rows("service")
    series = consumption_series(fuel)
    odo_values = [r["odometer"] for r in fuel + service]
    total_fuel = sum(r["total_cost"] for r in fuel)
    total_service = sum(r["cost"] for r in service)
    # Koszt na km liczymy tylko dla okresu objętego tankowaniami: od pierwszego do ostatniego. Pierwsze tankowanie
    # płaci za kilometry sprzed dziennika, więc go pomijamy, a serwis spoza tego zakresu nie wlicza się wcale.
    fuel_odo = sorted(r["odometer"] for r in fuel)
    km_span = fuel_odo[-1] - fuel_odo[0] if len(fuel_odo) > 1 else 0
    lo, hi = (fuel_odo[0], fuel_odo[-1]) if fuel_odo else (0, 0)
    span_cost = sum(r["total_cost"] for r in fuel if r["odometer"] > lo) + sum(
        r["cost"] for r in service if lo < r["odometer"] <= hi
    )
    avg = round(sum(s["l100"] * s["km"] for s in series) / sum(s["km"] for s in series), 2) if series else None
    return {
        "odometer": max(odo_values) if odo_values else None,
        "avg_l100": avg,
        "last_l100": series[-1]["l100"] if series else None,
        "series": series,
        "total_fuel_cost": round(total_fuel, 2),
        "total_service_cost": round(total_service, 2),
        "cost_per_km": round(span_cost / km_span, 2) if km_span else None,
    }


def _months_between(a: date, b: date) -> int:
    return (b.year - a.year) * 12 + (b.month - a.month)


@app.get("/api/reminders")
def reminders():
    today = date.today()
    with db.conn() as c:
        rems = [dict(r) for r in c.execute("SELECT * FROM reminder")]
        services = [dict(r) for r in c.execute("SELECT * FROM service ORDER BY odometer DESC")]
        odo_rows = c.execute(
            "SELECT MAX(o) FROM (SELECT MAX(odometer) o FROM fuel UNION ALL SELECT MAX(odometer) FROM service)"
        ).fetchone()
    odo = odo_rows[0]
    out = []
    for r in rems:
        last = next((s for s in services if s["kind"].lower() == r["kind"].lower()), None)
        item = {
            **r,
            "last_odometer": None,
            "last_date": None,
            "km_left": None,
            "months_left": None,
            "status": "unknown",
        }
        if last:
            last_date = datetime.strptime(last["date"], "%Y-%m-%d").date()
            item["last_odometer"], item["last_date"] = last["odometer"], last["date"]
            status = "ok"
            if r["every_km"] and odo is not None:
                item["km_left"] = last["odometer"] + r["every_km"] - odo
                if item["km_left"] < 0:
                    status = "overdue"
                elif item["km_left"] < 1000 and status == "ok":
                    status = "soon"
            if r["every_months"]:
                item["months_left"] = r["every_months"] - _months_between(last_date, today)
                if item["months_left"] < 0:
                    status = "overdue"
                elif item["months_left"] <= 1 and status == "ok":
                    status = "soon"
            item["status"] = status
        out.append(item)
    return out


trip = Trip()
_price = {"at": None, "value": None}  # at = kiedy ostatnio odczytano cenę (None = jeszcze nie)


def fuel_price():
    """PLN per liter from the latest fill-up in the journal (cached for a minute)."""
    # monotonic() liczy od startu systemu, więc 0.0 nie może robić za "nigdy" (tuż po starcie RPi jest < 60 s)
    if _price["at"] is None or time.monotonic() - _price["at"] > 60:
        with db.conn() as c:
            row = c.execute("SELECT total_cost, liters FROM fuel ORDER BY date DESC, odometer DESC LIMIT 1").fetchone()
        _price["value"] = row["total_cost"] / row["liters"] if row and row["liters"] else None
        if _price["value"] is not None:  # no fill-up yet: look again next time, not in a minute
            _price["at"] = time.monotonic()
    return _price["value"]


@app.get("/api/live")
def live(accept_language: AcceptLanguage = None):
    try:
        d = source.read()
    except SourceError as e:
        raise HTTPException(503, TEXTS[lang_of(accept_language)][e.key]) from e
    except Exception as e:  # adapter hiccup must not kill the dashboard
        raise HTTPException(503, str(e)) from e
    d.update(trip.update(d, fuel_price()))
    return d


@app.post("/api/trip/reset")
def trip_reset():
    trip.reset()
    return {"ok": True}


static = os.path.join(HERE, "static")


@app.get("/")
def index():
    return FileResponse(os.path.join(static, "index.html"))


@app.get("/dashboard")
def dashboard():
    return FileResponse(os.path.join(static, "dashboard.html"))


app.mount("/static", StaticFiles(directory=static), name="static")
