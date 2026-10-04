#!/usr/bin/env python3
# Meta + left-drag:
#   floating window -> move it, snapping to screen edges and to other windows' edges
#   tiled window    -> drag it onto another window to swap them
import ctypes, ctypes.util, os, sys, time, traceback, i3ipc
LOG = os.path.expanduser("~/.config/i3/move-drag.log")
sys.stderr = open(LOG, "w")

SNAP, GAP, BAR = 18, 6, 26
x = ctypes.cdll.LoadLibrary(ctypes.util.find_library("X11"))
x.XOpenDisplay.restype = ctypes.c_void_p; x.XDefaultRootWindow.restype = ctypes.c_ulong
dpy = x.XOpenDisplay(None); root = x.XDefaultRootWindow(ctypes.c_void_p(dpy))
def pointer():
    r, c = ctypes.c_ulong(), ctypes.c_ulong(); rx, ry, wx, wy = (ctypes.c_int() for _ in range(4)); m = ctypes.c_uint()
    x.XQueryPointer(ctypes.c_void_p(dpy), ctypes.c_ulong(root), ctypes.byref(r), ctypes.byref(c), ctypes.byref(rx),
                    ctypes.byref(ry), ctypes.byref(wx), ctypes.byref(wy), ctypes.byref(m))
    return rx.value, ry.value, m.value
BUTTON1 = 1 << 8

try:
    i3 = i3ipc.Connection()
    tree = i3.get_tree()
    ws = tree.find_focused().workspace()
    px, py, _ = pointer()
    inside = lambda r, X, Y: r.x <= X < r.x + r.width and r.y <= Y < r.y + r.height
    floats = [f for f in ws.floating_nodes]
    tiled = [l for l in ws.leaves() if not any(l.id == fl.id for f in floats for fl in f.leaves())]
    fcon = next((f for f in reversed(floats) if inside(f.rect, px, py)), None)

    if fcon:
        target = fcon.leaves()[0].id if fcon.leaves() else fcon.id
        i3.command(f"[con_id={target}] focus")
        r = fcon.rect; x0, y0, w, h = r.x, r.y, r.width, r.height
        out = ws.rect
        L, T, R, B = out.x + GAP, max(out.y, BAR) + GAP, out.x + out.width - GAP, out.y + out.height - GAP
        xs, ys = [L, R], [T, B]                                   # snap lines
        for o in [f for f in floats if f.id != fcon.id] + tiled:
            o = o.rect; xs += [o.x - GAP, o.x + o.width + GAP, o.x, o.x + o.width]; ys += [o.y - GAP, o.y + o.height + GAP, o.y, o.y + o.height]
        def snap(pos, size, lines):
            best = None
            for edge, off in ((pos, 0), (pos + size, size)):      # leading and trailing edge
                for ln in lines:
                    d = abs(edge - ln)
                    if d <= SNAP and (best is None or d < best[0]): best = (d, ln - off)
            return best[1] if best else pos
        last = None
        while True:
            cx, cy, m = pointer()
            if not m & BUTTON1: break
            nx = snap(x0 + cx - px, w, xs); ny = snap(y0 + cy - py, h, ys)
            if (nx, ny) != last:
                res = i3.command(f"[con_id={target}] move position {nx} px {ny} px"); last = (nx, ny)
                if res and not res[0].success: print("move failed:", res[0].error, file=sys.stderr)
            time.sleep(0.012)
    else:
        src = next((t for t in tiled if inside(t.rect, px, py)), None)
        if src:
            i3.command(f"[con_id={src.id}] focus")
            while pointer()[2] & BUTTON1: time.sleep(0.02)
            cx, cy, _ = pointer()
            dst = next((t for t in i3.get_tree().find_focused().workspace().leaves() if inside(t.rect, cx, cy)), None)
            if dst and dst.id != src.id:
                i3.command(f"[con_id={src.id}] swap container with con_id {dst.id}")

except Exception:
    traceback.print_exc()
