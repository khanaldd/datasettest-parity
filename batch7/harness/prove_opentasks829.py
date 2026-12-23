#!/usr/bin/env python3
"""opentasks-829 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B per INDEX.
Wrong: {'task_in': ['List 1', 'List 2']} Right: {'task_in': ['List 2']}
Seed/check: API discovery on ['/remote.php/dav/calendars/parity/', '/index.php/apps/tasks/'] (raw printed, reset same object
each arm per docker/seed.md; seed gates raise, no UI-only proof).
Gate: Companion DAVx5 4.4.3.2-ose via COMPANION_APK (pin at seed, not in case.json URL); NC 31.0.8 digest vs tasks-1407 31.0.9 note; sync end-state poll, determinism gate."""
import os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from api import Client, wait_health
PORT = 12708
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
PKG = 'org.dmfs.tasks'
ENDPOINTS = ['/remote.php/dav/calendars/parity/', '/index.php/apps/tasks/']
STEPS = [('tap', ['List 1', 'Parity List 1']), ('tap', ['Parity task']), ('tap', ['More options', 'Menu', 'Move']), ('tap', ['Move', 'Move to list']), ('tap', ['List 2', 'Parity List 2']), ('tap', ['Sync', 'Refresh']), ('save', [])]
_token = None
def client():
    c = Client(BASE); wait_health(c, "/", want=(200, 302, 401, 403, 404)); return c
def auth_client():
    global _token
    c = client()
    if _token: c.headers["Authorization"] = f"Bearer {_token}"
    return c
def discover(c):
    out_all = {}
    for path in ENDPOINTS:
        code, out = c.json("GET", path)
        print("discover", path, code, str(out)[:700], flush=True)
        out_all[path] = {"code": code, "body": str(out)[:2000]}
    return out_all
def seed():
    # Reset/seed same object each arm per cases/opentasks-829/docker/seed.md.
    # Explore run locks exact seed route/shape; do not fabricate success.
    c = auth_client(); before = discover(c)
    print("SEED GATE: apply seed.md reset for opentasks-829 (made-up account only); "
          "if seed object absent in discovery above, fix seed route in explore", flush=True)
    return before
def get():
    c = auth_client(); after = discover(c)
    print("CHECK opentasks-829: expect right={'task_in': ['List 2']} vs wrong={'task_in': ['List 1', 'List 2']}", flush=True)
    return after
def do_task(tag, second=False):
    for n, (kind, labels) in enumerate(STEPS):
        name = f"{tag}-step{n}-{kind}"
        if kind == "tap":
            if second and n == 0:  # alt route: scroll first
                swipe("up", name + "-alt-scroll")
            tap_any([], labels, name); time.sleep(2); dump(name + "-after")
        elif kind == "field":
            dump(tag + "-before-save")
            set_field([labels[0].lower()], labels[:1], labels[1], name); hide_kb()
        elif kind == "swipe_up":
            swipe("up", name)
        elif kind == "save":
            dump(tag + "-before-save")
            try_tap(["save", "done", "confirm"], ["Save", "Done", "Confirm", "Add", "OK", "Back"], name)
            time.sleep(3); dump(tag + "-after-save")
def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", str(before)[:800], flush=True)
    pkg = install_discover(apk, tag, PKG)
    launch(pkg, tag)
    setup_server_login(tag, APP_URL); time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", str(after)[:800], flush=True)
    return {"tag": tag, "before": before, "after": after}
if __name__ == "__main__":
    run_main(arm)
