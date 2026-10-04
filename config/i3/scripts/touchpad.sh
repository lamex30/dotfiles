#!/bin/sh
# touchpad.sh toggle|on|off   (shows the state in the OSD)
FIFO="${XDG_RUNTIME_DIR:-/tmp}/osd.fifo"
ids=$(xinput list | grep -i 'touchpad' | sed -n 's/.*id=\([0-9]*\).*/\1/p')
[ -z "$ids" ] && exit 0
first=$(echo "$ids" | head -1)
state=$(xinput list-props "$first" | awk -F: '/Device Enabled/{gsub(/[ \t]/,"",$2); print $2}')
case "$1" in
  on) new=1 ;; off) new=0 ;; *) [ "$state" = "1" ] && new=0 || new=1 ;;
esac
for id in $ids; do xinput set-prop "$id" "Device Enabled" "$new"; done
[ "$1" = "off" ] && [ -z "$2" ] && exit 0   # silent at login
msg="Touchpad off"; [ "$new" = "1" ] && msg="Touchpad on"
[ -p "$FIFO" ] && printf '%s\n' "$msg" | timeout 0.3 tee "$FIFO" >/dev/null
