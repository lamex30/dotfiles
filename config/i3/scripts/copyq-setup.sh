#!/bin/sh
# Parcellite: запуск + настройки (замена copyq для Void Linux)
parcellite -n >/dev/null 2>&1 &
for i in 1 2 3 4 5 6 7 8 9 10; do parcellite --version >/dev/null 2>&1 && break; sleep 0.5; done
# Настройки parcellite через gsettings/конфиг не требуются для базовой работы
