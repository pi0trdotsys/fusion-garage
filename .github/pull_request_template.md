## Co i dlaczego

<!-- krótko: co zmienia PR i po co -->

## Przed scaleniem

- [ ] Kontrola (`Kontrola`) na tym PR jest **zielona**: `ruff check`, `ruff format --check`, `pytest`.
- [ ] Lokalnie: `ruff format . && ruff check . && pytest`
- [ ] Zmiana dotyka odczytu z auta (`app/obd/`)? Sprawdzona na prawdziwym adapterze albo opisana jako niesprawdzona.
- [ ] Zmiana dotyka wyglądu dashboardu? Zrzut ekranu w 480×320 w opisie PR.
