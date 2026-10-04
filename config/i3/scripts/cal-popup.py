#!/usr/bin/env python3
# Calendar popup for the polybar date module. Week starts on Monday.
import calendar
import datetime
import os
import sys
import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, Gdk, GLib

try:
    import json
    C = json.load(open(os.path.expanduser("~/.config/i3/colors.json")))
except Exception:
    C = {"bg": "#1a1b26", "bg_alt": "#1f2233", "fg": "#c0caf5", "dim": "#565f89",
         "accent": "#7aa2f7", "inactive": "#2f334d"}

CSS = f"""
window {{ background: {C['bg']}; border: 2px solid {C['accent']}; }}
label {{ color: {C['fg']}; font: 11pt "JetBrainsMono Nerd Font"; }}
.hd {{ color: {C['dim']}; font-size: 9pt; }}
.mo {{ color: {C['accent']}; font-size: 13pt; }}
.dim {{ color: {C['dim']}; }}
.today {{ background: {C['accent']}; color: {C['bg']}; font-weight: bold; }}
.cell {{ padding: 2px 4px; min-width: 22px; }}
button {{ background: transparent; border: none; box-shadow: none; color: {C['dim']}; padding: 0 4px; }}
button:hover {{ color: {C['accent']}; }}
button label {{ color: inherit; }}
""".encode()

prov = Gtk.CssProvider()
prov.load_from_data(CSS)
Gtk.StyleContext.add_provider_for_screen(
    Gdk.Screen.get_default(), prov, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from popup_geo import place_under_panel

# Monday-first: python's calendar module numbers Monday as 0 by default, which
# is what we want; only the header row has to be reordered for display.
HEADERS = ["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"]

win = Gtk.Window(title="calendar")
win.set_wmclass("calendar", "calendar")
win.set_decorated(False)
win.set_type_hint(Gdk.WindowTypeHint.DIALOG)
# No hardcoded width: the grid's natural width is smaller than any round number,
# so a fixed size left an empty gap on the right. Let GTK size the window to the
# content instead, so the plate and the cells always line up.
win.set_resizable(False)
place_under_panel(win)

box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
for m in ("top", "bottom", "start", "end"):
    getattr(box, f"set_margin_{m}")(12)
win.add(box)

nav = Gtk.Box(spacing=4)
prev = Gtk.Button(label="‹")
next = Gtk.Button(label="›")
title = Gtk.Label(xalign=0.5)
title.get_style_context().add_class("mo")
nav.pack_start(prev, False, False, 0)
nav.pack_start(title, True, True, 0)
nav.pack_end(next, False, False, 0)
box.pack_start(nav, False, False, 0)

grid = Gtk.Grid(column_spacing=2, row_spacing=2)
box.pack_start(grid, False, False, 0)

today = datetime.date.today()
view = {"y": today.year, "m": today.month}


def build():
    for ch in grid.get_children():
        grid.remove(ch)
    title.set_text(f"{calendar.month_name[view['m']]} {view['y']}")

    for col, h in enumerate(HEADERS):
        l = Gtk.Label(label=h)
        l.get_style_context().add_class("hd")
        grid.attach(l, col, 0, 1, 1)

    for row, wk in enumerate(calendar.monthcalendar(view["y"], view["m"]), start=1):
        for col, day in enumerate(wk):
            if day == 0:
                l = Gtk.Label(label=" ")
                l.get_style_context().add_class("cell")
                grid.attach(l, col, row, 1, 1)
                continue
            date = datetime.date(view["y"], view["m"], day)
            l = Gtk.Label(label=str(day))
            l.get_style_context().add_class("cell")
            # weekends dimmed so the Monday-first rhythm is easy to read
            if date.weekday() >= 5:
                l.get_style_context().add_class("dim")
            if date == today:
                l.get_style_context().add_class("today")
            grid.attach(l, col, row, 1, 1)

    grid.show_all()


def step(delta):
    m = view["m"] + delta
    y = view["y"]
    if m == 0:
        m, y = 12, y - 1
    elif m == 13:
        m, y = 1, y + 1
    view["m"], view["y"] = m, y
    build()


prev.connect("clicked", lambda *_: step(-1))
next.connect("clicked", lambda *_: step(1))
build()

win.connect("key-press-event",
            lambda w, e: Gtk.main_quit() if e.keyval == Gdk.KEY_Escape else None)
win.connect("focus-out-event", lambda *_: GLib.timeout_add(200, Gtk.main_quit))
win.connect("destroy", Gtk.main_quit)
win.show_all()
win.present()
Gtk.main()