# Montaż mini-dashboardu w Fordzie Fusionie 1.25 (2008)

Raspberry Pi 4 (2 GB) w obudowie z ekranem 3,5" GPIO/SPI (480×320) + adapter OBD-II ELM327 (USB lub Bluetooth).

> **Zastrzeżenie.** Dokument powstał bez dostępu do auta i sprzętu, na podstawie ogólnej wiedzy o Fordzie Fusionie / Fieście Mk6. Wszystko, co oznaczono **[SPRAWDŹ]**, trzeba zweryfikować na miejscu (instrukcja obsługi auta, pomiar suwmiarką, przymiarka kartonowej makiety). Wymiary w `mount.scad` to placeholdery.

## 0. Zasady nadrzędne

1. **Nie zasłaniamy widoku na drogę ani wskaźników.** Ekran ma być poniżej linii wzroku kierowcy, nie przesłaniać zegarów ani lusterka, i nie wchodzić w pole widzenia przy skręcaniu kierownicy.
2. **Żadnych mocowań na pokrywach poduszek powietrznych ani w strefie ich działania.** W tym aucie: poduszka kierowcy (środek kierownicy), poduszka pasażera (górna część deski po stronie pasażera, ma napis/tłoczenie „AIRBAG”), opcjonalne poduszki boczne i kurtynowe (słupki A, podsufitka). **Słupek A odpada** także dlatego, że przebiega tamtędy kurtyna. **[SPRAWDŹ]** w instrukcji, jakie poduszki ma Twój egzemplarz i gdzie dokładnie są.
3. **Nic nie może przeszkadzać w obsłudze** kierownicy, pedałów, dźwigni, nawiewów (przynajmniej nie wszystkich) i nie może latać po kabinie przy hamowaniu. Urządzenie ma ok. 150–250 g, w razie wypadku to pocisk, więc trzyma się solidnie i jest lekkie.
4. **Odwracalność:** bez wiercenia deski. Zaczep na kratce nawiewu, klej 3M VHB, klips. Wszystko ma się dać zdjąć bez śladu (VHB zdejmuje się żyłką + odrobiną rozpuszczalnika/ciepła; na miękkim plastiku deski ślad może zostać, więc najpierw test w niewidocznym miejscu).
5. Do odbioru auta / przeglądu: nic nie może wystawać ostro w stronę pasażerów (testy uderzenia głową). Obudowa z zaokrąglonymi narożami, bez ostrych krawędzi.

## 1. Warianty miejsca montażu

Wymiary i układ deski Fusiona (Mk6 po liftingu 2006) pamiętam ogólnie: środkowy panel z nawiewami nad radiem, zegary w tunelu przed kierowcą, schowek pasażera po prawej, w tunelu środkowym popielniczka/uchwyty na kubki. **[SPRAWDŹ]** wszystkie te założenia w aucie.

### Wariant A — środkowa kratka nawiewu (zaczep na lamelach)

Obudowa wisi na hakach, które wchodzą między lamele kratki nawiewu na środku deski, nad radiem. Ekran jest w osi auta, nieco w stronę kierowcy (obrót w uchwycie).

| Plusy | Minusy |
|---|---|
| W pełni odwracalny, zero kleju i wiercenia | Przez kratkę idzie ciepłe/zimne powietrze. Zimą **grzeje Pi** (30–50 °C, bywa więcej), latem chłodzi (to plus). Można zamknąć lamele za urządzeniem |
| Ekran w naturalnym miejscu spojrzenia „obok drogi”, poniżej linii wzroku | Lamele plastikowe i cienkie, więc obciążenie 200 g + wibracje może je łamać. Konieczna podpórka dolna (stopka z gumą/VHB oparta o panel) |
| Kable idą do środka deski (blisko radia), krótka trasa do gniazda 12 V / skrzynki bezpieczników | Zasłania ten jeden nawiew (reszta nawiewów zostaje) |
| Ekran 3,5" jest mały, więc bryła nie przesłania radia, jeśli nie jest za duża | Szczelina między lamelami musi pasować do ostrza haka (zmierz!) |

### Wariant B — szczyt deski, środek (klej 3M VHB na podstawce)

Niska podstawka na płaskim fragmencie górnej części deski (środek, między kierowcą a pasażerem), ekran pochylony do kierowcy.

| Plusy | Minusy |
|---|---|
| Najlepsza czytelność, wzrok blisko osi drogi | **Najbliżej linii wzroku i szyby**: łatwo zasłonić drogę/odbicia słońca w ekranie, a gdy ustawisz niżej, nie widać |
| Prosta konstrukcja (płaska podstawka) | Gorąco: słońce przez szybę nagrzewa górę deski do 70–80 °C, najgorsze miejsce dla elektroniki i plastiku |
| | Blisko strefy poduszki pasażera: musisz mieć pewność, że jesteś poza nią **[SPRAWDŹ]** |
| | VHB na zmatowionej, tłoczonej (ziarnistej) fakturze deski trzyma słabo, w upale zmięknie. Trudniejszy do odwracalności |

### Wariant C — tunel środkowy, przy dźwigni / zaślepka (okolice popielniczki / schowka na drobiazgi)

Dolna część konsoli środkowej: wpuszczona w miejsce popielniczki / schowka (zaślepka z druku 3D wchodzi w gniazdo) albo klips na krawędzi półki.

| Plusy | Minusy |
|---|---|
| Najchłodniejsze miejsce, poza słońcem. Estetycznie „fabryczne”, jeśli dobrze dopasowana zaślepka | Ekran nisko, trzeba spuścić wzrok z drogi na dłużej: dla czytania wskazań w trakcie jazdy gorsze |
| Bez zasłaniania czegokolwiek, poza strefą poduszek | Wymaga dokładnego pomiaru gniazda (kształt popielniczki/schowka), bryła trudna parametrycznie |
| Kable łatwo schować w konsoli | **[SPRAWDŹ]** czy w ogóle jest popielniczka/schowek o odpowiednim rozmiarze (zależy od wersji wyposażenia), a ekran może być słabo widoczny z niskiej pozycji |

Odrzucone:

- **Słupek A**: kurtyna powietrzna, ograniczenie widoczności.
- **Pod zestawem wskaźników / przy kierownicy**: strefa kolan i poduszki kierowcy, ogranicza obsługę i widoczność zegarów.
- **Na pokrywie poduszki pasażera / szczyt deski po stronie pasażera**: strefa działania poduszki.

## 2. Rekomendacja: wariant A (kratka nawiewu), z podporą dolną

Uzasadnienie: jedyny, który jest jednocześnie **w pełni odwracalny**, bez kleju, w naturalnym polu widzenia **poniżej** linii wzroku i blisko trasy kabli. Wariant B jest gorący i ryzykowny dla widoczności, wariant C zmusza do patrzenia w dół. Zgodnie z zasadą nadrzędną to A jest „najmniej inwazyjny”.

Warunki, które muszą być spełnione, inaczej przejdź na C:

- ostrze haka (~2,6 mm) realnie mieści się w szczelinie lameli z luzem ≥ 1 mm,
- lamele wytrzymują obciążenie: po założeniu urządzenia nie ugina się wyraźnie, a jeśli tak, to dodaj dolną podpórkę (guma / podkładka VHB) opartą o płaski fragment panelu,
- ekran po założeniu nie zasłania radia ani przycisków, których używasz, ani **nie wchodzi w pole widzenia drogi** (sprawdź kartonową makietą, siedząc w pozycji kierowcy),
- wiatr z nawiewu nie powoduje jazgotu/szumu (zamknij lamele za obudową, jeśli przeszkadza; to też ogranicza wpływ gorącego powietrza zimą).

Zawsze zrób najpierw **makietę z kartonu** o wymiarach obudowy, ustawioną w wybranym miejscu na kilka dni.

## 3. Zasilanie

### Schemat

```
Skrzynka bezpieczników  ->  złączka bezpiecznikowa (add-a-circuit)
(obwód ACC)                  na bezpiecznik ACC/zapłonu, bezpiecznik 3 A
                                     |
                                     v
                       przetwornica 12 V -> 5,1 V / min. 3 A
                       (bezpiecznik 3 A na wejściu, masa do karoserii)
                                     |
                                     v
                  RPi 4 (USB-C lub piny 5V/GND) + ekran GPIO
```

- **Przetwornica:** step-down 12 V -> 5 V, **min. 3 A** (lepiej 5,1 V, bo kabel i bezpiecznik dają spadek; Pi 4 zgłasza „under-voltage” poniżej ~4,63 V). Szukaj wersji samochodowej: zakres wejścia 9–36 V (rozruch silnika i skoki napięcia), zabezpieczenie nadprądowe i przepięciowe, wyjście USB-C. **Nie** „tani moduł LM2596 bez obudowy” jako jedyna ochrona: kupuj z filtracją lub dołóż diodę TVS/kondensator.
- **Źródło zasilania:** złączka bezpiecznikowa (add-a-circuit / fuse tap) wpięta w bezpiecznik obwodu **po stacyjce (ACC)**, np. obwód gniazda zapalniczki (w wielu autach załączany zapłonem **[SPRAWDŹ]** w schemacie bezpieczników, i **miernikiem**: napięcie ma być tylko przy kluczyku w pozycji ACC/ON). Skrzynka w kabinie jest zwykle po lewej stronie deski, nisko po stronie kierowcy lub za schowkiem **[SPRAWDŹ]**. Typ bezpiecznika (mini / low-profile mini) **[SPRAWDŹ]** i kup pasującą złączkę. Bezpiecznik złączki 3 A (obwód przejmuje nowy odbiornik: nie wolno wpiąć 10 A bezpiecznika „bo pasuje”).
- **Masa:** do solidnego punktu masy karoserii (śruba pod deską), nie do plastikowego elementu ani linii sygnałowej.
- **Jeśli chcesz tanio zacząć:** ładowarka USB do gniazda zapalniczki (min. 3 A, markowa) + krótki kabel USB-C. Brzydsze (kabel na widoku), ale zero ingerencji w instalację. Dobre do prób przed stałym montażem.

### Bezpieczne wyłączanie Pi

Gdy wyłączasz zapłon, zasilanie ACC znika natychmiast, a Pi pada „na twardo”, co grozi uszkodzeniem karty SD i bazy SQLite. Rozwiązania (od najprostszego):

1. **Opóźnione wyłączenie + sygnał zapłonu na GPIO.** Moduł z opóźnieniem (np. przekaźnik/układ „delay off” albo gotowa płytka typu car-UPS / „Pi power controller”) podtrzymuje 5 V przez 30–60 s po zgaszeniu zapłonu. Zapłon (przez dzielnik napięcia 12 V -> 3,3 V albo optoizolator; **nie** 12 V bezpośrednio do GPIO!) wchodzi na wolny pin GPIO, a skrypt (systemd + `gpiozero`/`gpiod`) po zaniku sygnału wywołuje `shutdown -h now`.
2. **Mały UPS/superkondensator HAT** (ale ekran 3,5" już zajmuje złącze GPIO, więc sprawdź, czy się zmieści; często lepsze są płytki zasilające niezależne od GPIO).
3. **Zabezpieczenie na wypadek twardego odcięcia (i tak zrób):** system w trybie tylko do odczytu (overlay FS w `raspi-config` -> Performance -> Overlay File System), a baza SQLite i logi na osobnej, zapisywalnej partycji/pendrivie, z krótkimi transakcjami (WAL + `synchronous=NORMAL`/`FULL`). Karta **high endurance** (do kamer samochodowych). Dopasuj to do tego, jak aplikacja zapisuje dane (inna sesja pracuje nad `app/`: skonsultuj to z nią).

### Prowadzenie przewodów

- **Gniazdo OBD-II jest pod kierownicą po stronie kierowcy** (zwykle pod deską, w okolicy kolana lub pod pokrywą po lewej). **[SPRAWDŹ]** dokładne położenie i odległość do kratki środkowej (spodziewam się ok. 0,8–1,2 m kablem po trasie).
- Trasa przewodu USB (ELM327 -> Pi): pod deską, wzdłuż istniejących wiązek, w otulinie / peszlu spiralnym, mocowana opaskami i **samoprzylepnymi uchwytami na opaski** (nie wierć). Omijaj: pedały, kolumnę kierownicy, mechanizmy regulacji, strefę kolan (i poduszkę kolanową, jeśli jest) i moduł poduszki.
- Kable na stałe od skrzynki bezpieczników do przetwornicy: skrętka dwużyłowa 0,75 mm², całość w peszlu, od tyłu za panelem do kratki.
- Adapter ELM327 **wystaje** z gniazda OBD i zawisa w strefie kolan: podeprzyj go wydrukowanym klipsem/opaską do elementu deski albo wiązką, żeby kolano go nie wyłamywało, i zostaw luz na kabel (pętla). Nie ciągnij kabla pod napięciem mechanicznym.
- Do drobnych połączeń używaj złączy (WAGO, konektory), nie samego skręcania z taśmą izolacyjną. Taśma tekstylna (Tesa) zamiast zwykłej izolacji: nie klei się i nie klekocze.

### Czego NIE robić

- **Nie zasilaj Pi na stałe z pinu 16 gniazda OBD.** Pin 16 jest stale pod napięciem (zasilanie stałe, +12 V), więc Pi/przetwornica będą wyładowywać akumulator po wyłączeniu zapłonu. Obwód gniazda OBD jest też zabezpieczony małym bezpiecznikiem i nie jest przewidziany na stałe obciążenie przez cudze elektronikę. Adapter ELM327 sam bierze z pinu 16 mały prąd (to jest jego normalne zasilanie), ale **zostawiony w aucie na tygodnie potrafi rozładować akumulator** (zwłaszcza tanie klony): jeśli auto stoi dłużej niż parę dni, wyjmij adapter.
- Nie podłączaj niczego **do przewodów CAN/K-Line** poza tym, co robi adapter. Dashboard tylko czyta (zgodnie z założeniem projektu): nie wysyłaj komend zapisu/serwisowych.
- Nie podpinaj się „na krzyż” pod przewody poduszki powietrznej (żółte złącza/oplot pod deską i fotelami): nie ruszaj, nie przecinaj, nie mocuj nic do nich opaskami.
- Nie wpinaj przetwornicy bez bezpiecznika na wejściu, nie ucinaj masy do plastikowych wkrętów.
- Nie rozłączaj akumulatora z włączonym Pi, nie zostawiaj Pi zasilonego z innego, stałego źródła.
- Nie wciskaj USB-C „na siłę” z kablem napiętym: zasilacz USB-C nisko jakościowy z długim kablem daje „under-voltage”.

## 4. Ciepło i wibracje w kabinie

### Ciepło

- Kabina nagrzana w słońcu: 60–80 °C przy szybie/desce (górna część deski w upale może mieć 70 °C+). Pi 4 zaczyna dławić zegar (throttling) ok. 80 °C, wyłącza się o ok. 85 °C. Ekrany LCD i karty SD mają ograniczenia pracy (często ~60–70 °C: **[SPRAWDŹ]** w karcie katalogowej ekranu).
- **Trzymaj urządzenie poza bezpośrednim słońcem:** wariant A (kratka, nie szczyt deski) pomaga, a do tego daszek/osłona nad ekranem (druk) i parasolka / osłona w szybie na postoju.
- **Wentylacja obudowy:** szczeliny w górnej ścianie (ciepło idzie w górę) i w tylnej pokrywie, a do tego otwory dolne (np. kabel/port), żeby powstał ciąg. W `mount.scad` są parametry szczelin. Radiator na SoC Pi (a kto ma miejsce, także na RAM i układ USB), ewentualnie mały wentylator 30 mm 5 V sterowany (PWM/GPIO) lub podpięty pod osobne piny 5 V, jeśli ekran blokuje GPIO. **[SPRAWDŹ]** czy ekran ma przelotowe piny.
- Szczeliny górne mogą łapać wpadające drobiazgi (monety, spinacze): rób je wąskie (2 mm). Pi i tak będzie włączony tylko podczas jazdy, ale pierwsze minuty po wejściu do rozgrzanego auta są najgorsze: warto ograniczyć `arm_freq` lub dodać prosty watchdog temperatury, który przyciemnia ekran / wyłącza kiosk przy >78 °C.
- Wariant A zimą: gorący nawiew do Pi. Zamknij lamele za obudową lub nie włączaj nawiewu na ten wylot.

### Filament

**PLA odpada** (Tg ok. 55–60 °C: odkształci się latem w aucie, zacznie się „zwijać” już po kilku gorących dniach).

| Materiał | Tg / odporność | Uwagi | Ocena |
|---|---|---|---|
| **ASA** | ok. 95–100 °C, odporny na UV | druk jak ABS: obudowa drukarki, drukuje się z oparami (wentylacja), matowa czarna wersja wygląda jak plastik z deski | **Najlepszy wybór** |
| ABS | ok. 95–100 °C, UV słabszy (żółknie, kruszeje) | j.w., skłonny do wypaczania, można wygładzać acetonem (nie dla matu) | Dobry zamiennik |
| **PETG** | ok. 75–80 °C | łatwy w druku, wytrzymały, lekko elastyczny (dobry na hak!), ale latem na rozgrzanej desce na granicy | OK do prób i na wariant A (poza słońcem), nie na szczyt deski |
| PC / PA-CF | >110 °C | trudne w druku, drogie | ponad potrzeby |

Rekomendacja: **czarna matowa ASA** (obudowa, pokrywa, plytka), hak z ASA lub PETG (elastyczność). Zielony akcent: cienka wstawka/ramka okna lub osobny drobny element w zielonym ASA/PETG (np. kolor „terminalowy” #00ff66 w matowym wykończeniu) albo naklejka, bez malowania całości.

Zalecane ustawienia druku (ASA, do dostrojenia pod Twoją drukarkę i filament):

| Parametr | ASA | PETG (próby / hak) |
|---|---|---|
| Dysza | 250–260 °C | 235–245 °C |
| Stół | 95–105 °C (klej/PEI) | 75–85 °C |
| Obudowa drukarki | tak, zamknięta | zalecana |
| Wentylator części | 0–20 % | 30–50 % |
| Warstwa | 0,2 mm (0,28 do prób) | 0,2 mm |
| Ściany (perimetry) | 4–5 (min. 1,6–2 mm) | 4 |
| Wypełnienie | 25–40 %, gyroid | 30–40 % |
| Górne/dolne warstwy | 5–6 | 5 |
| Orientacja `cradle` | przód (okno) na stole, otwarte do góry | j.w. |
| Orientacja `vent_hook` | profil litery L leży na stole (warstwy wzdłuż haka) | j.w. |
| Luz otworów | 0,2–0,3 mm (po teście) | |
| Suszenie | ASA zwykle nie trzeba, PETG: 4–6 h/65 °C | |

Wykończenie: matowa czerń z samego filamentu daje najlepszy „oemowy” efekt. Nie lakieruj połyskiem.

### Wibracje

- **Karta SD** i stos Pi+ekran na GPIO: źródło awarii. Użyj **śrub M2,5 z podkładkami** i dystansami, ekran dociśnięty do Pi sztywno (zwykle ekran ma 4 otwory). Kropla kleju do gwintów (średnia) na metal-metal; do plastiku nylonowe podkładki / nakrętki samohamowne.
- Piny GPIO ekranu: sprawdź, czy dobrze wchodzą (całe 2×20). Gotowe stosy 3,5" często słabo siedzą: dodaj ściąganie ramą obudowy.
- Kable: zasilanie i USB z **pętlą odciążającą** przy obudowie, opaska co 15–20 cm, **kątowe wtyki USB**, bez naprężenia. Złącza USB-C ciężko trzymają: unieruchom kabel w obudowie opaską przez wydrukowany słupek.
- Kratka/hak: filcowe lub gumowe podkładki w miejscach styku z plastikiem deski (żeby nie trzeszczało i nie rysowało). Ostrze haka owinięte cienką taśmą filcową lub dopasowaną gumą.

## 5. Lista części i orientacyjne ceny (zł)

Ceny **orientacyjne**, grudzień 2026, sprawdź w sklepach (Botland, kamami, allegro, sklepy motoryzacyjne). Pozycje „masz” dotyczą rzeczy, które projekt zakłada.

| # | Część | Szt. | Cena orient. |
|---|---|---|---|
| 1 | Raspberry Pi 4 (2 GB) | 1 | masz (ok. 250–350 zł) |
| 2 | Ekran 3,5" GPIO/SPI 480×320 (z obudową/akrylem) | 1 | masz (ok. 80–130) |
| 3 | Karta microSD high endurance 32 GB | 1 | 40–60 |
| 4 | Adapter ELM327 USB (dobry układ: FTDI/oryginalny) | 1 | 70–150 |
| 4a | (alternatywnie) ELM327 Bluetooth | 1 | 40–100 |
| 5 | Przetwornica 12 V -> 5 V 3 A (samochodowa, 9–36 V, USB-C) | 1 | 30–60 |
| 6 | Złączka bezpiecznikowa (add-a-circuit) + zestaw bezpieczników | 1 | 10–25 |
| 7 | Przewód 2×0,75 mm² (ok. 3 m) + peszel / spirala | 1 | 15–30 |
| 8 | Złączki (konektory, końcówki, WAGO) | 1 | 10–20 |
| 9 | Kabel USB (ELM -> Pi) z kątowym wtykiem, ok. 1,5 m | 1 | 15–30 |
| 10 | Opaski + samoprzylepne uchwyty na opaski | 1 | 15–25 |
| 11 | Taśma tekstylna Tesa / filc | 1 | 15–25 |
| 12 | Taśma 3M VHB (do podpórki, opcjonalnie) | 1 | 20–35 |
| 13 | Radiator + opcjonalny wentylator 30 mm | 1 | 15–35 |
| 14 | Śruby M2,5 / M3, dystanse, nakrętki | 1 | 20–35 |
| 15 | Filament ASA czarny matowy 1 kg (+ próbka zielonego) | 1 | 90–140 (+20–40) |
| 16 | Moduł opóźnionego wyłączenia / mini-UPS / car-UPS | 1 | 40–150 |
| 17 | Miernik uniwersalny (jeśli nie masz) | 1 | 40–70 |
| | **Suma bez Pi i ekranu (bez UPS i miernika)** | | **ok. 320–560** |

## 6. Wydruk 3D: `docs/mount.scad`

Parametryczny szkic wariantu A: `cradle` (obudowa z oknem), `lid` (pokrywa z wentylacją), `vent_plate` (płytka), `vent_hook` (2 szt.). Wymiary urządzenia wpisujesz w sekcjach 1–5 pliku. **Szkic nie był kompilowany ani drukowany** (brak OpenSCAD i sprzętu), może zawierać błędy: otwórz w OpenSCAD, ustaw `part="assembly"` i sprawdź podgląd, potem `part="cradle"`.

Kolejność:

1. Makieta z kartonu i pomiar auta (sekcja 7).
2. Wydruk samego `cradle` w taniej warstwie (0,28 mm, PETG/PLA tylko do **przymiarki**, nie do auta) i sprawdzenie pasowania Pi+ekran, portów i okna.
3. Poprawa parametrów, wydruk docelowy w ASA.
4. `vent_hook`: przymiarka do kratki, test obciążenia na stole, potem w aucie.
5. Test przez kilka dni (upał/mróz, wibracje, zasilanie).

## 7. Pomiary do zdjęcia suwmiarką (lista dla Ciebie)

Obudowa RPi z ekranem (zmierz gotowy stos, tak jak będzie zamontowany):

- [ ] szerokość × wysokość × głębokość (od przodu ekranu do najdalej wystającego punktu z tyłu, wraz z pinami GPIO/złączami),
- [ ] wymiary i położenie **widocznego obszaru ekranu** (bez ramki), przesunięcie względem środka obudowy,
- [ ] położenie, szerokość i wysokość portów: USB-C (zasilanie), USB-A (adapter), HDMI/Ethernet jeśli używane, slot SD (jeśli wymaga dostępu),
- [ ] wystające elementy z tyłu (radiator, wentylator, piny): ile mm wystaje i gdzie,
- [ ] otwory montażowe ekranu/Pi (jeśli chcesz mocować wprost),
- [ ] waga stosu (waga kuchenna).

Miejsce w aucie:

- [ ] **środkowa kratka nawiewu:** wymiar zewnętrzny otworu, **szczelina między lamelami** (przy lamelach otwartych i zamkniętych), grubość lameli, głębokość pod kratką, czy lamele są wyjmowane,
- [ ] płaski fragment panelu pod kratką/nad radiem, na którym można oprzeć podpórkę (wymiary, faktura, nachylenie),
- [ ] odstęp od radia i klawiszy (czy nic nie zasłonisz),
- [ ] odległość kratka → gniazdo OBD i → skrzynka bezpieczników (wzdłuż planowanej trasy kabla),
- [ ] w wariancie C: wymiary gniazda popielniczki/schowka (szerokość, wysokość, głębokość, promienie narożników),
- [ ] linia wzroku: czy z pozycji kierowcy ekran zasłania drogę lub zegary (makieta z kartonu).

## 8. Co sprawdzić na miejscu (podsumowanie)

1. Jakie poduszki powietrzne ma auto i gdzie (instrukcja). Wszystko poza ich strefą.
2. Czy bezpiecznik gniazda zapalniczki jest po zapłonie (miernik), jaki typ i rozmiar bezpiecznika, gdzie jest skrzynka.
3. Wymiary i wytrzymałość lameli kratki, czy da się założyć hak.
4. Położenie gniazda OBD i czy adapter nie koliduje z kolanem.
5. Czy zimą nawiew nie grzeje za mocno Pi (termometr: `vcgencmd measure_temp`).
6. Czy ekran jest czytelny w słońcu i nie oślepia nocą (przyciemnienie przez backlight, ew. nocna paleta zielona).
7. Przepisy: przy przeglądzie i w razie wypadku nic nie może wystawać ostro ani zasłaniać widoku.
