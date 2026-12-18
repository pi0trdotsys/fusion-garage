import os
import tempfile

# Baza testowa musi być wskazana PRZED importem aplikacji (ścieżka czytana przy imporcie).
os.environ["FUSION_DB"] = os.path.join(tempfile.mkdtemp(prefix="fusion-test-"), "test.db")
os.environ["FUSION_SOURCE"] = "sim"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app import db, main  # noqa: E402


@pytest.fixture
def client():
    with db.conn() as c:
        c.execute("DELETE FROM fuel")
        c.execute("DELETE FROM service")
    main._price.update(at=None, value=None)
    main.trip.reset()
    return TestClient(main.app)


def add_fuel(client, d, odo, liters, cost, full=True, note=""):
    r = client.post(
        "/api/fuel",
        json={"date": d, "odometer": odo, "liters": liters, "total_cost": cost, "full_tank": full, "note": note},
    )
    assert r.status_code == 201, r.text
    return r.json()["id"]
