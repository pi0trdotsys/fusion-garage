from app.main import consumption_series


def fill(odo, liters, cost, full=True, d="2026-01-01"):
    return {"date": d, "odometer": odo, "liters": liters, "total_cost": cost, "full_tank": full}


def test_two_full_tanks_give_one_stretch():
    s = consumption_series([fill(1000, 40, 250), fill(1500, 30, 190)])
    assert len(s) == 1
    assert s[0]["km"] == 500
    assert s[0]["liters"] == 30
    assert s[0]["l100"] == 6.0
    assert s[0]["cost100"] == 38.0


def test_partial_fills_are_added_to_the_next_full_one():
    rows = [fill(1000, 40, 250), fill(1200, 20, 120, full=False), fill(1500, 20, 130)]
    (stretch,) = consumption_series(rows)
    assert stretch["km"] == 500
    assert stretch["liters"] == 40
    assert stretch["l100"] == 8.0
    assert stretch["cost"] == 250
    assert stretch["cost100"] == 50.0


def test_input_order_does_not_matter():
    rows = [fill(1500, 30, 190), fill(1000, 40, 250)]
    assert consumption_series(rows)[0]["l100"] == 6.0


def test_nothing_to_compare_yet():
    assert consumption_series([]) == []
    assert consumption_series([fill(1000, 40, 250)]) == []
    # bez pełnego baku na starcie nie ma od czego liczyć
    assert consumption_series([fill(1000, 20, 120, full=False), fill(1500, 30, 190, full=False)]) == []
