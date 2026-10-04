#!/bin/sh
# Test: does Telegram pick up changes of the already-applied theme file?
#   tg-test.sh green   -> rewrites the theme with an obviously green accent
#   tg-test.sh restore -> regenerates the real theme from the wallpaper
T="$HOME/.config/i3/telegram/wired.tdesktop-theme"
case "$1" in
  green)
    python3 - "$T" <<'PY'
import json, os, sys, zipfile, io
t = sys.argv[1]
c = json.load(open(os.path.expanduser("~/.config/i3/colors.json")))
z = zipfile.ZipFile(t); colors = z.read("colors.tdesktop-theme").decode(); bg = z.read("background.jpg"); z.close()
for k in ("accent", "accent2"): colors = colors.replace(c[k], "#22dd66")
with zipfile.ZipFile(t, "w", zipfile.ZIP_DEFLATED) as z2:
    z2.writestr("colors.tdesktop-theme", colors); z2.writestr("background.jpg", bg)
PY
    echo "theme file is now GREEN. Look at Telegram (don't click anything)." ;;
  restore)
    python3 ~/.config/i3/scripts/theme.py --force >/dev/null && echo "real theme restored" ;;
esac
