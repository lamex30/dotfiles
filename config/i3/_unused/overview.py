#!/usr/bin/env python3
# Workspace overview (Meta+Tab): all non-empty workspaces as tiles, niri-style.
# Click or Enter = go there, arrows = move, 1-9 = jump, Esc / click outside = close.
import json, os, subprocess, gi, i3ipc
gi.require_version("Gtk", "3.0"); gi.require_version("Gdk", "3.0")
from gi.repository import Gtk, Gdk, GLib, GdkPixbuf
from PIL import Image

DIR = os.path.join(os.environ.get("XDG_RUNTIME_DIR", "/tmp"), "ws-thumbs")
os.makedirs(DIR, exist_ok=True)
FLAG = os.path.join(DIR, ".overview-open")
try: C = json.load(open(os.path.expanduser("~/.config/i3/colors.json")))
except Exception: C = {"bg": "#141414", "bg_alt": "#212121", "fg": "#e0e0e0", "dim": "#808080", "accent": "#db8095", "inactive": "#333333"}

i3 = i3ipc.Connection()
cur = i3.get_tree().find_focused().workspace().name
# fresh thumbnail of the current workspace before the overlay covers it
try:
    tmp = os.path.join(DIR, ".shot.png"); subprocess.run(["maim", "-u", tmp], check=True, timeout=5)
    im = Image.open(tmp); W, H = im.size; im = im.crop((0, 26, W, H)); im.thumbnail((640, 360)); im.save(os.path.join(DIR, f"{cur}.png"))
except Exception: pass
open(FLAG, "w").close()

wss = [w for w in i3.get_workspaces()]
wss.sort(key=lambda w: (w.num if w.num >= 0 else 999, w.name))

css = Gtk.CssProvider(); css.load_from_data(f"""
window {{ background: alpha({C['bg']}, 0.94); }}
.tile {{ background: {C.get('bg_alt', C['bg'])}; border: 2px solid transparent; padding: 8px; }}
.tile.sel {{ border-color: {C['accent']}; }}
.tile.cur label.num {{ color: {C['accent']}; }}
label {{ color: {C['fg']}; font: 12pt "JetBrainsMono Nerd Font"; }}
label.num {{ font-size: 16pt; }}
label.dim {{ color: {C['dim']}; font-size: 10pt; }}
label.title {{ color: {C['accent']}; font-size: 14pt; }}
""".encode())
Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

mon = Gdk.Display.get_default().get_monitor(0).get_geometry()
win = Gtk.Window(type=Gtk.WindowType.POPUP); win.set_app_paintable(True)
scr = win.get_screen(); vis = scr.get_rgba_visual()
if vis: win.set_visual(vis)
win.move(mon.x, mon.y); win.resize(mon.width, mon.height)

cols = 1 if len(wss) == 1 else 2 if len(wss) <= 4 else 3
tw = min(560, int((mon.width - 200) / cols) - 40)
th = int(tw * 9 / 16)
outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=24)
outer.set_halign(Gtk.Align.CENTER); outer.set_valign(Gtk.Align.CENTER)
t = Gtk.Label(label="workspaces"); t.get_style_context().add_class("title"); outer.pack_start(t, False, False, 0)
grid = Gtk.Grid(column_spacing=28, row_spacing=28); outer.pack_start(grid, False, False, 0)
win.add(outer)

tiles, sel = [], {"i": 0}
def go(name):
    i3.command(f'workspace "{name}"'); close()
def close(*_):
    try: os.remove(FLAG)
    except Exception: pass
    Gtk.main_quit()

for i, w in enumerate(wss):
    ev = Gtk.EventBox(); ev.get_style_context().add_class("tile")
    if w.name == cur: ev.get_style_context().add_class("cur"); sel["i"] = i
    box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
    p = os.path.join(DIR, f"{w.name}.png")
    if os.path.exists(p):
        pb = GdkPixbuf.Pixbuf.new_from_file_at_scale(p, tw, th, True)
        img = Gtk.Image.new_from_pixbuf(pb)
    else:
        img = Gtk.Label(label="not visited yet"); img.get_style_context().add_class("dim"); img.set_size_request(tw, th)
    box.pack_start(img, False, False, 0)
    ws_con = next((c for c in i3.get_tree().workspaces() if c.name == w.name), None)
    n = len(ws_con.leaves()) if ws_con else 0
    row = Gtk.Box(spacing=10)
    num = Gtk.Label(label=w.name); num.get_style_context().add_class("num")
    cnt = Gtk.Label(label=f"{n} window" + ("s" if n != 1 else "")); cnt.get_style_context().add_class("dim")
    row.pack_start(num, False, False, 0); row.pack_start(cnt, False, False, 0)
    box.pack_start(row, False, False, 0)
    ev.add(box)
    ev.connect("button-press-event", lambda _w, e, name=w.name: go(name) if e.button == 1 else None)
    ev.connect("enter-notify-event", lambda _w, e, k=i: setsel(k))
    grid.attach(ev, i % cols, i // cols, 1, 1)
    tiles.append((ev, w.name))

def setsel(k):
    sel["i"] = max(0, min(k, len(tiles) - 1))
    for j, (ev, _) in enumerate(tiles):
        (ev.get_style_context().add_class if j == sel["i"] else ev.get_style_context().remove_class)("sel")
setsel(sel["i"])

def key(_w, e):
    k = e.keyval
    if k == Gdk.KEY_Escape or k == Gdk.KEY_Tab: close()
    elif k in (Gdk.KEY_Return, Gdk.KEY_KP_Enter, Gdk.KEY_space): go(tiles[sel["i"]][1])
    elif k == Gdk.KEY_Right: setsel(sel["i"] + 1)
    elif k == Gdk.KEY_Left: setsel(sel["i"] - 1)
    elif k == Gdk.KEY_Down: setsel(sel["i"] + cols)
    elif k == Gdk.KEY_Up: setsel(sel["i"] - cols)
    elif Gdk.KEY_1 <= k <= Gdk.KEY_9:
        name = str(k - Gdk.KEY_0)
        if any(n == name for _, n in tiles): go(name)
    return True

win.add_events(Gdk.EventMask.KEY_PRESS_MASK | Gdk.EventMask.BUTTON_PRESS_MASK)
win.connect("key-press-event", key)
win.connect("button-press-event", lambda _w, e: close() if e.button in (1, 3) else None)
win.show_all()
seat = Gdk.Display.get_default().get_default_seat()
tries = {"n": 0}
def grab():
    st = seat.grab(win.get_window(), Gdk.SeatCapabilities.ALL, False, None, None, None, None)
    tries["n"] += 1
    return st != Gdk.GrabStatus.SUCCESS and tries["n"] < 50
GLib.timeout_add(20, grab)
Gtk.main()
