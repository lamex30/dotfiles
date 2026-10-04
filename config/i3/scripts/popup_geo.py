"""Shared placement helpers for the dotfiles' popups.

Every popup used to be moved to the pointer by i3 (`move position mouse`), which
drops it wherever the cursor happens to be - including on top of the polybar.
These helpers place a popup instead: horizontally following the pointer, but
vertically always starting just below the panel.

Import from a sibling script with:

    import sys, os
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from popup_geo import place_under_panel
"""
import os
import subprocess

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gtk, Gdk, GLib

PANEL_H = 26


def _screen():
    return Gdk.Display.get_default().get_monitor(0).get_geometry()


def pointer():
    """Pointer position in root coordinates, or (0, 0) if unavailable."""
    try:
        dev = Gdk.Display.get_default().get_default_seat().get_pointer()
        _ok, x, y = dev.get_position()
        return x, y
    except Exception:
        return 0, 0


def place_under_panel(win, follow_mouse=True, offset=8):
    """Put the popup below the panel, centred on the pointer horizontally.

    i3 re-places floating windows itself, so ask i3 over i3-msg and retry until
    the container exists. Falls back to the plain GTK move if i3 is unavailable.
    """
    geo = _screen()
    x, y = pointer() if follow_mouse else (geo.width // 2, geo.height)

    def _apply():
        gw = win.get_window()
        if gw is None:
            return
        w = win.get_allocated_width() or gw.get_width()
        h = win.get_allocated_height() or gw.get_height()
        # centre on the cursor, but keep the whole popup on screen
        px = max(0, min(x - w // 2, geo.width - w))
        py = max(PANEL_H, min(y + offset, geo.height - h))
        gw.move(px, py)
        try:
            subprocess.run(["i3-msg", f"[con_id={gw.get_xid()}]", "move", "position",
                            str(px), str(py)], capture_output=True, text=True, timeout=2)
        except Exception:
            pass
        return False

    win.connect("realize", lambda *_: GLib.idle_add(_apply))
    win.connect("map-event", lambda *_: GLib.idle_add(_apply))