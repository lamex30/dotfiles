#!/bin/sh
pkill -f "i3/scripts/ws-cache.py"
exec python3 ~/.config/i3/scripts/ws-cache.py
