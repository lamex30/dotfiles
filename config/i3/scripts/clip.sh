#!/bin/sh
# Clipboard history popup at the mouse cursor (rofi + parcellite)
# Parcellite's history file is binary, so clip-history.py parses it: it prints
# "index<TAB>text" for the menu and the full text of a chosen entry on --raw.
HIST="$HOME/.local/share/parcellite/history"
PARSE="$HOME/.config/i3/scripts/clip-history.py"
[ -f "$HIST" ] || exit 0

list=$(python3 "$PARSE" 30) || exit 0
[ -z "$list" ] && exit 0

sel=$(printf '%s\n' "$list" | rofi -dmenu -i -monitor -3 -theme ~/.config/rofi/clip.rasi \
      -display-columns 2 -display-column-separator '\t' -no-custom \
      -hover-select -me-select-entry '' -me-accept-entry MousePrimary) || exit 0
idx=$(printf '%s' "$sel" | cut -f1)
[ -z "$idx" ] && exit 0

# rofi only showed a flattened preview, so fetch the full text back
text=$(python3 "$PARSE" --raw "$idx") || exit 0
[ -z "$text" ] && exit 0

printf '%s' "$text" | xclip -selection clipboard
xdotool key --clearmodifiers --clearmodifiers ctrl+v