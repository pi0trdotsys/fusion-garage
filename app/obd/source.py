"""Live data sources for the dashboard.

SimulatedSource works anywhere (no hardware needed).
ObdSource talks to an ELM327 adapter via python-obd (pip install obd).
Pick with env FUSION_SOURCE=sim|obd (default: sim), port with FUSION_OBD_PORT.

Every source returns the same keys (None = not available):
speed km/h, rpm, coolant C, voltage V, load %, throttle %,
fuel_l100 (instant, only while moving), fuel_lph (instant, always),
fuel_level %, stft %, ltft %.
"""

import math
import os
import time

# petrol: stoichiometric AFR ~14.7, density ~745 g/l
AFR = 14.7
DENSITY = 745.0


def lph_from_maf(maf_gs):
    return maf_gs / AFR / DENSITY * 3600


class SimulatedSource:
    name = "sim"

    def __init__(self):
        self.t0 = time.time()

    def read(self) -> dict:
        t = time.time() - self.t0
        speed = max(0, 50 + 40 * math.sin(t / 15))
        rpm = 800 + speed * 32 + 150 * math.sin(t)
        lph = 0.9 + speed * 0.09 + 0.3 * math.sin(t / 2)
        return {
            "source": self.name,
            "speed": round(speed),
            "rpm": round(rpm),
            "coolant": round(min(90, 40 + t * 1.5)),
            "voltage": round(14.0 + 0.2 * math.sin(t / 3), 1),
            "load": round(25 + speed / 3),
            "throttle": round(10 + speed / 4),
            "fuel_lph": round(lph, 1),
            "fuel_l100": round(lph / speed * 100, 1) if speed > 3 else None,
            "fuel_level": round(max(0, 62 - t / 120), 0),
            "stft": round(2.5 * math.sin(t / 4), 1),
            "ltft": round(3.0 + 0.5 * math.sin(t / 30), 1),
        }


class ObdSource:
    """Connects lazily and reconnects, so the app starts even with the car off.

    Speed, rpm and MAF are read on every call (they drive the trip maths);
    the slower-changing values are read one per call, round-robin.
    """

    name = "obd"
    RETRY_S = 5
    # key -> command names to try, first one the car supports wins
    SLOW = [
        ("coolant", ("COOLANT_TEMP",)),
        ("voltage", ("CONTROL_MODULE_VOLTAGE", "ELM_VOLTAGE")),
        ("load", ("ENGINE_LOAD",)),
        ("throttle", ("THROTTLE_POS",)),
        ("fuel_level", ("FUEL_LEVEL",)),
        ("stft", ("SHORT_FUEL_TRIM_1",)),
        ("ltft", ("LONG_FUEL_TRIM_1",)),
    ]

    def __init__(self, port=None):
        self.port = port or os.environ.get("FUSION_OBD_PORT")
        self.conn = None
        self.obd = None
        self._last_try = 0.0
        self._slow = {k: None for k, _ in self.SLOW}
        self._i = 0

    def _ensure(self):
        if self.conn is not None and self.conn.is_connected():
            return
        if time.time() - self._last_try < self.RETRY_S:
            raise RuntimeError("Brak polaczenia z adapterem OBD (ponawiam)")
        self._last_try = time.time()
        import obd  # lazy: the simulator needs no extra deps

        self.obd = obd
        self.conn = obd.OBD(self.port)
        if not self.conn.is_connected():
            raise RuntimeError("Nie mozna polaczyc sie z adapterem OBD")

    def _val(self, cmd, unit=None):
        r = self.conn.query(cmd)
        if r.is_null():
            return None
        v = r.value
        if unit is not None:
            v = v.to(unit)
        return round(v.magnitude, 1)

    def _first(self, names):
        for n in names:
            cmd = getattr(self.obd.commands, n, None)
            if cmd is None:
                continue
            v = self._val(cmd)
            if v is not None:
                return v
        return None

    def read(self) -> dict:
        self._ensure()
        c = self.obd.commands
        speed = self._val(c.SPEED, "kph")
        rpm = self._val(c.RPM)
        maf = self._val(c.MAF)  # g/s

        key, names = self.SLOW[self._i % len(self.SLOW)]
        self._i += 1
        self._slow[key] = self._first(names)

        lph = round(lph_from_maf(maf), 1) if maf is not None else None
        return {
            "source": self.name,
            "speed": speed,
            "rpm": rpm,
            "fuel_lph": lph,
            "fuel_l100": round(lph / speed * 100, 1) if lph is not None and speed and speed > 3 else None,
            **self._slow,
        }


def make_source():
    if os.environ.get("FUSION_SOURCE", "sim") == "obd":
        return ObdSource()
    return SimulatedSource()
