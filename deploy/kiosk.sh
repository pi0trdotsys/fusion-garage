#!/bin/sh
# Uruchom z autostartu sesji graficznej (np. ~/.config/autostart/fusion-kiosk.desktop z Exec=/home/pi/fusion-garage/deploy/kiosk.sh).
# Czeka az serwer ruszy, potem otwiera dashboard na calym ekranie.
until curl -s -o /dev/null http://localhost:8000/dashboard; do sleep 2; done
exec chromium-browser --kiosk --noerrdialogs --disable-infobars --check-for-update-interval=31536000 http://localhost:8000/dashboard
