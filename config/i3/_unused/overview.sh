#!/bin/sh
if pgrep -f "i3/scripts/overview.py" >/dev/null; then pkill -f "i3/scripts/overview.py"; rm -f "${XDG_RUNTIME_DIR:-/tmp}/ws-thumbs/.overview-open"
else exec python3 ~/.config/i3/scripts/overview.py; fi
