"""Komunikaty serwera i nagłówki CSV po polsku i angielsku. Teksty stron są w static/i18n.js."""

TEXTS = {
    "pl": {
        "not_found": "Nie znaleziono wpisu",
        "obd_retrying": "Brak polaczenia z adapterem OBD (ponawiam)",
        "obd_no_connection": "Nie mozna polaczyc sie z adapterem OBD",
    },
    "en": {
        "not_found": "Entry not found",
        "obd_retrying": "No connection to the OBD adapter (retrying)",
        "obd_no_connection": "Cannot connect to the OBD adapter",
    },
}

CSV_COLUMNS = {
    "pl": ["data", "przebieg_km", "dystans_km", "paliwo_l", "spalanie_l_100km", "koszt_zl", "koszt_zl_100km"],
    "en": ["date", "odometer_km", "distance_km", "fuel_l", "consumption_l_100km", "cost_pln", "cost_pln_100km"],
}


class SourceError(RuntimeError):
    """Błąd źródła danych: `key` to klucz w TEXTS, a jego treść dobiera się przy odpowiedzi."""

    def __init__(self, key: str):
        super().__init__(TEXTS["en"][key])
        self.key = key


def lang_of(accept_language: str | None) -> str:
    """Polski, gdy jest pierwszym językiem przeglądarki, w każdym innym wypadku angielski."""
    return "pl" if (accept_language or "").strip().lower().startswith("pl") else "en"
