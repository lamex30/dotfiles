#!/bin/sh
# Calendar popup launcher with a toggle.
if pgrep -f 'i3/scripts/cal-popup.py' >/dev/null 2>&1; then
  pkill -f 'i3/scripts/cal-popup.py'
else
  exec python3 ~/.config/i3/scripts/cal-popup.py
fi
