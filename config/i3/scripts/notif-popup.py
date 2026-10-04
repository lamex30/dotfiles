#!/usr/bin/env python3
"""Notification center: docked side panel, full screen height.

Replaces the old floating toast-style popup: instead of a small box near the
pointer that vanishes on mouse-out, this is a permanent panel hugging the right
edge, running from just under the polybar down to the bottom of the screen.
It stays open until dismissed (Esc, click on the panel button, or clicking
another notification), so you can read and manage history at leisure.

Contents: Do Not Disturb switch, Clear all, and the dunst history.
"""
import html
import json
import os
import re
import subprocess
import time

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gtk, Gdk, GLib, Pango

PANEL_H = 26      # polybar height: the panel starts the free area
PANEL_W = 400

try:
    C = json.load(open(os.path.expanduser("~/.config/i3/colors.json")))
except Exception:
    C = {"bg": "#1a1b26", "bg_alt": "#1f2233", "fg": "#c0caf5", "dim": "#565f89",
         "accent": "#7aa2f7", "inactive": "#2f334d"}

CSS = f"""
window {{ background: {C['bg']}; border-left: 2px solid {C['accent']}; }}
label {{ color: {C['fg']}; font: 10pt "JetBrainsMono Nerd Font"; }}
.title {{ font-size: 12pt; color: {C['accent']}; }}
.dim {{ color: {C['dim']}; font-size: 9pt; }}
.summary {{ font-weight: bold; }}
.item {{ background: {C.get('bg_alt', C['bg'])}; padding: 8px 10px; }}
.item:hover {{ background: {C['inactive']}; }}
button {{ background: transparent; border: none; box-shadow: none; color: {C['dim']}; padding: 0 6px; min-height: 0; }}
button:hover {{ color: {C['accent']}; }}
button label {{ color: inherit; }}
switch {{ background: {C['inactive']}; border: none; border-radius: 0; min-height: 18px; }}
switch:checked {{ background: {C['accent']}; }}
switch slider {{ background: {C['fg']}; border: none; border-radius: 0; min-width: 16px; min-height: 16px; }}
scrolledwindow, viewport {{ background: transparent; border: none; }}
""".encode()


def dctl(*a):
    return subprocess.run(["dunstctl", *a], capture_output=True, text=True).stdout.strip()


def history():
    try:
        data = json.loads(dctl("history"))["data"][0]
    except Exception:
        return []
    out = []
    for n in data:
        g = lambda k: n.get(k, {}).get("data", "")
        out.append({"id": g("id"), "app": g("appname"), "summary": g("summary"),
                    "body": html.unescape(re.sub(r"<[^>]+>", "", str(g("body")))),
                    "ts": g("timestamp")})
    return out


def ago(ts):
    try:
        s = time.monotonic() - int(ts) / 1e6
    except Exception:
        return ""
    if s < 60:
        return "now"
    if s < 3600:
        return f"{int(s // 60)}m ago"
    if s < 86400:
        return f"{int(s // 3600)}h ago"
    return f"{int(s // 86400)}d ago"


prov = Gtk.CssProvider()
prov.load_from_data(CSS)
Gtk.StyleContext.add_provider_for_screen(
    Gdk.Screen.get_default(), prov, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

# --- geometry: full height under the bar, hugging the right edge ------------
mon = Gdk.Display.get_default().get_monitor(0).get_geometry()
SCREEN_H, SCREEN_W = mon.height, mon.width
PANEL_W = min(PANEL_W, SCREEN_W // 3)
WIN_H = SCREEN_H - PANEL_H

win = Gtk.Window(title="notif-popup")
win.set_wmclass("notif-popup", "notif-popup")
win.set_decorated(False)
# DIALOG, not DOCK: dock-hint windows do not take keyboard focus, which would
# make the Do Not Disturb switch unusable. i3 keeps it floating + sticky.
win.set_type_hint(Gdk.WindowTypeHint.DIALOG)
# Let the WM place nothing by itself - we dock this ourselves, and i3 would
# otherwise re-position a floating window over the pointer or shrink it.
win.set_position(Gtk.WindowPosition.NONE)
win.set_gravity(Gdk.Gravity.SOUTH_EAST)
win.set_default_size(PANEL_W, WIN_H)
win.set_size_request(PANEL_W, WIN_H)
win.set_resizable(False)


def dock():
    """Pin the panel to the bottom-right corner below the bar.

    win.move() before the window is realized is unreliable, and i3 re-positions
    floating windows anyway (it centres them by default). So: let GTK ask, then
    tell i3 where it actually goes, using the live screen size so this keeps
    working on other resolutions.
    """
    gw = win.get_window()
    if gw is None:
        return
    gw.resize(PANEL_W, WIN_H)
    gw.move(SCREEN_W - PANEL_W, PANEL_H)
    # i3 ignores the client's own placement for floating windows, so drive it
    # through i3-msg. Retry a few times: i3 needs a moment to map the window.
    xid = gw.get_xid()
    for attempt in range(10):
        r = subprocess.run(["i3-msg", f"[con_id={xid}]", "move", "position",
                            str(SCREEN_W - PANEL_W), str(PANEL_H)],
                           capture_output=True, text=True)
        if '"success":true' in r.stdout:
            break
        GLib.timeout_add(60, lambda: None)
        time.sleep(0.06)


win.connect("realize", lambda *_: dock())
win.connect("map-event", lambda *_: GLib.idle_add(dock))

outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
for m in ("top", "bottom", "start", "end"):
    getattr(outer, f"set_margin_{m}")(14)
win.add(outer)

head = Gtk.Box(spacing=8)
t = Gtk.Label(label="Notifications", xalign=0)
t.get_style_context().add_class("title")
close = Gtk.Button(label="✕")
clear = Gtk.Button(label="Clear all")
head.pack_start(t, True, True, 0)
head.pack_end(close, False, False, 0)
head.pack_end(clear, False, False, 0)
outer.pack_start(head, False, False, 0)

dnd_row = Gtk.Box(spacing=8)
dnd_row.pack_start(Gtk.Label(label="Do not disturb", xalign=0), True, True, 0)
sw = Gtk.Switch()
sw.set_active(dctl("is-paused") == "true")
sw.connect("notify::active",
           lambda s, _p: dctl("set-paused", "true" if s.get_active() else "false"))
dnd_row.pack_end(sw, False, False, 0)
outer.pack_start(dnd_row, False, False, 0)

scroll = Gtk.ScrolledWindow()
scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
scroll.set_propagate_natural_height(False)
# the list takes all the remaining height: the panel is full-screen tall
scroll.set_vexpand(True)
lst = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
scroll.add(lst)
outer.pack_start(scroll, True, True, 0)


def reshow(nid):
    """Re-raise the notification, then get out of the way."""
    dctl("history-pop", str(nid))
    Gtk.main_quit()


def remove(nid, row):
    dctl("history-rm", str(nid))
    lst.remove(row)
    fill_empty()


def fill_empty():
    if not lst.get_children():
        e = Gtk.Label(label="No notifications", xalign=0.5)
        e.get_style_context().add_class("dim")
        e.set_margin_top(12)
        e.set_margin_bottom(12)
        lst.pack_start(e, False, False, 0)
        e.show()


def build():
    for ch in lst.get_children():
        lst.remove(ch)
    wrap = 34
    for n in history():
        ev = Gtk.EventBox()
        ev.get_style_context().add_class("item")
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        top = Gtk.Box(spacing=6)
        meta = Gtk.Label(label=f"{n['app']} · {ago(n['ts'])}", xalign=0)
        meta.get_style_context().add_class("dim")
        x = Gtk.Button(label="×")
        top.pack_start(meta, True, True, 0)
        top.pack_end(x, False, False, 0)
        box.pack_start(top, False, False, 0)
        s = Gtk.Label(label=n["summary"], xalign=0)
        s.get_style_context().add_class("summary")
        s.set_line_wrap(True)
        s.set_line_wrap_mode(Pango.WrapMode.WORD_CHAR)
        s.set_max_width_chars(wrap)
        box.pack_start(s, False, False, 0)
        if n["body"]:
            b = Gtk.Label(label=n["body"], xalign=0)
            b.set_line_wrap(True)
            b.set_line_wrap_mode(Pango.WrapMode.WORD_CHAR)
            b.set_max_width_chars(wrap)
            b.set_lines(4)
            b.set_ellipsize(Pango.EllipsizeMode.END)
            box.pack_start(b, False, False, 0)
        ev.add(box)
        ev.connect("button-press-event",
                   lambda _w, e, i=n["id"]: reshow(i) if e.button == 1 else None)
        x.connect("clicked", lambda _b, i=n["id"], r=ev: remove(i, r))
        lst.pack_start(ev, False, False, 0)
    fill_empty()
    lst.show_all()


clear.connect("clicked", lambda *_: (dctl("history-clear"), build()))
close.connect("clicked", lambda *_: Gtk.main_quit())
build()

# --- close behaviour --------------------------------------------------------
# Esc, the ✕ button, or moving the focus elsewhere (click a window).
#
# The focus-out close is gated on the panel having actually held focus once:
# during startup i3 can hand focus elsewhere a few seconds after mapping, and
# closing on that first spurious focus-out made the panel unusable. Once the
# user has interacted with it, a genuine focus change closes it as expected.
won_focus = {"v": False}
opened_at = time.monotonic()

def on_focus_in(_w, _e):
    won_focus["v"] = True
    return False

def on_focus_out(_w, _e):
    # Ignore the focus churn right after mapping: i3 hands focus around while the
    # window settles, and closing on that makes the panel flash and vanish.
    if not won_focus["v"] or (time.monotonic() - opened_at) < 0.8:
        return False
    GLib.timeout_add(150, Gtk.main_quit)
    return False

win.connect("focus-in-event", on_focus_in)
win.connect("focus-out-event", on_focus_out)
win.connect("key-press-event", lambda w, e: Gtk.main_quit() if e.keyval == Gdk.KEY_Escape else None)
win.connect("destroy", Gtk.main_quit)

win.show_all()
win.present_with_time(Gdk.CURRENT_TIME)
Gtk.main()