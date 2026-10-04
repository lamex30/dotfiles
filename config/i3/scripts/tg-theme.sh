#!/bin/sh
# Opens the generated wallpaper theme in Telegram Desktop (it shows a preview
# -> "Apply"). The theme file itself is written by theme.py from the wallpaper
# palette into ~/.config/i3/telegram/wired.tdesktop-theme.
#
# The Void package installs the binary as "Telegram", not "telegram-desktop",
# so check for both. /opt/Throne/Throne is only a launcher that sets up the
# Xray proxy and then execs the same Telegram binary - no reason to use it.
T="$HOME/.config/i3/telegram/wired.tdesktop-theme"
[ -f "$T" ] || exit 0

if command -v flatpak >/dev/null 2>&1 && flatpak info org.telegram.desktop >/dev/null 2>&1; then
  exec flatpak run --file-forwarding org.telegram.desktop -- @@ "$T" @@
fi
for bin in telegram-desktop Telegram; do
  p=$(command -v "$bin" 2>/dev/null) && exec "$p" -- "$T"
done

echo "tg-theme: Telegram Desktop не найден" >&2
exit 1