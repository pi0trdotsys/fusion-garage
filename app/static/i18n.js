// Teksty interfejsu po polsku i angielsku. Oba słowniki mają te same klucze i parametry: pilnuje tego tests/test_i18n.py,
// który czyta je jako JSON, więc między znacznikami nie ma komentarzy, apostrofów zamiast cudzysłowów ani przecinka na końcu.
// Domyślnie decyduje język przeglądarki (polski dla polskiego, angielski dla każdego innego). Wybór z listy w dzienniku
// zostaje w tej przeglądarce. Adres z ?lang=pl, ?lang=en albo ?lang=auto ustawia to samo tam, gdzie nie ma klawiatury.
const I18N = (() => {
  const TEXTS = /* teksty: początek */ {
    "pl": {
      "dashboardLink": "Dashboard na żywo →",
      "csvLink": "CSV spalania",
      "exportLink": "Eksport",
      "importLink": "Import",
      "language": "Język",
      "languageAuto": "Jak w systemie",
      "reminders": "Przypomnienia serwisowe",
      "what": "Co",
      "last": "Ostatnio",
      "left": "Zostało",
      "kmLeft": "{n} km",
      "monthsLeft": "{n} mies.",
      "lastDone": "{date} ({km} km)",
      "statusOk": "ok",
      "statusSoon": "wkrótce",
      "statusOverdue": "po terminie",
      "statusUnknown": "brak danych",
      "fuelTab": "Tankowania",
      "serviceTab": "Serwis",
      "date": "Data",
      "odometer": "Przebieg",
      "odometerKm": "Przebieg (km)",
      "liters": "Litry",
      "cost": "Koszt",
      "costPln": "Koszt (zł)",
      "pricePerLiter": "zł/l",
      "fullTank": "Pełny bak",
      "full": "Pełny",
      "yes": "tak",
      "no": "nie",
      "kind": "Rodzaj",
      "note": "Notatka",
      "add": "Dodaj",
      "delete": "Usuń wpis",
      "confirmDelete": "Usunąć wpis?",
      "imported": "Dodano: tankowania {fuel}, serwis {service}.\nPominięte (już były): tankowania {skippedFuel}, serwis {skippedService}.",
      "importFailed": "Import nie powiódł się: {error}",
      "notABackup": "to nie jest kopia dziennika Fusion Garage",
      "requestFailed": "Nie udało się: {error}",
      "badValues": "Sprawdź wpisane wartości.",
      "chart": "Wykres spalania między pełnymi tankowaniami",
      "chartEmpty": "Wykres pojawi się po 3 pełnych tankowaniach",
      "chartPoint": "{date}: {l100} l/100km",
      "tileOdometer": "Przebieg",
      "tileAverage": "Średnie spalanie",
      "tileLast": "Ostatnie spalanie",
      "tileFuel": "Paliwo łącznie",
      "tileService": "Serwis łącznie",
      "tileCostPerKm": "Koszt / km",
      "km": "{n} km",
      "l100": "{n} l/100",
      "money": "{n} zł",
      "kindOil": "Wymiana oleju i filtra",
      "kindAirFilter": "Filtr powietrza",
      "kindSparkPlugs": "Świece zapłonowe",
      "kindBrakeFluid": "Płyn hamulcowy",
      "kindInspection": "Przegląd techniczny",
      "dSpeed": "km/h",
      "dRpm": "obr/min",
      "dL100": "l/100 km",
      "dLph": "l/h",
      "dFuel": "paliwo %",
      "dStft": "STFT %",
      "dLtft": "LTFT %",
      "dTripKm": "trasa km",
      "dTripL": "zużycie l",
      "dTripAvg": "śr. l/100",
      "dTripCost": "koszt zł",
      "dTripMin": "czas min",
      "dVoltage": "akum. V",
      "dVoltageMin": "min V",
      "dCoolant": "płyn °C",
      "dLoad": "obc. %",
      "dThrottle": "przep. %"
    },
    "en": {
      "dashboardLink": "Live dashboard →",
      "csvLink": "Fuel use CSV",
      "exportLink": "Export",
      "importLink": "Import",
      "language": "Language",
      "languageAuto": "System default",
      "reminders": "Service reminders",
      "what": "What",
      "last": "Last done",
      "left": "Left",
      "kmLeft": "{n} km",
      "monthsLeft": "{n} mo.",
      "lastDone": "{date} ({km} km)",
      "statusOk": "ok",
      "statusSoon": "due soon",
      "statusOverdue": "overdue",
      "statusUnknown": "no data",
      "fuelTab": "Fill-ups",
      "serviceTab": "Service",
      "date": "Date",
      "odometer": "Odometer",
      "odometerKm": "Odometer (km)",
      "liters": "Litres",
      "cost": "Cost",
      "costPln": "Cost (PLN)",
      "pricePerLiter": "PLN/L",
      "fullTank": "Full tank",
      "full": "Full",
      "yes": "yes",
      "no": "no",
      "kind": "Type",
      "note": "Note",
      "add": "Add",
      "delete": "Delete entry",
      "confirmDelete": "Delete this entry?",
      "imported": "Added: fill-ups {fuel}, services {service}.\nSkipped (already there): fill-ups {skippedFuel}, services {skippedService}.",
      "importFailed": "Import failed: {error}",
      "notABackup": "this is not a Fusion Garage logbook backup",
      "requestFailed": "That did not work: {error}",
      "badValues": "Check the values you entered.",
      "chart": "Chart of fuel use between full tanks",
      "chartEmpty": "The chart appears after 3 full fill-ups",
      "chartPoint": "{date}: {l100} L/100 km",
      "tileOdometer": "Odometer",
      "tileAverage": "Average fuel use",
      "tileLast": "Latest fuel use",
      "tileFuel": "Fuel in total",
      "tileService": "Service in total",
      "tileCostPerKm": "Cost per km",
      "km": "{n} km",
      "l100": "{n} L/100",
      "money": "PLN {n}",
      "kindOil": "Oil and filter change",
      "kindAirFilter": "Air filter",
      "kindSparkPlugs": "Spark plugs",
      "kindBrakeFluid": "Brake fluid",
      "kindInspection": "Technical inspection",
      "dSpeed": "km/h",
      "dRpm": "rpm",
      "dL100": "L/100 km",
      "dLph": "L/h",
      "dFuel": "fuel %",
      "dStft": "STFT %",
      "dLtft": "LTFT %",
      "dTripKm": "trip km",
      "dTripL": "used L",
      "dTripAvg": "avg L/100",
      "dTripCost": "cost PLN",
      "dTripMin": "time min",
      "dVoltage": "battery V",
      "dVoltageMin": "min V",
      "dCoolant": "coolant °C",
      "dLoad": "load %",
      "dThrottle": "throttle %"
    }
  } /* teksty: koniec */;

  // Nazwy przypomnień są zapisane w bazie i po nich łączy się z nimi serwis, więc w bazie i w kopiach zostają takie,
  // jakie były od początku. Tłumaczy się je dopiero na ekranie.
  const KINDS = {
    'Wymiana oleju i filtra': 'kindOil',
    'Filtr powietrza': 'kindAirFilter',
    'Swiece zaplonowe': 'kindSparkPlugs',
    'Plyn hamulcowy': 'kindBrakeFluid',
    'Przeglad techniczny': 'kindInspection',
  };

  const KEY = 'fusion.lang';
  const LOCALES = { pl: 'pl-PL', en: 'en-GB' };
  let choice = 'auto';
  const valid = c => c === 'pl' || c === 'en' || c === 'auto';
  const read = () => { try { return localStorage.getItem(KEY); } catch { return null; } };
  const save = c => { try { localStorage.setItem(KEY, c); } catch { /* pamięć zablokowana: wybór działa do zamknięcia strony */ } };

  const api = {
    get choice() { return choice; },
    get lang() {
      if (choice !== 'auto') return choice;
      return /^pl\b/i.test(navigator.language || '') ? 'pl' : 'en';
    },
    t(key, params = {}) {
      return TEXTS[api.lang][key].replace(/\{(\w+)\}/g, (_, name) => params[name]);
    },
    num(n, digits = 1) {
      return n == null ? '—' : Number(n).toLocaleString(LOCALES[api.lang], { maximumFractionDigits: digits });
    },
    kindLabel(stored) { return KINDS[stored] ? api.t(KINDS[stored]) : stored; },
    // Nazwa przypomnienia wpisana lub wybrana w dowolnym języku trafia do bazy pod swoją stałą nazwą.
    kindStored(text) {
      const typed = text.trim().toLowerCase();
      for (const [stored, key] of Object.entries(KINDS))
        if ([stored, TEXTS.pl[key], TEXTS.en[key]].some(name => name.toLowerCase() === typed)) return stored;
      return text;
    },
    // data-t = tekst elementu, data-t-label = opis dla czytnika ekranu
    apply() {
      document.documentElement.lang = api.lang;
      for (const el of document.querySelectorAll('[data-t]')) el.textContent = api.t(el.dataset.t);
      for (const el of document.querySelectorAll('[data-t-label]')) el.setAttribute('aria-label', api.t(el.dataset.tLabel));
    },
    set(next) { choice = valid(next) ? next : 'auto'; save(choice); api.changed(); },
    changed() { api.apply(); api.onchange(); },
    onchange() {},
  };

  const fromUrl = new URLSearchParams(location.search).get('lang');
  if (valid(fromUrl)) save(choice = fromUrl);
  else if (valid(read())) choice = read();
  document.documentElement.lang = api.lang;

  // Zmiana w dzienniku od razu zmienia też dashboard otwarty w drugiej karcie; tak samo zmiana języka przeglądarki.
  addEventListener('storage', e => { if (e.key === KEY) { choice = valid(e.newValue) ? e.newValue : 'auto'; api.changed(); } });
  addEventListener('languagechange', () => api.changed());
  return api;
})();
