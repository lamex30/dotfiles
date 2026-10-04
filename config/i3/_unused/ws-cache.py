#!/usr/bin/env python3
# Keeps a thumbnail of every workspace (taken while it is visible) for the overview.
import os, subprocess, threading, i3ipc
from PIL import Image

DIR = os.path.join(os.environ.get("XDG_RUNTIME_DIR", "/tmp"), "ws-thumbs")
os.makedirs(DIR, exist_ok=True)
BAR = 26
i3 = i3ipc.Connection()
timers = {}

def capture():
    try:
        if os.path.exists(os.path.join(DIR, ".overview-open")): return
        ws = i3.get_tree().find_focused().workspace().name
        tmp = os.path.join(DIR, ".shot.png")
        subprocess.run(["maim", "-u", tmp], check=True, timeout=5)
        im = Image.open(tmp); W, H = im.size
        im = im.crop((0, BAR, W, H)); im.thumbnail((640, 360))
        im.save(os.path.join(DIR, f"{ws}.png"))
    except Exception:
        pass

def later(delay=0.35):
    t = timers.get("c")
    if t: t.cancel()
    timers["c"] = threading.Timer(delay, capture); timers["c"].start()

for ev in ("workspace::focus", "window::new", "window::close", "window::move", "window::floating", "window::title"):
    i3.on(ev, lambda *_: later())
later(1.0)
i3.main()
