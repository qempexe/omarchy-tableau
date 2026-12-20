#!/usr/bin/env python3
"""Workspaces without a number. Hyprland 0.57 gives an id only to numbered workspaces:
a special one (a scratchpad, the console) or a named one has none. Tableau must take
them as they are, and keep to the workspace it asks about."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_layouts import fresh

FAILS = []
def check(cond, what):
    print(("  ok   " if cond else "  FAIL ") + what)
    if not cond:
        FAILS.append(what)

CLICK = 5

def errors(state):
    path = os.path.join(state, "hypr-tableau", "errors.log")
    return open(path).read() if os.path.exists(path) else ""

def main():
    # a special workspace with no id gets the focus (the console, a scratchpad)
    L, mock, state = fresh()
    ws, wins = mock.workspace(1, "lua:tableau-portrait", 2)
    ws.id, ws.name, ws.special = None, "special:qconsole", True
    try:
        mock.fire("window.active", wins[1], CLICK)
        mock.run_timers()
        raised = None
    except Exception as e:
        raised = e
    check(raised is None and errors(state) == "", "a special workspace without an id is taken as it is")
    same = L.eval("function(a, b) return a == b end")
    check(same(mock.last_workspace_selector, ws), "its windows are asked for with the workspace itself")

    # a named workspace with no id keeps its own slots
    L, mock, state = fresh()
    ws, wins = mock.workspace(1, "lua:tableau-portrait", 3)
    ws.id, ws.name = None, "web"
    mock.area = L.table_from({"x": 0, "y": 0, "w": 1920, "h": 1080})
    try:
        mock.fire("window.active", wins[2], CLICK)
        mock.run_timers()
        placed = mock.run("tableau-portrait", mock.area)
        raised = None
    except Exception as e:
        raised = e
    check(raised is None and errors(state) == "", "a named workspace without an id lays out")

    # a workspace that is gone: Hyprland gives nil for all its fields, and asked for
    # its windows it would answer with every window there is
    L, mock, state = fresh()
    ws, wins = mock.workspace(1, "lua:tableau-portrait", 2)
    ws.gone = True
    count = L.eval("function(ws) return #hl.get_workspace_windows(ws) end")
    check(count(ws) == 2, "the mock answers a gone workspace with every window")
    mock.last_workspace_selector = None
    ws.id, ws.name, ws.tiled_layout, ws.special = None, None, None, None
    try:
        mock.fire("window.active", wins[1], CLICK)
        mock.run_timers()
        raised = None
    except Exception as e:
        raised = e
    check(raised is None and errors(state) == "", "a window on a workspace that is gone changes nothing")
    check(mock.last_workspace_selector is None, "no windows are asked for on a workspace that is gone")

    if FAILS:
        print("%d failed" % len(FAILS)); sys.exit(1)
    print("all passed")

if __name__ == "__main__":
    main()
