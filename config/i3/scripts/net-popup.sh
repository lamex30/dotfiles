#!/bin/sh
# net-popup launcher with a toggle: a second click on the panel closes it.
if pgrep -f 'i3/scripts/net-popup.py' >/dev/null 2>&1; then
  pkill -f 'i3/scripts/net-popup.py'
else
  exec python3 ~/.config/i3/scripts/net-popup.py
fi