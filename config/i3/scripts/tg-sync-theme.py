#!/usr/bin/env python3
"""Publish the generated Telegram theme into Telegram Desktop's theme folder.

Telegram stores its settings encrypted, so the active theme cannot be pointed at
a file by editing config. What *can* be done is dropping the theme into
<workdir>/tdesktop-theme/<name>/, where Telegram lists it under
Settings -> Chat Settings -> Themes. Once the user picks it there, Telegram
keeps the choice across restarts, and because it re-reads that folder on every
start, rewriting the files below is enough to re-theme the client: pick a new
wallpaper and the next Telegram launch already uses the new palette.

theme.py writes a single .tdesktop-theme archive; Telegram wants the plain
files, so unpack it here (colors.tdesktop-theme + background.jpg).

Usage: tg-sync-theme.py [workdir]   (default: ~/.local/share/TelegramDesktop)
"""
import io
import os
import shutil
import sys
import zipfile

HOME = os.path.expanduser("~")
SRC = f"{HOME}/.config/i3/telegram/wired.tdesktop-theme"
NAME = "wired"


def main():
    workdir = sys.argv[1] if len(sys.argv) > 1 else f"{HOME}/.local/share/TelegramDesktop"
    dest = os.path.join(workdir, "tdesktop-theme", NAME)

    if not os.path.isfile(SRC):
        print(f"tg-sync: нет {SRC}", file=sys.stderr)
        return 1

    try:
        z = zipfile.ZipFile(SRC)
        colors = z.read("colors.tdesktop-theme")
        # theme.py ships a 16x16 solid tile as tiled.png; Telegram names the
        # chat background background.jpg, so re-encode it.
        background = None
        for member in ("tiled.png", "background.jpg", "background.png"):
            if member in z.namelist():
                background = z.read(member)
                break
        z.close()
    except (OSError, KeyError, zipfile.BadZipFile) as e:
        print(f"tg-sync: не читается {SRC}: {e}", file=sys.stderr)
        return 1

    if not colors.strip():
        print("tg-sync: пустой colors.tdesktop-theme", file=sys.stderr)
        return 1

    os.makedirs(dest, exist_ok=True)
    colors_path = os.path.join(dest, "colors.tdesktop-theme")

    # Only rewrite when the content actually changed, so Telegram's mtime-based
    # caching is not disturbed on every unrelated wallpaper tweak.
    if os.path.exists(colors_path):
        with open(colors_path, "rb") as fh:
            if fh.read() == colors:
                print("tg-sync: тема уже актуальна")
                return 0

    with open(colors_path, "wb") as fh:
        fh.write(colors)

    if background:
        bg_path = os.path.join(dest, "background.jpg")
        try:
            from PIL import Image
            Image.open(io.BytesIO(background)).convert("RGB").save(bg_path, "JPEG", quality=92)
        except Exception:
            # No PIL: fall back to a plain copy so the folder is still complete.
            shutil.copyfileobj(io.BytesIO(background), open(bg_path, "wb"))

    print(f"tg-sync: тема обновлена в {dest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())