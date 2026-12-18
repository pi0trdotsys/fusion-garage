import types

import pytest

from app import trip as trip_module
from app.obd.source import SimulatedSource, lph_from_maf


@pytest.fixture
def clock(monkeypatch):
    t = [1000.0]
    monkeypatch.setattr(trip_module, "time", types.SimpleNamespace(monotonic=lambda: t[0]))
    return t


def sample(speed=36, lph=3.6, rpm=2000, voltage=14.0):
    return {"speed": speed, "fuel_lph": lph, "rpm": rpm, "voltage": voltage}


def test_integrates_distance_fuel_and_time(clock):
    tr = trip_module.Trip()
    tr.update(sample())  # pierwsza próbka tylko ustawia punkt odniesienia
    clock[0] += 1.0
    out = tr.update(sample(), price_per_l=6.0)
    assert out["trip_km"] == 0.0  # 0,01 km po zaokrągleniu do 0,1
    assert tr.km == pytest.approx(0.01)  # 36 km/h * 1 s
    assert tr.liters == pytest.approx(0.001)  # 3.6 l/h * 1 s
    assert tr.engine_s == pytest.approx(1.0)
    assert out["trip_cost"] == pytest.approx(0.01, abs=0.005)


def test_long_gap_between_samples_is_capped(clock):
    tr = trip_module.Trip()
    tr.update(sample())
    clock[0] += 60.0  # adapter milczał minutę
    tr.update(sample())
    assert tr.engine_s == pytest.approx(trip_module.MAX_DT)


def test_new_trip_after_long_pause(clock):
    tr = trip_module.Trip()
    tr.update(sample())
    clock[0] += 1.0
    tr.update(sample())
    assert tr.km > 0
    clock[0] += trip_module.NEW_TRIP_AFTER + 1
    tr.update(sample())
    assert tr.km == 0


def test_tracks_minimum_voltage_and_ignores_missing_values(clock):
    tr = trip_module.Trip()
    for v in (14.1, 9.8, None, 13.9):
        tr.update(sample(voltage=v))
        clock[0] += 1.0
    assert tr.vmin == 9.8


def test_average_needs_some_distance_first(clock):
    tr = trip_module.Trip()
    tr.update(sample())
    clock[0] += 1.0
    assert tr.update(sample())["trip_avg"] is None


def test_fuel_flow_from_maf():
    # 10 g/s powietrza / 14,7 (AFR) / 745 g/l * 3600 s
    assert lph_from_maf(10) == pytest.approx(3.287, abs=0.001)


def test_simulator_exposes_every_dashboard_key():
    data = SimulatedSource().read()
    for key in (
        "speed",
        "rpm",
        "coolant",
        "voltage",
        "load",
        "throttle",
        "fuel_lph",
        "fuel_l100",
        "fuel_level",
        "stft",
        "ltft",
    ):
        assert key in data
