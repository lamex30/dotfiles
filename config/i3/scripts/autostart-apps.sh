#!/bin/sh
# Session bootstrap for i3 (Void Linux).
# Everything here is optional: each app is guarded so a missing binary never
# leaves an error in autostart.log or blocks the session.
LOG="$HOME/.config/i3/autostart.log"
exec >"$LOG" 2>&1
echo "== $(date '+%T') autostart begins"

# --- sound -----------------------------------------------------------------
# Void has no systemd user session, so the user runit service for pulseaudio
# never gets supervised. Start it from the session instead, once.
if ! pactl info >/dev/null 2>&1; then
  echo "-- $(date '+%T') starting pulseaudio"
  pulseaudio --daemonize=no --exit-idle-time=-1 --disallow-exit &
  for _ in 1 2 3 4 5 6 7 8 9 10; do
    pactl info >/dev/null 2>&1 && break
    sleep 0.5
  done
fi
pactl info >/dev/null 2>&1 && echo "-- $(date '+%T') audio: OK ($(( $(pactl list sinks short 2>/dev/null | wc -l) )) sink(s))" \
  || echo "-- $(date '+%T') audio: FAILED"

# --- session environment ---------------------------------------------------
# No --systemd here: Void has no systemd user manager to notify.
dbus-update-activation-environment \
  DISPLAY XAUTHORITY XDG_CURRENT_DESKTOP XDG_SESSION_TYPE \
  QT_QPA_PLATFORMTHEME PATH 2>/dev/null

# --- tray ------------------------------------------------------------------
# snixembed bridges StatusNotifierItem (Qt6 tray icons) into polybar's tray.
command -v snixembed >/dev/null 2>&1 && {
  pkill -x snixembed 2>/dev/null
  snixembed --fork 2>/dev/null || snixembed &
}

# --- clipboard -------------------------------------------------------------
# parcellite is the clipboard manager; clip.sh reads its history file.
command -v parcellite >/dev/null 2>&1 && pgrep -x parcellite >/dev/null 2>&1 || {
  command -v parcellite >/dev/null 2>&1 && parcellite -n >/dev/null 2>&1 &
}

# --- tray apps -------------------------------------------------------------
echo "-- $(date '+%T') before apps"
# Give the polybar tray a moment to map before apps minimise into it.
sleep 3
echo "-- $(date '+%T') starting apps"

command -v flatpak >/dev/null 2>&1 && { flatpak run org.telegram.desktop -startintray & }
[ -x /opt/Throne/Throne ] && /opt/Throne/Throne -tray -appdata &

# OBS without the KDE platform theme uses the classic tray icon polybar shows.
command -v obs >/dev/null 2>&1 && {
  env -u QT_QPA_PLATFORMTHEME obs --minimize-to-tray --startreplaybuffer &
}

( sleep 30
  echo "-- $(date '+%T') +30s"
  pgrep -a -f 'obs|telegram|Throne|portal|snixembed' 2>/dev/null | head -20
) &

wait