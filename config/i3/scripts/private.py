#!/usr/bin/env python3
# Private space: a separate workspace for windows you don't want on screen (e.g. while streaming).
#   private.py go    -> enter the private space / return to where you were
#   private.py move  -> send the focused window there / bring it back to your previous workspace
import os, sys, i3ipc

NAME = "\U000f033e"                       # lock icon as the workspace name
STATE = os.path.join(os.environ.get("XDG_RUNTIME_DIR", "/tmp"), "i3-private-last")
i3 = i3ipc.Connection()
focused = i3.get_tree().find_focused()
cur = focused.workspace().name if focused and focused.workspace() else ""

def last():
    try: return open(STATE).read().strip() or "1"
    except Exception: return "1"
def remember(name):
    if name and name != NAME: open(STATE, "w").write(name)

cmd = sys.argv[1] if len(sys.argv) > 1 else "go"
if cmd == "go":
    if cur == NAME:
        i3.command(f'workspace "{last()}"')
    else:
        remember(cur); i3.command(f'workspace "{NAME}"')
elif cmd == "move" and focused and focused.type == "con" and focused.window:
    if cur == NAME:
        i3.command(f'move container to workspace "{last()}"')
    else:
        remember(cur); i3.command(f'move container to workspace "{NAME}"')
