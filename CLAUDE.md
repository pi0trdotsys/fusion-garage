# fusion-garage — kontekst projektu

Dziennik auta (tankowania, serwis, spalanie) i dashboard OBD-II na żywo dla Forda Fusiona 1.25 (2008, Europa).
Aplikacja działa na Raspberry Pi 4 (2 GB) z ekranem 3,5″ GPIO/SPI 480×320 i adapterem ELM327 w gnieździe OBD.
Repozytorium prywatne, licencja MIT, właściciel pisze po polsku.

## Komendy

```bash
pip install -r requirements-dev.txt
python -m uvicorn app.main:app --reload     # dziennik: /, dashboard: /dashboard (domyślnie symulator)
ruff format . && ruff check . && pytest     # to samo uruchamia CI
python tools/scan_pids.py --port <port>     # na aucie: co zwraca samochód (tylko odczyt)
```

Zmienne: `FUSION_SOURCE=sim|obd`, `FUSION_OBD_PORT`, `FUSION_DB` (ścieżka bazy SQLite).

## Architektura

- `app/main.py`: API (`/api/fuel`, `/api/service`, `/api/stats`, `/api/reminders`, `/api/live`, eksport JSON i CSV,
  import JSON, `/api/trip/reset`) oraz statyczne strony. `consumption_series` liczy spalanie między pełnymi bakami.
- `app/obd/source.py`: `SimulatedSource` i `ObdSource` z tym samym zestawem kluczy (brak wartości = `None`).
  `ObdSource` łączy się leniwie i ponawia co 5 s, więc serwer wstaje przy zgaszonym aucie. SPEED, RPM i MAF czytane
  w każdym cyklu, reszta po jednym parametrze na cykl.
- `app/trip.py`: przejazd całkowany z próbek `/api/live` (dystans, paliwo, czas, minimum napięcia).
- `app/static/`: `index.html` (dziennik) i `dashboard.html` (dashboard). Bez frameworków i bez budowania.
- `deploy/`, `docs/montaz.md`: wdrożenie na RPi, montaż w aucie. `docs/mount.scad` nie był jeszcze kompilowany.

## Decyzje i zasady

- **Tylko odczyt z auta.** Nic nie zapisujemy do sterowników. Dodając nowe zapytania OBD, używaj wyłącznie komend odczytu.
- **Dashboard bez ozdobników.** Płaski, jeden odcień zieleni na czerni, bez poświaty, linii skanowania, udawanego
  terminala i dopisków. Kolor zmienia się tylko dla wartości poza normą. Właściciel wprost nie chce wyglądu „AI slop”.
- **RPi w trybie tylko do odczytu.** Dziennik leży na osobnej partycji `/data` (`sync`), baza używa
  `journal_mode=DELETE` i `synchronous=FULL`. Dane z OBD i przejazd są tylko w pamięci.
- **Spalanie chwilowe z MAF** (`app/obd/source.py::lph_from_maf`), więc przy hamowaniu silnikiem jest zawyżone.
- **Koszt na km** liczony tylko dla okresu objętego tankowaniami (pierwsze tankowanie pomijane, serwis spoza zakresu
  się nie wlicza).
- UI i komunikaty po polsku i angielsku: teksty stron w `app/static/i18n.js`, serwera w `app/i18n.py`, a brak tekstu w jednym
  języku wykrywa `tests/test_i18n.py`. Nazwy przypomnień w bazie zostają polskie, tłumaczy się je na ekranie. Dane w README i na zrzutach ekranu są fikcyjne.

## Stan i znane luki

- Odczyt z prawdziwego Fusiona nie był testowany. Nie wiadomo, czy auto zwraca poziom paliwa, STFT i LTFT.
- `deploy/setup-readonly.sh` i overlay nie były uruchamiane na RPi (sprawdzona tylko składnia).
- Dziennik ma stary, niebieski wygląd. Dashboard jest już w nowym stylu.
- Testy używają symulatora (`FUSION_SOURCE=sim` ustawiane w `tests/conftest.py`).
