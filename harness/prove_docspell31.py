#!/usr/bin/env python3
"""docspell-31 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B per INDEX.
Wrong: {'item_name': 'document-id-derived (numeric/primary:)'} Right: {'item_name': 'seeded filename.pdf'}
Seed/check: API discovery on ['/api/v1/sec/item/search?q=Parity', '/api/v1/sec/item'] (raw printed, reset same object
each arm per docker/seed.md; seed gates raise, no UI-only proof).
Gate: Share-intent route: seeded PDF in Download + upload Source id via env (never in files), joex wait, delete item between arms; app may have no login (target URL config explore-lock)."""
import os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from api import Client, wait_health
PORT = 12701
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
PKG = 'org.docspell.docspellshare'
ENDPOINTS = ['/api/v1/sec/item/search?q=Parity', '/api/v1/sec/item']
STEPS = [('tap', ['Parity Docspell 31.pdf', 'Files', 'Download']), ('tap', ['Share', 'Share via']), ('tap', ['Docspell', 'Docspell Share']), ('tap', ['Upload', 'Send', 'Share']), ('save', [])]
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
    # Reset/seed same object each arm per cases/docspell-31/docker/seed.md.
    # Explore run locks exact seed route/shape; do not fabricate success.
    c = auth_client(); before = discover(c)
    print("SEED GATE: apply seed.md reset for docspell-31 (made-up account only); "
          "if seed object absent in discovery above, fix seed route in explore", flush=True)
    return before
def get():
    c = auth_client(); after = discover(c)
    print("CHECK docspell-31: expect right={'item_name': 'seeded filename.pdf'} vs wrong={'item_name': 'document-id-derived (numeric/primary:)'}", flush=True)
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
