#!/usr/bin/env python3
# Popup: network - current connection, wifi scan, connect / disconnect.
# Styled like volume-popup.py / power-popup.py: same colors.json palette,
# closes on focus loss or when the pointer leaves.
import os
import subprocess
import json
import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, Gdk, GLib

try:
    C = json.load(open(os.path.expanduser("~/.config/i3/colors.json")))
except Exception:
    C = {"bg": "#1a1b26", "bg_alt": "#1f2233", "fg": "#c0caf5", "dim": "#565f89",
         "accent": "#7aa2f7", "inactive": "#2f334d"}

CSS = f"""
window {{ background: {C['bg']}; border: 2px solid {C['accent']}; }}
label {{ color: {C['fg']}; font: 10pt "JetBrainsMono Nerd Font"; }}
.title {{ font-size: 11pt; color: {C['accent']}; }}
.dim {{ color: {C['dim']}; font-size: 9pt; }}
.icon {{ font-size: 13pt; }}
.muted {{ color: {C['dim']}; }}
.item {{ background: {C.get('bg_alt', C['bg'])}; padding: 4px 8px; }}
.item:hover {{ background: {C['inactive']}; }}
.item.active label {{ color: {C['accent']}; }}
button {{ background: transparent; border: none; box-shadow: none; padding: 2px 4px; min-height: 0; min-width: 0; }}
button:hover {{ background: {C['inactive']}; }}
separator {{ background: {C['inactive']}; min-height: 1px; }}
""".encode()


def nm(*a):
    """Run nmcli and return stdout, or '' if it fails."""
    try:
        return subprocess.run(["nmcli", *a], capture_output=True, text=True, timeout=10).stdout
    except Exception:
        return ""


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def connected():
    """(device, connection) of the active connection, or (None, None)."""
    out = nm("-t", "-f", "DEVICE,TYPE,STATE", "device", "status")
    best = None
    for line in out.splitlines():
        parts = line.split(":")
        if len(parts) >= 3 and parts[1] in ("wifi", "ethernet") and parts[2] == "connected":
            dev = parts[0]
            # "connection --active" is not accepted by nmcli here; filter
            # "connection show --active" by device instead.
            active = nm("-t", "-f", "NAME,DEVICE", "connection", "show", "--active")
            conn = ""
            for ln in active.splitlines():
                p = ln.split(":")
                if len(p) >= 2 and p[1] == dev:
                    conn = p[0]
                    break
            # prefer wifi over ethernet
            if parts[1] == "wifi":
                return dev, conn
            best = best or (dev, conn)
    return best if best else (None, None)


def signal_bars(dev):
    """Signal 0-100 -> a Nerd Font wifi glyph."""
    try:
        out = nm("-t", "-f", "SIGNAL", "device", "wifi", "list", "ifname", dev)
        pct = int(out.strip().splitlines()[0])
    except Exception:
        pct = 0
    for lo, g in ((80, "󰤨"), (60, "󰤥"), (40, "󰤦"), (20, "󰤧"), (0, "󰤨")):
        if pct >= lo:
            return g, pct
    return "󰤨", pct


def scan_networks():
    """Visible wifi networks sorted by signal, strongest first."""
    nm("device", "wifi", "rescan", "ifname", connected()[0] or "wlan0")
    out = nm("-t", "-f", "IN-USE,SSID,SIGNAL,SECURITY", "device", "wifi", "list", "--rescan", "no")
    seen, rows = set(), []
    for line in out.splitlines():
        p = line.split(":")
        if len(p) < 4:
            continue
        active = p[0].strip() == "*"
        ssid = p[1]
        try:
            sig = int(p[2])
        except ValueError:
            continue
        sec = p[3]
        if not ssid or ssid in seen:
            continue
        seen.add(ssid)
        lock = "󰌾 " if sec not in ("--", "") else ""
        rows.append((active, ssid, sig, lock))
    rows.sort(key=lambda r: (not r[0], -r[2]))
    return rows[:12]


prov = Gtk.CssProvider()
prov.load_from_data(CSS)
Gtk.StyleContext.add_provider_for_screen(
    Gdk.Screen.get_default(), prov, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from popup_geo import place_under_panel

win = Gtk.Window(title="net-popup")
win.set_wmclass("net-popup", "net-popup")
win.set_decorated(False)
win.set_default_size(320, -1)
win.set_type_hint(Gdk.WindowTypeHint.DIALOG)
place_under_panel(win)

box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
for m in ("top", "bottom", "start", "end"):
    getattr(box, f"set_margin_{m}")(16)
win.add(box)


def rebuild():
    for ch in box.get_children():
        box.remove(ch)

    dev, conn = connected()
    if conn:
        glyph, pct = signal_bars(dev) if dev else ("󰤨", 0)
        head = Gtk.Box(spacing=6)
        ic = Gtk.Label(label=glyph)
        ic.get_style_context().add_class("icon")
        nm_lbl = Gtk.Label(label=conn, xalign=0)
        nm_lbl.get_style_context().add_class("title")
        head.pack_start(ic, False, False, 0)
        head.pack_start(nm_lbl, True, True, 0)
        box.pack_start(head, False, False, 0)
        if dev and pct:
            s = Gtk.Label(label=f"{pct}%", xalign=0)
            s.get_style_context().add_class("dim")
            box.pack_start(s, False, False, 0)

        off = Gtk.Button(label="Disconnect")
        off.connect("clicked", lambda *_: (nm("connection", "down", "id", conn), rebuild()))
        box.pack_start(off, False, False, 0)
        box.pack_start(Gtk.Separator(), False, False, 4)
    else:
        d = Gtk.Label(label="Not connected", xalign=0)
        d.get_style_context().add_class("dim")
        box.pack_start(d, False, False, 0)
        box.pack_start(Gtk.Separator(), False, False, 4)

    sec = Gtk.Label(label="Networks", xalign=0)
    sec.get_style_context().add_class("title")
    box.pack_start(sec, False, False, 0)

    rows = scan_networks()
    if not rows:
        e = Gtk.Label(label="No networks found", xalign=0)
        e.get_style_context().add_class("dim")
        box.pack_start(e, False, False, 0)
    for active, ssid, sig, lock in rows:
        ev = Gtk.EventBox()
        ev.get_style_context().add_class("item" + (" active" if active else ""))
        row = Gtk.Box(spacing=6)
        mark = Gtk.Label(label="✓" if active else " ")
        mark.get_style_context().add_class("icon" if active else "dim")
        bars, _pct = (signal_bars(dev) if active and dev else (None, 0))
        name = Gtk.Label(label=f"{lock}{ssid}", xalign=0)
        name.set_ellipsize(3)
        name.get_style_context().add_class("dim" if not active else "title")
        pct_lbl = Gtk.Label(label=f"{sig}%", xalign=1)
        pct_lbl.get_style_context().add_class("dim")
        row.pack_start(mark, False, False, 0)
        row.pack_start(name, True, True, 0)
        row.pack_end(pct_lbl, False, False, 0)
        ev.add(row)
        if not active:
            ev.connect("button-press-event",
                       lambda _w, e, s=ssid: (nm("device", "wifi", "connect", s),
                                              GLib.timeout_add(1200, rebuild)) if e.button == 1 else None)
        box.pack_start(ev, False, False, 0)
    box.show_all()


rebuild()

# refresh the scan every 20 s while open
GLib.timeout_add(20000, lambda: (rebuild(), False)[1])

_hover = {"in": False, "t": None}


def _enter(_w, e):
    _hover["in"] = True
    if _hover["t"]:
        GLib.source_remove(_hover["t"])
        _hover["t"] = None


def _leave(_w, e):
    if e.detail == Gdk.NotifyType.INFERIOR or e.mode != Gdk.CrossingMode.NORMAL or not _hover["in"]:
        return
    if not _hover["t"]:
        _hover["t"] = GLib.timeout_add(350, Gtk.main_quit)


win.add_events(Gdk.EventMask.ENTER_NOTIFY_MASK | Gdk.EventMask.LEAVE_NOTIFY_MASK)
win.connect("enter-notify-event", _enter)
win.connect("leave-notify-event", _leave)
win.connect("key-press-event", lambda w, e: Gtk.main_quit() if e.keyval == Gdk.KEY_Escape else None)
win.connect("focus-out-event", lambda *_: GLib.timeout_add(150, Gtk.main_quit))
win.connect("destroy", Gtk.main_quit)
win.show_all()
win.present()
Gtk.main()