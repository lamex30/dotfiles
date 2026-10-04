#!/bin/sh
# Fullscreen power menu (grid): shut down / reboot / sleep / log out
i=$(printf '%b' "<span font_desc='JetBrainsMono Nerd Font 48'>󰐥</span>\nShut down|<span font_desc='JetBrainsMono Nerd Font 48'>󰜉</span>\nReboot|<span font_desc='JetBrainsMono Nerd Font 48'>󰤄</span>\nSleep|<span font_desc='JetBrainsMono Nerd Font 48'>󰍃</span>\nLog out" |
  rofi -dmenu -sep '|' -eh 5 -l 1 -markup-rows -format i -no-custom -theme ~/.config/rofi/power.rasi \
       -hover-select -me-select-entry '' -me-accept-entry MousePrimary) || exit 0
# Void Linux runs runit + elogind, there is no systemctl - power actions go
# through loginctl (session-aware, polkit-authenticated) with a plain-binary
# fallback. "Sleep" starts the dotfiles' own lock screen in the background so
# the session stays locked across the suspend.
case "$i" in
  0) loginctl poweroff || poweroff ;;
  1) loginctl reboot   || reboot ;;
  2) [ -x "$HOME/.config/i3/scripts/lock.sh" ] && "$HOME/.config/i3/scripts/lock.sh" >/dev/null 2>&1 &
     sleep 1; loginctl suspend || echo freeze > /sys/power/state ;;
  3) i3-msg exit ;;
esac
