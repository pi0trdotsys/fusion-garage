"""Oba języki mają komplet tekstów, a nazwy zapisane w dzienniku się nie zmieniają."""

import importlib.util
import json
import re
from pathlib import Path

import pytest
from conftest import add_fuel

from app import db, i18n, main

ROOT = Path(__file__).parent.parent
STATIC = ROOT / "app" / "static"
POLISH = re.compile("[ąćęłńóśźżĄĆĘŁŃÓŚŹŻ]")

spec = importlib.util.spec_from_file_location("scan_pids", ROOT / "tools" / "scan_pids.py")
scan_pids = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scan_pids)

I18N_JS = (STATIC / "i18n.js").read_text(encoding="utf-8")
PAGE_TEXTS = json.loads(re.search(r"/\* teksty: początek \*/(.*)/\* teksty: koniec \*/", I18N_JS, re.S)[1])
CSV_TEXTS = {lang: dict(enumerate(names)) for lang, names in i18n.CSV_COLUMNS.items()}


def flat(texts, prefix=""):
    for key, value in texts.items():
        if isinstance(value, dict):
            yield from flat(value, f"{prefix}{key}.")
        else:
            yield f"{prefix}{key}", value


@pytest.mark.parametrize(
    "texts", [PAGE_TEXTS, i18n.TEXTS, CSV_TEXTS, scan_pids.TEXTS], ids=["www", "api", "csv", "cli"]
)
def test_both_languages_are_complete(texts):
    assert set(texts) == {"pl", "en"}
    pl, en = dict(flat(texts["pl"])), dict(flat(texts["en"]))
    assert pl.keys() == en.keys()
    for key in pl:
        assert pl[key].strip() and en[key].strip(), key
        params = [sorted(re.findall(r"\{(\w+)\}", text[key])) for text in (pl, en)]
        assert params[0] == params[1], key
        assert not POLISH.search(en[key]), key


def code(name):
    """Plik strony bez komentarzy i bez słownika."""
    text = (STATIC / name).read_text(encoding="utf-8")
    text = re.sub(r"/\*.*?\*/|<!--.*?-->", "", text, flags=re.S)
    return re.sub(r"(^|\s)//.*", "", text)


@pytest.mark.parametrize("name", ["index.html", "dashboard.html"])
def test_pages_take_every_text_from_the_dictionary(name):
    page = code(name)
    assert not POLISH.findall(page)
    used = set(re.findall(r'data-t(?:-label)?="(\w+)"', page)) | set(re.findall(r"\bt\('(\w+)'", page))
    assert used and used <= PAGE_TEXTS["en"].keys()


def test_no_unused_texts():
    everything = code("index.html") + code("dashboard.html") + I18N_JS.split("teksty: koniec")[1]
    assert [k for k in PAGE_TEXTS["en"] if not re.search(rf"""["']{k}["']""", everything)] == []


def test_reminder_names_in_the_database_stay_the_same(client):
    """Serwis łączy się z przypomnieniem po nazwie, więc nazwy z dotychczasowych dzienników muszą zostać."""
    names = ["Wymiana oleju i filtra", "Filtr powietrza", "Swiece zaplonowe", "Plyn hamulcowy", "Przeglad techniczny"]
    assert [kind for kind, _, _ in db.DEFAULT_REMINDERS] == names
    assert [r["kind"] for r in client.get("/api/reminders").json()] == names
    kinds = re.search(r"const KINDS = \{(.*?)\};", I18N_JS, re.S)[1]
    assert re.findall(r"'([^']+)': '\w+'", kinds) == names


def test_backup_made_before_the_change_loads_unchanged(client):
    old = {
        "version": 1,
        "exported": "2026-12-01T10:00:00",
        "fuel": [
            {"date": "2026-11-15", "odometer": 1, "liters": 30.5, "total_cost": 190, "full_tank": True, "note": "Łódź"}
        ],
        "service": [{"date": "2026-09-12", "odometer": 1, "kind": "Swiece zaplonowe", "cost": 90, "note": "żółte"}],
    }
    assert client.post("/api/import", json=old, headers={"Accept-Language": "en"}).json()["added"] == {
        "fuel": 1,
        "service": 1,
    }
    new = client.get("/api/export", headers={"Accept-Language": "en"}).json()
    assert (new["fuel"], new["service"]) == (old["fuel"], old["service"])


def test_english_csv(client):
    add_fuel(client, "2026-11-01", 100000, 38, 240)
    add_fuel(client, "2026-11-15", 100500, 30, 190)
    r = client.get("/api/export/consumption.csv", params={"lang": "en"})
    assert r.content.startswith(b"\xef\xbb\xbf")
    assert 'filename="consumption-' in r.headers["content-disposition"]
    assert r.content.decode("utf-8-sig").splitlines() == [
        "date,odometer_km,distance_km,fuel_l,consumption_l_100km,cost_pln,cost_pln_100km",
        "2026-11-15,100500,500,30.00,6.00,190.00,38.00",
    ]


@pytest.mark.parametrize(
    ("header", "missing", "offline"),
    [
        ("pl-PL,pl;q=0.9,en;q=0.8", "Nie znaleziono wpisu", "Nie mozna polaczyc sie z adapterem OBD"),
        ("en-GB,en;q=0.9,pl;q=0.8", "Entry not found", "Cannot connect to the OBD adapter"),
        ("de", "Entry not found", "Cannot connect to the OBD adapter"),
    ],
)
def test_server_answers_in_the_language_of_the_page(client, monkeypatch, header, missing, offline):
    def read():
        raise i18n.SourceError("obd_no_connection")

    monkeypatch.setattr(main.source, "read", read)
    headers = {"Accept-Language": header}
    assert client.delete("/api/fuel/999999", headers=headers).json()["detail"] == missing
    r = client.get("/api/live", headers=headers)
    assert (r.status_code, r.json()["detail"]) == (503, offline)


@pytest.mark.parametrize(
    ("env", "lang"), [("pl_PL.UTF-8", "pl"), ("Polish_Poland.1250", "pl"), ("de_DE.UTF-8", "en"), ("C", "en")]
)
def test_scan_tool_follows_the_system_language(monkeypatch, env, lang):
    monkeypatch.delenv("LC_MESSAGES", raising=False)
    monkeypatch.setenv("LC_ALL", env)
    assert scan_pids.parse_args([]).lang == lang
    assert scan_pids.parse_args(["--lang", "pl"]).lang == "pl"


def test_scan_tool_describes_every_dashboard_parameter():
    assert scan_pids.TEXTS["pl"]["parameters"].keys() == scan_pids.DASHBOARD.keys()
