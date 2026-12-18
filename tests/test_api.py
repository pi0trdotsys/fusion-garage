from datetime import date

import pytest
from conftest import add_fuel

from app import main


def seed(client):
    add_fuel(client, "2026-11-01", 100000, 38, 240)
    add_fuel(client, "2026-11-15", 100500, 30, 190)
    add_fuel(client, "2026-12-01", 101000, 35, 220)


def test_validation_rejects_nonsense(client):
    assert client.post("/api/fuel", json={"date": "x"}).status_code == 422
    bad = {"date": "2026-11-01", "odometer": 1000, "liters": 0, "total_cost": 10}
    assert client.post("/api/fuel", json=bad).status_code == 422


def test_add_list_delete(client):
    fid = add_fuel(client, "2026-11-01", 100000, 38, 240)
    assert [r["id"] for r in client.get("/api/fuel").json()] == [fid]
    assert client.delete(f"/api/fuel/{fid}").status_code == 200
    assert client.delete(f"/api/fuel/{fid}").status_code == 404


def test_stats(client):
    seed(client)
    s = client.get("/api/stats").json()
    assert s["odometer"] == 101000
    assert [p["l100"] for p in s["series"]] == [6.0, 7.0]
    assert s["avg_l100"] == 6.5
    assert s["total_fuel_cost"] == 650.0
    assert s["cost_per_km"] == 0.41  # (190 + 220) zł / 1000 km; pierwsze tankowanie płaci za czas przed dziennikiem


def test_cost_per_km_counts_only_service_inside_the_fuel_period(client):
    seed(client)
    client.post("/api/service", json={"date": "2020-05-20", "odometer": 60000, "kind": "Stary wpis", "cost": 5000})
    client.post("/api/service", json={"date": "2026-11-20", "odometer": 100700, "kind": "Klocki", "cost": 90})
    assert client.get("/api/stats").json()["cost_per_km"] == 0.5  # (410 + 90) zł / 1000 km


def test_csv_export_for_excel(client):
    seed(client)
    r = client.get("/api/export/consumption.csv")
    assert r.status_code == 200
    assert r.headers["content-type"].startswith("text/csv")
    assert "attachment" in r.headers["content-disposition"]
    assert r.content.startswith(b"\xef\xbb\xbf")  # BOM, żeby Excel rozpoznał UTF-8
    lines = r.content.decode("utf-8-sig").splitlines()
    assert lines[0] == "data;przebieg_km;dystans_km;paliwo_l;spalanie_l_100km;koszt_zl;koszt_zl_100km"
    assert lines[1] == "2026-11-15;100500;500;30,00;6,00;190,00;38,00"
    assert lines[2] == "2026-12-01;101000;500;35,00;7,00;220,00;44,00"


def test_csv_export_plain(client):
    seed(client)
    r = client.get("/api/export/consumption.csv", params={"excel": "false"})
    assert not r.content.startswith(b"\xef\xbb\xbf")
    lines = r.text.splitlines()
    assert lines[0].startswith("data,przebieg_km")
    assert lines[1] == "2026-11-15,100500,500,30.00,6.00,190.00,38.00"


def test_csv_export_empty_has_header_only(client):
    lines = client.get("/api/export/consumption.csv").content.decode("utf-8-sig").splitlines()
    assert len(lines) == 1


def test_json_export_import_roundtrip_skips_duplicates(client):
    seed(client)
    client.post(
        "/api/service",
        json={"date": "2026-10-01", "odometer": 99000, "kind": "Wymiana oleju i filtra", "cost": 250},
    )
    backup = client.get("/api/export").json()
    assert len(backup["fuel"]) == 3 and len(backup["service"]) == 1

    # wpis już jest w dzienniku, więc import niczego nie dubluje
    r = client.post("/api/import", json=backup).json()
    assert r["added"] == {"fuel": 0, "service": 0}
    assert r["skipped"] == {"fuel": 3, "service": 1}

    # po wyczyszczeniu dziennika import go odtwarza
    for row in client.get("/api/fuel").json():
        client.delete(f"/api/fuel/{row['id']}")
    r = client.post("/api/import", json=backup).json()
    assert r["added"]["fuel"] == 3
    assert len(client.get("/api/fuel").json()) == 3


def test_import_rejects_broken_file(client):
    assert client.post("/api/import", json={"fuel": [{"date": "x"}]}).status_code == 422


def test_reminders_status(client):
    today = date.today().isoformat()
    add_fuel(client, today, 101000, 35, 220)
    client.post("/api/service", json={"date": today, "odometer": 100000, "kind": "Wymiana oleju i filtra"})
    oil = next(r for r in client.get("/api/reminders").json() if r["kind"] == "Wymiana oleju i filtra")
    assert oil["status"] == "ok"
    assert oil["km_left"] == 14000

    # filtr powietrza co 30 000 km: ostatnio przy 60 000, więc termin minął przy 90 000
    client.post("/api/service", json={"date": today, "odometer": 60000, "kind": "Filtr powietrza"})
    air = next(r for r in client.get("/api/reminders").json() if r["kind"] == "Filtr powietrza")
    assert air["status"] == "overdue"
    assert air["km_left"] == -11000


def test_fuel_price_is_read_right_after_boot(client, monkeypatch):
    """Tuż po starcie systemu monotonic() jest bliskie zeru, a cena litra i tak ma się liczyć."""
    add_fuel(client, "2026-12-01", 101000, 35, 220)
    monkeypatch.setattr(main.time, "monotonic", lambda: 5.0)
    assert main.fuel_price() == pytest.approx(220 / 35)


def test_live_data_and_trip_reset(client):
    add_fuel(client, "2026-12-01", 101000, 35, 220)
    client.get("/api/live")
    d = client.get("/api/live").json()
    for key in ("speed", "rpm", "voltage", "fuel_lph", "trip_km", "trip_l", "trip_cost", "voltage_min"):
        assert key in d
    assert d["trip_cost"] is not None  # cena litra pochodzi z ostatniego tankowania

    assert client.post("/api/trip/reset").json() == {"ok": True}
    assert client.get("/api/live").json()["trip_km"] == 0
