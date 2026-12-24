#!/bin/sh
# Przygotowanie RPi do pracy z systemem tylko do odczytu.
# Uruchom RAZ, jako root, na RPi - PO zainstalowaniu i przetestowaniu aplikacji:
#     sudo sh deploy/setup-readonly.sh /dev/mmcblk0
#
# Co robi:
#   1. tworzy partycje danych (ext4, etykieta FUSIONDATA) w WOLNYM miejscu na koncu karty,
#   2. dopisuje ja do /etc/fstab jako /data (opcje: noatime,sync,nofail),
#   3. kopiuje istniejaca baze dziennika do /data/garage.db,
# NIE wlacza overlayu - to ostatni krok, wykonany recznie (patrz koniec skryptu).
#
# Komunikaty: polskie w polskim systemie, w innym angielskie. FUSION_LANG=pl albo FUSION_LANG=en wybiera na sztywno:
#     sudo FUSION_LANG=en sh deploy/setup-readonly.sh /dev/mmcblk0
set -eu

case "${FUSION_LANG:-${LC_ALL:-${LC_MESSAGES:-${LANG:-}}}}" in pl*) L=pl;; *) L=en;; esac
say() { if [ "$L" = pl ]; then echo "$1"; else echo "$2"; fi; }  # say "po polsku" "in English"

[ $# -ge 1 ] || { say "Podaj urzadzenie karty, np. /dev/mmcblk0" "Give the card device, e.g. /dev/mmcblk0" >&2; exit 2; }
DEV="$1"
OWNER="${SUDO_USER:-pi}"
APP_DIR="$(cd "$(dirname "$0")/.." && pwd)"

[ "$(id -u)" -eq 0 ] || { say "Uruchom jako root (sudo)." "Run as root (sudo)."; exit 1; }
[ -b "$DEV" ] || { say "$DEV nie jest urzadzeniem blokowym." "$DEV is not a block device."; exit 1; }
command -v parted >/dev/null || { say "Brak 'parted': sudo apt install parted" "'parted' is missing: sudo apt install parted"; exit 1; }

if blkid -L FUSIONDATA >/dev/null 2>&1; then
  say "Partycja FUSIONDATA juz istnieje ($(blkid -L FUSIONDATA)) - pomijam tworzenie." \
    "The FUSIONDATA partition already exists ($(blkid -L FUSIONDATA)) - not creating it again."
else
  # Szukamy wolnego miejsca ZA ostatnia partycja (>= 128 MB).
  FREE="$(parted -m -s "$DEV" unit MB print free | awk -F: '$5=="free" {start=$2; size=$4} END {print start" "size}')"
  START="${FREE% *}"; SIZE="${FREE#* }"
  START="${START%MB}"; SIZE="${SIZE%MB}"
  case "$SIZE" in ''|*[!0-9.]*) SIZE=0;; esac
  if [ "${SIZE%.*}" -lt 128 ]; then
    if [ "$L" = pl ]; then cat <<MSG
Na koncu karty nie ma wolnego miejsca (>= 128 MB), wiec nie ma gdzie zalozyc partycji danych.
System po pierwszym uruchomieniu rozciaga partycje glowna na cala karte. Rozwiazania:
  - zmniejsz partycje glowna (ext4) na innym komputerze (np. GParted, karta wpieta w czytnik) i uruchom skrypt ponownie,
  - albo wgraj system od nowa i przed pierwszym startem usun z cmdline.txt wpis init=/usr/lib/raspberrypi-sys-mods/firstboot
    (wtedy partycja glowna nie zostanie rozciagnieta), a potem zmniejsz ja i dodaj wolne miejsce recznie.
Nic nie zostalo zmienione.
MSG
    else cat <<MSG
There is no free space (>= 128 MB) at the end of the card, so there is no room for the data partition.
On first boot the system stretches the main partition over the whole card. Ways out:
  - shrink the main partition (ext4) on another computer (e.g. GParted, card in a reader) and run this script again,
  - or write the system again and, before the first boot, remove init=/usr/lib/raspberrypi-sys-mods/firstboot
    from cmdline.txt (the main partition is then not stretched), shrink it and add the free space by hand.
Nothing has been changed.
MSG
    fi
    exit 2
  fi
  say "Tworze partycje danych od ${START} MB (wolne: ${SIZE} MB)..." \
    "Creating the data partition from ${START} MB (free: ${SIZE} MB)..."
  parted -s "$DEV" mkpart primary ext4 "${START}MB" 100%
  partprobe "$DEV"; sleep 2
  PART="$(lsblk -nrpo NAME "$DEV" | tail -n 1)"
  mkfs.ext4 -F -L FUSIONDATA "$PART"
fi

mkdir -p /data
grep -q 'LABEL=FUSIONDATA' /etc/fstab || \
  echo 'LABEL=FUSIONDATA  /data  ext4  defaults,noatime,sync,nofail  0  2' >> /etc/fstab
mount /data || mount -a
chown "$OWNER":"$OWNER" /data

if [ -f "$APP_DIR/garage.db" ] && [ ! -f /data/garage.db ]; then
  cp -p "$APP_DIR/garage.db" /data/garage.db
  chown "$OWNER":"$OWNER" /data/garage.db
  say "Skopiowano dotychczasowy dziennik do /data/garage.db" "Copied the current logbook to /data/garage.db"
fi

if [ "$L" = pl ]; then cat <<MSG

Gotowe: /data jest zapisywalny i zapisuje synchronicznie.
Dalsze kroki (w tej kolejnosci):
  1. sudo cp $APP_DIR/deploy/fusion-garage.service /etc/systemd/system/   (juz ma FUSION_DB=/data/garage.db)
     sudo systemctl daemon-reload && sudo systemctl restart fusion-garage
     Sprawdz w dzienniku, czy wpisy sa na miejscu.
  2. DOPIERO POTEM wlacz overlay (ostatni krok - po nim zmiany w systemie znikaja przy restarcie):
     sudo raspi-config nonint enable_overlayfs
     sudo raspi-config nonint enable_bootro
     sudo reboot
     (reczne menu: raspi-config -> Performance Options -> Overlay File System)
  3. Aktualizacja aplikacji pozniej: sudo raspi-config nonint disable_overlayfs && sudo reboot,
     zmien co trzeba, potem wlacz overlay ponownie.
MSG
else cat <<MSG

Done: /data is writable and saves every change at once.
Next steps (in this order):
  1. sudo cp $APP_DIR/deploy/fusion-garage.service /etc/systemd/system/   (it already has FUSION_DB=/data/garage.db)
     sudo systemctl daemon-reload && sudo systemctl restart fusion-garage
     Check in the logbook that your entries are there.
  2. ONLY THEN turn the overlay on (the last step - after it, changes to the system disappear on restart):
     sudo raspi-config nonint enable_overlayfs
     sudo raspi-config nonint enable_bootro
     sudo reboot
     (in the menu: raspi-config -> Performance Options -> Overlay File System)
  3. To update the app later: sudo raspi-config nonint disable_overlayfs && sudo reboot,
     change what you need, then turn the overlay on again.
MSG
fi
