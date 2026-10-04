#!/bin/sh
# wallpaper.sh            -> apply current ~/.config/i3/wallpaper.*
# wallpaper.sh /path/img  -> make it the wallpaper and retheme everything
if [ -n "$1" ]; then
  ext="${1##*.}"
  for f in ~/.config/i3/wallpaper.*; do [ -e "$f" ] && mv "$f" "$f.old"; done
  cp "$1" ~/.config/i3/wallpaper."$ext" && rm -f ~/.config/i3/wallpaper.*.old
fi
feh --no-fehbg --bg-fill ~/.config/i3/wallpaper.* 2>/dev/null
if python3 ~/.config/i3/scripts/theme.py >/dev/null; then
  # i3 "reload" re-reads the window border colors but does NOT re-run exec_always,
  # so everything that bakes colors in at start is restarted here explicitly
  i3-msg reload >/dev/null
  dunstctl reload 2>/dev/null
  ~/.config/polybar/launch.sh
  setsid -f ~/.config/i3/scripts/osd.sh >/dev/null 2>&1
  setsid -f ~/.config/i3/scripts/clock-hover.sh >/dev/null 2>&1
  # Telegram: push the new palette into the client's theme folder. The running
  # client only re-reads it on its next start, so restart it to re-theme live.
  if pgrep -x Telegram >/dev/null 2>&1 || pgrep -f "Throne/Throne" >/dev/null 2>&1; then
    python3 ~/.config/i3/scripts/tg-sync-theme.py >/dev/null 2>&1
    pkill -x Telegram 2>/dev/null
    pkill -f "Throne/Throne" 2>/dev/null
    sleep 1
    if [ -x /opt/Throne/Throne ]; then
      setsid -f /opt/Throne/Throne -tray -appdata >/dev/null 2>&1
    else
      setsid -f Telegram -startintray >/dev/null 2>&1
    fi
  else
    python3 ~/.config/i3/scripts/tg-sync-theme.py >/dev/null 2>&1
  fi
fi
