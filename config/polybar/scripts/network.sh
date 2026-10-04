#!/bin/sh
# network icon for polybar: bars by signal, dimmed when there is no link.
# Wired connection takes the icon over entirely (no separate ethernet glyph).
# Colours are left to the bar (no %{F...} here) so this widget looks like the
# bluetooth/pulseaudio ones next to it.
nmcli -t -f DEVICE,TYPE,STATE device status 2>/dev/null | {
  NM=$(cat)

  if printf '%s\n' "$NM" | grep -qE '^[^:]+:ethernet:connected'; then
    echo "%{T3}󰈠%{T-}"
    exit 0
  fi

  WIFI=$(printf '%s\n' "$NM" | awk -F: '$2=="wifi" && $3=="connected"{print $1; exit}')
  if [ -z "$WIFI" ]; then
    # no link: dimmed icon plus a warning dot
    echo "%{T3}󰤨%{T-} %{T3}󰼭%{T-}"
    exit 0
  fi

  SIG=$(nmcli -t -f SIGNAL device wifi list ifname "$WIFI" 2>/dev/null | awk 'NR==1{print $1}')
  case "${SIG:-0}" in
    ''|*[!0-9]*) SIG=0 ;;
  esac

  GLYPH=󰤨
  [ "$SIG" -ge 80 ] && GLYPH=󰤨
  [ "$SIG" -ge 60 ] && GLYPH=󰤥
  [ "$SIG" -ge 40 ] && GLYPH=󰤦
  [ "$SIG" -ge 20 ] && GLYPH=󰤧

  echo "%{T3}$GLYPH%{T-}"
}