#!/usr/bin/env bash
# Сносит Xfce и Thunar, ставит gwenview/mpv/okular/yazi.
# apt будет спрашивать подтверждение: ЧИТАЙ список перед "Y".
set -e

echo ">> 1/5 Страхую то, что нужно и без Xfce (чтобы autoremove не снёс)"
dm=$(basename "$(cat /etc/X11/default-display-manager 2>/dev/null)" 2>/dev/null || true)
keep="$dm lightdm-gtk-greeter slick-greeter xserver-xorg xserver-xorg-core xinit dbus-x11 \
network-manager pipewire pipewire-pulse wireplumber gnome-themes-extra papirus-icon-theme \
adwaita-icon-theme xdg-user-dirs xdg-utils x11-xserver-utils xinput libglib2.0-bin \
xdg-desktop-portal xdg-desktop-portal-gtk policykit-1 polkitd udisks2 gvfs"
for p in $keep; do
  [ -n "$p" ] && dpkg -s "$p" >/dev/null 2>&1 && sudo apt-mark manual "$p" >/dev/null && echo "   оставляю: $p"
done

echo ">> 2/5 Ищу пакеты Xfce"
pkgs=$(dpkg-query -W -f='${db:Status-Abbrev} ${Package}\n' | awk '$1=="ii"{print $2}' | \
  grep -E '^(task-xfce|xfce4|xfce-|xfwm4|xfdesktop4|xfconf|libxfce4|libxfconf|exo-utils|libexo|garcon|libgarcon|thunar|tumbler|mousepad|ristretto|parole|xfburn|orage|catfish|xfce4-clipman)' || true)
echo "$pkgs" | tr '\n' ' '; echo

echo ">> 3/5 Удаляю (проверь список!)"
[ -n "$pkgs" ] && sudo apt purge $pkgs

echo ">> 4/5 Подчищаю осиротевшие зависимости (тоже проверь список!)"
sudo apt autoremove --purge

echo ">> 5/5 Ставлю новые приложения"
sudo apt install gwenview mpv okular
sudo apt install yazi || echo "!! yazi не нашёлся в репах — скажи Claude, поставим по-другому"

# браузер по умолчанию вместо xfce4-web-browser
for b in firefox.desktop firefox-esr.desktop; do
  if [ -f "/usr/share/applications/$b" ]; then
    xdg-mime default "$b" x-scheme-handler/http x-scheme-handler/https text/html
    echo "   браузер по умолчанию: $b"; break
  fi
done

echo ">> Хвосты конфигов Xfce в ~/.config"
rm -rf ~/.config/xfce4 ~/.config/Thunar ~/.config/Mousepad ~/.config/ristretto \
       ~/.config/autostart/xfce4-clipman-plugin-autostart.desktop
echo ">> Готово! Перезапусти i3: Meta+Ctrl+R"
