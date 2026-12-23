#!/usr/bin/env python3
"""readyou-562 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B per INDEX.
Wrong: {'A': 'unread (inverted)', 'B': 'read', 'C': 'unread'} Right: {'A': 'read', 'B': 'read', 'C': 'unread'}
Seed/check: API discovery on ['/api/greader.php/reader/api/0/unread-count', '/api/greader.php/reader/api/0/stream/items/ids?s=user/-/state/com.google/reading-list'] (raw printed, reset same object
each arm per docker/seed.md; seed gates raise, no UI-only proof).
Gate: FreshRSS GReader API password via env; feed fixture A/B now-2d C now-30m fixed GUIDs, pre-mark A read each arm; ReadYou Reader-API account form + mark-menu labels."""
import os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from api import Client, wait_health
PORT = 12706
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
PKG = 'me.ash.reader'
ENDPOINTS = ['/api/greader.php/reader/api/0/unread-count', '/api/greader.php/reader/api/0/stream/items/ids?s=user/-/state/com.google/reading-list']
STEPS = [('tap', ['Parity', 'Feeds']), ('tap', ['Mark as read', 'Mark all as read']), ('tap', ['Older than one day', 'Older than 1 day', 'One day']), ('tap', ['Refresh']), ('save', [])]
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
    # FreshRSS auto-installs via compose FRESHRSS_INSTALL/USER now;
    # 51286836405 greader was 503 (never installed). Verify GReader
    # ClientLogin with made-up parity/PASS (api-password = PASS).
    c = auth_client()
    code, txt = c.req("POST", "/api/greader.php/accounts/ClientLogin",
                      {"Email": USER, "Passwd": PASS}, form=True)
    print("greader login", code, "Auth=" in str(txt), flush=True)
    if code != 200 or "Auth=" not in str(txt):
        raise RuntimeError(f"freshrss seed gate: ClientLogin {code} "
                           f"{str(txt)[:200]} (install/api-password?)")
    tok = [ln[5:] for ln in str(txt).splitlines()
           if ln.startswith("Auth=")][0]
    c.headers["Authorization"] = "GoogleLogin auth=" + tok
    before = discover(c)
    print("SEED GATE: apply seed.md reset for readyou-562 (made-up account only); "
          "if seed object absent in discovery above, fix seed route in explore", flush=True)
    return before
def get():
    c = auth_client(); after = discover(c)
    print("CHECK readyou-562: expect right={'A': 'read', 'B': 'read', 'C': 'unread'} vs wrong={'A': 'unread (inverted)', 'B': 'read', 'C': 'unread'}", flush=True)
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
