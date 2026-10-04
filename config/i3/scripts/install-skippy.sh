#!/bin/sh
# Installs skippy-xd (window overview). Uses the Debian package if it exists, otherwise builds it.
set -e
if apt-cache show skippy-xd >/dev/null 2>&1; then
  sudo apt install -y skippy-xd
else
  sudo apt install -y git meson ninja-build cmake pkgconf libx11-dev libxft-dev libxrender-dev \
    libxcomposite-dev libxdamage-dev libxfixes-dev libxext-dev libjpeg-dev libgif-dev libpng-dev \
    zlib1g-dev libxinerama-dev
  tmp=$(mktemp -d); cd "$tmp"
  git clone --depth 1 https://github.com/felixfung/skippy-xd.git
  cd skippy-xd
  meson setup build --prefix=/usr/local
  ninja -C build
  sudo ninja -C build install
fi
echo ">> $(skippy-xd --version 2>/dev/null || echo skippy-xd installed)"
