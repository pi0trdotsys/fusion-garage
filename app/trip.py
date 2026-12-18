"""Running trip counters, integrated from live samples (speed, fuel flow, voltage)."""

import time

MAX_DT = 2.0  # s; a longer gap between samples is not integrated
NEW_TRIP_AFTER = 1800  # s without any sample (car off) starts a new trip
ENGINE_ON_RPM = 300


class Trip:
    def __init__(self):
        self.reset()

    def reset(self):
        self.km = 0.0
        self.liters = 0.0
        self.engine_s = 0.0
        self.vmin = None
        self.last = None

    def update(self, d: dict, price_per_l=None) -> dict:
        now = time.monotonic()
        if self.last is not None and now - self.last > NEW_TRIP_AFTER:
            self.reset()
        if self.last is not None:
            dt = min(now - self.last, MAX_DT)
            if (d.get("rpm") or 0) > ENGINE_ON_RPM:
                self.engine_s += dt
            self.km += (d.get("speed") or 0) * dt / 3600
            if d.get("fuel_lph") is not None:
                self.liters += d["fuel_lph"] * dt / 3600
        self.last = now

        v = d.get("voltage")
        if v:
            self.vmin = v if self.vmin is None else min(self.vmin, v)

        return {
            "trip_km": round(self.km, 1),
            "trip_l": round(self.liters, 2),
            "trip_avg": round(self.liters / self.km * 100, 1) if self.km >= 0.3 else None,
            "trip_cost": round(self.liters * price_per_l, 2) if price_per_l else None,
            "trip_min": round(self.engine_s / 60),
            "voltage_min": self.vmin,
        }
