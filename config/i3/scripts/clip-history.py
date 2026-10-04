#!/usr/bin/env python3
"""Read Parcellite's binary history file and print entries for rofi.

Parcellite stores ~/.local/share/parcellite/history as:
    "1.0ParcelliteHistoryFile" (24 bytes magic)
    8 zero bytes
    then repeated records of:
        int32 record_size, int32 unused, int32 flag, 16 bytes padding,
        then (record_size - 28) bytes of UTF-8 clipboard data

Usage:
    clip-history.py [MAX]            -> prints "index<TAB>single-line-text", newest first
    clip-history.py --raw INDEX     -> prints the full text of that entry
"""
import struct
import sys

PATH = "/home/lamex/.local/share/parcellite/history"
MAGIC = b"1.0ParcelliteHistoryFile"
HDR = 28


def entries(path):
    try:
        with open(path, "rb") as fh:
            data = fh.read()
    except OSError:
        return
    if not data.startswith(MAGIC):
        return
    off = len(MAGIC) + 8
    end = len(data)
    while off + HDR <= end:
        (size, _unused, _flag) = struct.unpack_from("<iii", data, off)
        if size <= HDR or off + size > end:
            break
        raw = data[off + HDR: off + size]
        off += size
        # parcellite keeps one entry per clipboard change; older duplicates are noise
        try:
            text = raw.decode("utf-8").strip("\x00")
        except UnicodeDecodeError:
            text = "[binary data]"
        if not text.strip():
            text = "[image]"
        yield text


def flatten(text):
    one = " ".join(text.split())
    if len(one) > 48:
        one = one[:47] + "…"
    return one


def rows(limit):
    """Same filtering order as the menu, so indexes match what rofi showed."""
    out = []
    for text in entries(PATH):
        if text == "[binary data]":
            out.append(text)
        elif len(text) > 2:
            out.append(text)
        if len(out) >= limit:
            break
    return out


def main():
    args = sys.argv[1:]
    if args and args[0] == "--raw":
        idx = int(args[1]) if len(args) > 1 else -1
        data = rows(30)
        if 0 <= idx < len(data):
            sys.stdout.write(data[idx])
        return
    limit = int(args[0]) if args else 30
    for idx, text in enumerate(rows(limit)):
        label = "[image]" if text == "[binary data]" else flatten(text)
        print(f"{idx}\t{label}")


if __name__ == "__main__":
    main()