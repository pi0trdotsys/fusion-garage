<div align="center">

<img src="docs/banner.svg" width="100%" alt="">

# Fusion Garage

**Dziennik tankowań i serwisu z dashboardem na żywo dla Forda Fusiona 1.25 z 2008 roku, na Raspberry Pi w samochodzie.**

[🇬🇧 English](README.md) · 🇵🇱 Polski

[![CI](https://github.com/pi0trdotsys/fusion-garage/actions/workflows/ci.yml/badge.svg)](https://github.com/pi0trdotsys/fusion-garage/actions/workflows/ci.yml)
![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![Raspberry Pi 4](https://img.shields.io/badge/Raspberry_Pi-4-A22846?logo=raspberrypi&logoColor=white)
[![Licencja](https://img.shields.io/github/license/pi0trdotsys/fusion-garage)](LICENSE)

[Wypróbuj](#jak-zacząć) · [Montaż w aucie](docs/montaz.md) · [Zgłoś problem](https://github.com/pi0trdotsys/fusion-garage/issues)

</div>

Fusion Garage odpowiada na dwa pytania o starsze auto: ile naprawdę kosztuje jazda i co dzieje się z nim teraz? Dziennik zbiera tankowania, serwis i przypomnienia. Dashboard pokazuje prędkość, obroty, spalanie, bieżący przejazd i akumulator, odświeżane dwa razy na sekundę.

Bez chmury i bez konta. Dane na żywo daje adapter ELM327 w gnieździe OBD-II, a aplikacja niczego do auta nie zapisuje. Bez adaptera działa na symulatorze, więc wszystko sprawdzisz na dowolnym komputerze.

> [!NOTE]
> Odczyt z prawdziwego samochodu nie był jeszcze testowany. [`tools/scan_pids.py`](tools/scan_pids.py) pokaże, które wartości zwraca auto, a brakujące dashboard wyświetla jako `--`.

## Zrzuty ekranu

| Dashboard | Dziennik |
|:---:|:---:|
| <img src="docs/screenshot-dashboard.pl.png" alt="Zielony na czerni dashboard z prędkością, obrotami, spalaniem, przejazdem i akumulatorem" width="420"> | <img src="docs/screenshot-dziennik.png" alt="Dziennik z podsumowaniem, przypomnieniami serwisowymi, wykresem spalania i listą tankowań" width="420"> |
| Ekran 480×320, symulator | Podsumowanie, przypomnienia, wykres spalania i tankowania |

Dane są zmyślone.

## Funkcje

- **Prawdziwe spalanie,** liczone między pełnymi bakami. Tankowania częściowe po drodze są dodawane, więc nie psują wyniku.
- **Koszt na kilometr** z paliwem i serwisem, liczony tylko dla dystansu objętego tankowaniami.
- **Dziennik serwisu i przypomnienia** o oleju, filtrze powietrza, świecach, płynie hamulcowym i przeglądzie, według przebiegu i czasu.
- **Dashboard na żywo na ekran 3,5″.** Jeden odcień zieleni, a bursztyn lub czerwień tylko wtedy, gdy wartość wychodzi poza normę.
- **Komputer przejazdu,** który startuje sam: dystans, paliwo, średnia, koszt i czas pracy silnika.
- **Eksport do CSV,** w formacie polskiego albo angielskiego Excela, oraz klasyczny CSV dla innych programów.
- **Kopia w jednym pliku.** Eksport dziennika do JSON i import z powrotem. Duplikaty są pomijane, nic nie jest kasowane.
- **Po polsku i po angielsku.** Aplikacja dopasowuje się do przeglądarki, a lista w dzienniku zmienia język od razu.
- **Przygotowany do auta.** Skrypty do startu z systemem, dashboardu na pełnym ekranie i systemu tylko do odczytu, który chroni kartę SD.

## Jak zacząć

### Instalacja

Potrzebujesz Pythona 3.11 lub nowszego.

```bash
git clone https://github.com/pi0trdotsys/fusion-garage.git
cd fusion-garage
pip install -r requirements.txt
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Potem otwórz:

- dziennik pod adresem `http://localhost:8000/`
- dashboard pod adresem `http://localhost:8000/dashboard` (domyślnie symulator)

Z `--host 0.0.0.0` aplikację otworzą też inne urządzenia w Twojej sieci. Nie ma hasła, więc użyj `--host 127.0.0.1`, jeśli ma działać tylko na tym komputerze.

### Ustawienia

Ustaw te zmienne środowiskowe przed uruchomieniem serwera:

| Zmienna | Domyślnie | Znaczenie |
|---|---|---|
| `FUSION_SOURCE` | `sim` | `sim` to symulator, `obd` to adapter ELM327 |
| `FUSION_OBD_PORT` | wykrywany sam | port adaptera, na przykład `/dev/ttyUSB0`, `/dev/rfcomm0` lub `COM5` |
| `FUSION_DB` | `garage.db` w katalogu projektu | ścieżka bazy dziennika (SQLite) |

### Język

W polskiej przeglądarce aplikacja jest po polsku, w każdej innej po angielsku. Lista na górze dziennika ustawia język dla tej przeglądarki. Na ekranie bez klawiatury otwórz raz `/dashboard?lang=pl` albo `/dashboard?lang=en` lub ustaw `FUSION_LANG` dla `deploy/kiosk.sh`. `?lang=auto` wraca do języka przeglądarki.

Nazwy wbudowanych przypomnień są zapisane po polsku, tak jak dotąd, i tłumaczone dopiero na ekranie, więc starsze dzienniki i kopie działają bez zmian.

## W samochodzie

```
RPi 4 ─── ekran 3,5″ ─── Chromium (kiosk) ─── /dashboard
  │
  └── adapter ELM327 (USB lub Bluetooth) ─── gniazdo OBD-II w aucie
```

Najpierw sprawdź, co zwraca Twoje auto. Skrypt tylko czyta:

```bash
python tools/scan_pids.py --port /dev/ttyUSB0 --dtc
```

`--dtc` odczytuje też zapisane kody błędów. Wynik trafia do `pids_report.json`. Komunikaty są w języku systemu, a `--lang pl` lub `--lang en` go zmienia.

| Plik | Do czego |
|---|---|
| [`deploy/fusion-garage.service`](deploy/fusion-garage.service) | usługa systemd, uruchamia aplikację razem z systemem |
| [`deploy/kiosk.sh`](deploy/kiosk.sh) | otwiera dashboard na pełnym ekranie po starcie |
| [`deploy/setup-readonly.sh`](deploy/setup-readonly.sh) | tworzy partycję `/data` na dziennik, zanim system przejdzie w tryb tylko do odczytu |
| [`docs/montaz.md`](docs/montaz.md) | montaż, zasilanie i druk 3D, z modelem w [`docs/mount.scad`](docs/mount.scad) |

Plik usługi zakłada użytkownika `pi`, katalog `/home/pi/fusion-garage`, systemowego Pythona i partycję `/data`. Zmień te wiersze, jeśli masz inaczej.

> [!IMPORTANT]
> System tylko do odczytu chroni kartę SD, a dziennik trafia na osobną partycję `/data`, która zapisuje każdą
> zmianę od razu. Tryb tylko do odczytu włącz jako ostatni krok, gdy aplikacja jest zainstalowana i sprawdzona.
> Skrypt wypisuje całą kolejność. Przed aktualizacją karty zrób eksport dziennika.

> [!WARNING]
> Opis montażu powstał bez dostępu do auta. Punkty oznaczone **[SPRAWDŹ]** trzeba zweryfikować na miejscu.
> Trzymaj ekran z dala od poduszek powietrznych i poza polem widzenia drogi.

## Jak to działa

| Wartość | Skąd się bierze |
|---|---|
| Chwilowe spalanie (l/h) | przepływ powietrza do silnika: g/s ÷ 14,7 (stosunek powietrza do paliwa) ÷ 745 g/l × 3600. Przy hamowaniu silnikiem jest zawyżone |
| Koszt przejazdu | zużyte paliwo × cena litra z ostatniego tankowania w dzienniku |
| Przejazd | nowy zaczyna się po 30 minutach bez danych z auta albo ręcznie przez `POST /api/trip/reset` |
| Napięcie akumulatora | sterownik silnika, a gdy auto go nie podaje, adapter |
| Korekty paliwa (STFT, LTFT) | krótko- i długoterminowa korekta mieszanki podawana przez auto |

Dashboard pokazuje też poziom paliwa, minimalne napięcie, temperaturę płynu, obciążenie silnika i położenie przepustnicy. Gdy auto przestaje odpowiadać, ekran przygasa.

### Eksport CSV

`GET /api/export/consumption.csv` albo link **CSV spalania** w dzienniku. Jeden wiersz na każdy odcinek między pełnymi bakami:

```
data;przebieg_km;dystans_km;paliwo_l;spalanie_l_100km;koszt_zl;koszt_zl_100km
2026-11-15;100500;500;30,00;6,00;190,00;38,00
```

Domyślnie są średniki, przecinek dziesiętny i UTF-8 z BOM. Z `?excel=false` dostaniesz przecinki i kropkę dziesiętną.

Po angielsku link ma dodatkowo `?lang=en`, co daje angielskie nazwy kolumn, przecinki i kropkę dziesiętną:

```
date,odometer_km,distance_km,fuel_l,consumption_l_100km,cost_pln,cost_pln_100km
2026-11-15,100500,500,30.00,6.00,190.00,38.00
```

## Prywatność

Aplikacja niczego nie wysyła do internetu. Dziennik to plik SQLite na Twoim urządzeniu, a dane z auta i przejazd są tylko w pamięci. Aplikacja nie ma logowania, więc każdy w tej samej sieci może otworzyć i zmienić dziennik.

## Technologie

- Python, FastAPI i Uvicorn
- SQLite na dziennik
- python-OBD do adaptera ELM327
- zwykły HTML, CSS i JavaScript, bez frameworka i budowania
- systemd, Chromium w trybie kiosk i OverlayFS na Raspberry Pi

## Dla deweloperów

```bash
pip install -r requirements-dev.txt
ruff format . && ruff check . && pytest
```

```
fusion-garage/
├─ app/                 FastAPI: API, liczenie spalania i przejazdu
│  ├─ obd/source.py     źródła danych: symulator i adapter ELM327
│  ├─ i18n.py           komunikaty serwera w obu językach
│  └─ static/           dziennik (index.html), dashboard (dashboard.html), teksty (i18n.js)
├─ deploy/              usługa systemd, tryb kiosk, partycja danych
├─ docs/                montaż w aucie, zrzuty ekranu, baner
├─ tools/scan_pids.py   wartości obsługiwane przez auto
└─ tests/               API, spalanie, przejazd, CSV, import i eksport, oba języki
```

Testy działają na symulatorze, więc nie potrzebują adaptera. [CI](.github/workflows/ci.yml) uruchamia `ruff`, `pytest` na Pythonie 3.11, 3.13 i 3.14 oraz sprawdza składnię skryptów wdrożeniowych. Zależności aktualizuje Dependabot.

## Status projektu

Dziennik i symulator działają i mają testy. Na prawdziwym sprzęcie trzeba jeszcze sprawdzić:

- odczyt z Forda Fusiona, w tym czy podaje poziom paliwa i korekty paliwa
- skrypty systemu tylko do odczytu na Raspberry Pi (sprawdzona jest tylko ich składnia)
- model 3D uchwytu, którego jeszcze nie wyrenderowano

## Licencja

[MIT](LICENSE)
