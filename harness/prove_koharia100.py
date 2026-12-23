#!/usr/bin/env python3
"""koharia-100 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B per INDEX.
Wrong: {'book2_readProgress': 'absent/page 0-1'} Right: {'book2_readProgress_page': 4}
Seed/check: API discovery on ['/api/v1/series', '/api/v1/books'] (raw printed, reset same object
each arm per docker/seed.md; seed gates raise, no UI-only proof).
Gate: INDEX tier B (pack says A candidate/16 actions — recount on device, do not upgrade without evidence); Komga claim, CBZ fixtures >=6pp x2 (MEDIA_DIR), long-strip scroll distances explore-lock."""
import os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from api import Client, wait_health
PORT = 12703
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
PKG = 'app.koharia'
EMAIL = 'parity@example.invalid'
ENDPOINTS = ['/api/v1/series', '/api/v1/books']
STEPS = [('tap', ['Settings', 'Reader settings']), ('tap', ['Reading mode']), ('tap', ['Long Strip']), ('tap', ['Library', 'Home', 'Back']), ('tap', ['Parity Series']), ('tap', ['Book 1', 'Parity Book 1']), ('tap', ['Read']), ('swipe_up', []), ('swipe_up', []), ('swipe_up', []), ('swipe_up', []), ('swipe_up', []), ('swipe_up', []), ('swipe_up', []), ('swipe_up', []), ('save', [])]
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
    # Komga claim: first admin via X-Komga-Email/-Password headers, no
    # body (prove_koharia72 ensure_admin, Komga 1.27.1). 51286803078
    # seed was unauthenticated 401 discovery; app login user is EMAIL.
    import base64
    c = auth_client()
    c.headers["Authorization"] = "Basic " + base64.b64encode(
        f"{EMAIL}:{PASS}".encode()).decode()
    for i in range(15):
        code, d = c.json("GET", "/api/v1/users/me")
        print("komga me", code, flush=True)
        if code == 200:
            break
        code, d = c.req("POST", "/api/v1/claim", None,
                        {"X-Komga-Email": EMAIL, "X-Komga-Password": PASS})
        print("komga claim", code, str(d)[:200], flush=True)
        time.sleep(2)
    else:
        raise RuntimeError("komga claim gate: admin never created")
    before = discover(c)
    print("SEED GATE: apply seed.md reset for koharia-100 (made-up account only); "
          "if seed object absent in discovery above, fix seed route in explore", flush=True)
    return before
def get():
    c = auth_client(); after = discover(c)
    print("CHECK koharia-100: expect right={'book2_readProgress_page': 4} vs wrong={'book2_readProgress': 'absent/page 0-1'}", flush=True)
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
    setup_server_login(tag, APP_URL, user=EMAIL); time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", str(after)[:800], flush=True)
    return {"tag": tag, "before": before, "after": after}
if __name__ == "__main__":
    run_main(arm)
