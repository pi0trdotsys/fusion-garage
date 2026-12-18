// =====================================================================
// Fusion Garage - uchwyt mini-dashboardu (RPi 4 + ekran 3,5" GPIO)
// Wariant A z docs/montaz.md: mocowanie na kratce nawiewu (hak za lamele)
//
// STATUS: WSTEPNY SZKIC. Nie byl kompilowany ani drukowany (autor nie mial
// OpenSCAD-a ani sprzetu). Wszystkie wymiary to PLACEHOLDERY - zmierz
// suwmiarka (lista w docs/montaz.md, sekcja 7) i wpisz ponizej.
// Zrob najpierw probny wydruk samej obudowy (part="cradle") w PLA/PETG
// z cienka warstwa 0.28 mm, zeby sprawdzic pasowanie, i dopiero potem ASA.
//
// Czesci (zmienna `part`):
//   "cradle"      - przednia obudowa z oknem ekranu (druk: front w dol)
//   "lid"         - tylna pokrywa z otworami wentylacyjnymi (druk: plasko)
//   "vent_plate"  - plytka laczaca pokrywe z hakami (druk: plasko)
//   "vent_hook"   - hak za lamele kratki, wydrukuj 2 szt.
//                   (druk: profil litery L lezy na stole = warstwy wzdluz haka)
//   "assembly"    - podglad zlozenia (tylko do ogladania, nie do druku)
// =====================================================================

part = "assembly";   // "cradle" | "lid" | "vent_plate" | "vent_hook" | "assembly"

// ---------- 1. URZADZENIE: obudowa RPi z nalozonym ekranem [ZMIERZ] ----------
dev_w   = 100;   // szerokosc (os pozioma przy montazu), mm
dev_h   = 70;    // wysokosc (os pionowa), mm
dev_d   = 35;    // glebokosc od przodu ekranu do tylu obudowy, mm
fit     = 0.4;   // luz wokol urzadzenia (0.3-0.5 dla FDM)

// ---------- 2. OKNO EKRANU [ZMIERZ: tylko obszar widoczny, bez ramki] ----------
scr_w     = 74;  // szerokosc obszaru widocznego, mm
scr_h     = 50;  // wysokosc obszaru widocznego, mm
scr_off_x = 0;   // przesuniecie okna wzgledem srodka urzadzenia (+ = w prawo)
scr_off_y = 0;   // jw. (+ = w gore)

// ---------- 3. SCIANKI ----------
wall    = 2.4;   // sciany boczne (= 6 x 0.4 mm dyszy)
bezel_t = 2.4;   // grubosc plyty przedniej wokol okna
lid_t   = 3.0;   // grubosc tylnej pokrywy
corner_r = 3;    // promien zaokraglenia naroży

// ---------- 4. WENTYLACJA ----------
top_slots     = 7;     // liczba szczelin w gornej scianie (cieplo idzie w gore)
top_slot_w    = 2.0;
top_slot_pitch = 5.0;
top_slot_len  = 14;    // dlugosc szczeliny w glab obudowy (os z)
lid_slots     = 5;     // liczba poziomych szczelin w pokrywie
lid_slot_w    = 2.5;
lid_slot_pitch = 7;

// ---------- 5. WYCIECIA NA PORTY [ZMIERZ] ----------
// [ strona ("L","R","T","B"), przesuniecie wzdluz boku od srodka, szerokosc,
//   wysokosc (w osi z), polozenie srodka wyciecia mierzone od wewn. strony
//   plyty przedniej w glab obudowy ]
// Domyslne wartosci to tylko przyklad - dopasuj do swojej obudowy.
ports = [
  ["L",  0, 12, 8, 24],   // np. zasilanie USB-C
  ["R",  0, 16, 16, 24],  // np. USB-A od adaptera ELM327 (+ ew. Ethernet)
  ["B", 20, 14, 8, 24]    // np. szczelina na wyjscie kabla / SD
];

// ---------- 6. SRUBY ----------
ear_r      = 5;      // promien uszka (srodnik)
ear_hole   = 2.6;    // otwor pod wkret samogwintujacy M3 w obudowie
lid_hole   = 3.4;    // otwor przelotowy M3 w pokrywie/plytce
ear_x_frac = 0.30;   // polozenie uszek: +/- ow*ear_x_frac od srodka (gora i dol)

// ---------- 7. MOCOWANIE NA KRATCE NAWIEWU [ZMIERZ kratke] ----------
louver_gap  = 6.0;   // wolna szczelina miedzy lamelami (pion), mm
blade_t     = 2.6;   // grubosc ostrza haka (musi byc < louver_gap - 1.0)
hook_len    = 45;    // dlugosc ostrza wchodzacego w kratke, mm
hook_w      = 12;    // szerokosc haka (os pozioma), mm
barb_h      = 1.6;   // wysokosc zadziora
barb_len    = 6;     // dlugosc zadziora
flange_len  = 20;    // dlugosc stopki z otworem M3
hook_spacing = 50;   // rozstaw dwoch hakow (pozioma odleglosc osi), mm
plate_h     = 36;    // wysokosc plytki laczacej
plate_t     = 3.0;   // grubosc plytki
slot_travel = 12;    // zakres regulacji wysokosci haka w plytce, mm

// ---------- pomocnicze (nie zmieniaj) ----------
$fn = 48;
ow = dev_w + 2*(fit + wall);                // wymiar zewn. obudowy, x
oh = dev_h + 2*(fit + wall);                // wymiar zewn. obudowy, y
od = bezel_t + dev_d + fit;                 // glebokosc obudowy (z), pokrywa osobno
vm_hole_x = ow/2 - 8;                       // otwory plytka<->pokrywa (+/-x, y=0)

module rrect(w, h, d, r) {                  // zaokraglony prostopadloscian, srodek w XY
  hull() for (sx=[-1,1], sy=[-1,1])
    translate([sx*(w/2 - r), sy*(h/2 - r), 0]) cylinder(r=r, h=d);
}

module ear(sy, sx) {                        // uszko na gornej/dolnej krawedzi
  translate([sx*ow*ear_x_frac, sy*(oh/2 + ear_r - 1.5), 0]) difference() {
    union() {
      cylinder(r=ear_r, h=od);
      translate([-ear_r, (sy>0 ? -ear_r : 0), 0]) cube([2*ear_r, ear_r, od]); // laczy uszko z korpusem
    }
    translate([0,0,od-14]) cylinder(d=ear_hole, h=15);
  }
}

module port_cut(p) {
  s=p[0]; off=p[1]; w=p[2]; h=p[3]; zc=p[4];
  if (s=="L") translate([-ow/2, off, bezel_t+zc]) cube([wall*3, w, h], center=true);
  if (s=="R") translate([ ow/2, off, bezel_t+zc]) cube([wall*3, w, h], center=true);
  if (s=="T") translate([off,  oh/2, bezel_t+zc]) cube([w, wall*3, h], center=true);
  if (s=="B") translate([off, -oh/2, bezel_t+zc]) cube([w, wall*3, h], center=true);
}

// ---------- CZESC: obudowa przednia ----------
module cradle() {
  difference() {
    union() {
      rrect(ow, oh, od, corner_r);
      for (sy=[-1,1], sx=[-1,1]) ear(sy, sx);
    }
    // wnetrze na urzadzenie (otwarte od tylu)
    translate([0,0,bezel_t]) rrect(dev_w + 2*fit, dev_h + 2*fit, od, corner_r - 1);
    // okno ekranu
    translate([scr_off_x - scr_w/2, scr_off_y - scr_h/2, -1]) cube([scr_w, scr_h, bezel_t + 2]);
    // szczeliny wentylacyjne w gornej scianie
    for (i=[0:top_slots-1])
      translate([(i-(top_slots-1)/2)*top_slot_pitch - top_slot_w/2, oh/2 - wall - 1, bezel_t + 4])
        cube([top_slot_w, wall + 2, top_slot_len]);
    // porty
    for (p = ports) port_cut(p);
  }
}

// ---------- CZESC: pokrywa tylna ----------
module lid() {
  difference() {
    union() {
      rrect(ow, oh, lid_t, corner_r);
      for (sy=[-1,1], sx=[-1,1])
        translate([sx*ow*ear_x_frac, sy*(oh/2 + ear_r - 1.5), 0]) {
          cylinder(r=ear_r, h=lid_t);
          translate([-ear_r, (sy>0 ? -ear_r : 0), 0]) cube([2*ear_r, ear_r, lid_t]);
        }
    }
    // otwory na wkrety w uszkach
    for (sy=[-1,1], sx=[-1,1])
      translate([sx*ow*ear_x_frac, sy*(oh/2 + ear_r - 1.5), -1]) cylinder(d=lid_hole, h=lid_t+2);
    // szczeliny wentylacyjne
    for (j=[0:lid_slots-1])
      translate([-(ow-36)/2, (j-(lid_slots-1)/2)*lid_slot_pitch - lid_slot_w/2, -1])
        cube([ow-36, lid_slot_w, lid_t+2]);
    // otwory do plytki z hakami
    for (sx=[-1,1]) translate([sx*vm_hole_x, 0, -1]) cylinder(d=lid_hole, h=lid_t+2);
  }
}

// ---------- CZESC: plytka laczaca pokrywe z hakami ----------
module vent_plate() {
  pw = 2*vm_hole_x + 16;
  difference() {
    translate([0,0,0]) rrect(pw, plate_h, plate_t, 3);
    for (sx=[-1,1]) translate([sx*vm_hole_x, 0, -1]) cylinder(d=lid_hole, h=plate_t+2);
    // dwa pionowe podluzne otwory do regulacji wysokosci hakow
    for (sx=[-1,1]) hull() for (dy=[-slot_travel/2, slot_travel/2])
      translate([sx*hook_spacing/2, dy, -1]) cylinder(d=lid_hole, h=plate_t+2);
  }
}

// ---------- CZESC: hak za lamele ----------
// Profil litery L w plaszczyznie XY, wyciagniety o hook_w w osi Z.
// Drukuj lezac na boku (os Z modelu = pionowo w slicerze).
// Stopke przykreca sie M3 + nakretka (kieszen sześciokątna dodaj w razie potrzeby).
module vent_hook() {
  difference() {
    linear_extrude(height=hook_w) union() {
      translate([0, 0]) square([blade_t, hook_len]);                          // ostrze
      translate([-flange_len, 0]) square([flange_len + blade_t, blade_t]);     // stopka
      polygon([[blade_t, hook_len - barb_len],                                 // zadzior
               [blade_t + barb_h, hook_len],
               [blade_t, hook_len]]);
    }
    // otwor M3 w stopce (os wzdluz Y)
    translate([-flange_len/2, -1, hook_w/2]) rotate([-90,0,0]) cylinder(d=lid_hole, h=blade_t+2);
  }
}

// ---------- PODGLAD ZLOZENIA ----------
module assembly() {
  color("#222") translate([0,0,0]) cradle();
  color("#333") translate([0,0,od]) lid();
  color("#2a2") translate([0,0,od+lid_t]) vent_plate();
  zb = od + lid_t + plate_t;                       // tylna plaszczyzna plytki
  for (sx=[-1,1])
    // lokalne x->swiat y, lokalne y->swiat z, lokalne z->swiat x
    translate([sx*hook_spacing/2 - hook_w/2, 0, zb])
      rotate([90,0,90]) vent_hook();
}

if (part=="cradle")     cradle();
if (part=="lid")        lid();
if (part=="vent_plate") vent_plate();
if (part=="vent_hook")  vent_hook();
if (part=="assembly")   assembly();
