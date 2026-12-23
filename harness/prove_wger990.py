#!/usr/bin/env python3
"""wger-990 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B per INDEX.
Wrong: {'rir': 0} Right: {'rir': None}
Seed/check: API discovery on ['/api/v2/workoutlog/', '/api/v2/routine/', '/api/v2/exerciseinfo/'] (raw printed, reset same object
each arm per docker/seed.md; seed gates raise, no UI-only proof).
Gate: FLAG APK URL form from batch6 wger pattern (tag 1.9.1, no v) verify at download; package verify; routine/exercise/previous-log seed (rir=null), gym-mode labels."""
import os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from api import Client, wait_health
PORT = 12702
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
PKG = 'de.wger.flutter'
ENDPOINTS = ['/api/v2/workoutlog/', '/api/v2/routine/', '/api/v2/exerciseinfo/']
STEPS = [('tap', ['Parity Routine 990', 'Workout', 'Routines', 'Routine']), ('tap', ['Log', 'Workout log', 'Exercise', 'Start']), ('tap', ['Previous entries', 'Previous', 'History', 'Copy']), ('tap', ['Copy', 'Copy previous']), ('save', [])]
_token = None
def client():
    c = Client(BASE); wait_health(c, "/", want=(200, 302, 401, 403, 404)); return c
def auth_client():
    global _token
    c = client()
    if not _token:
        print("register", c.json("POST", "/api/v2/register/",
              {"username": USER, "password": PASS, "email": f"{USER}@example.com"})[0], flush=True)
        code, out = c.json("POST", "/api/v2/token", {"username": USER, "password": PASS})
        print("token", code, list(out) if isinstance(out, dict) else type(out), flush=True)
        if isinstance(out, dict):
            _token = out.get("access") or out.get("token") or ""
    if not _token:
        raise RuntimeError("SEED GATE: wger token not obtained")
    c.headers["Authorization"] = f"Bearer {_token}"
    return c
_ex = None
def seed():
    global _ex
    import datetime
    c = auth_client()
    code, out = c.json("GET", "/api/v2/exerciseinfo/?limit=5")
    results = out.get("results", []) if isinstance(out, dict) else []
    if not results: raise RuntimeError("SEED GATE: no exercise stock data")
    _ex = results[0]["id"]
    today = datetime.date.today().isoformat()
    code, out = c.json("GET", "/api/v2/workoutlog/?limit=200")
    for log in out.get("results", []) if isinstance(out, dict) else []:
        if log.get("exercise") == _ex:
            print("delete log", log.get("id"), c.req("DELETE", f"/api/v2/workoutlog/{log['id']}/")[0], flush=True)
    code, out = c.json("POST", "/api/v2/workoutlog/",
                       {"exercise": _ex, "date": today, "reps": 8, "weight": 40,
                        "repetitions_unit": 1, "weight_unit": 1, "rir": None})
    print("seed previous log rir=null", code, out, flush=True)
    code, out = c.json("POST", "/api/v2/routine/",
                       {"name": "Parity Routine 990", "start": today, "end": today})
    print("routine", code, out, flush=True)
    return get()
def get():
    c = auth_client()
    code, out = c.json("GET", "/api/v2/workoutlog/?limit=200")
    logs = [l for l in out.get("results", []) if l.get("exercise") == _ex] if isinstance(out, dict) else []
    logs.sort(key=lambda l: l.get("id") or 0)
    print("logs", [(l.get("id"), l.get("rir"), l.get("reps"), str(l.get("weight"))) for l in logs], flush=True)
    if len(logs) < 2:
        return {"rir": None, "log_count": len(logs)}
    return {"rir": logs[-1].get("rir")}
def wger_setup(tag):
    """51300843003: generic setup spliced server/user/pass across the
    Flutter login (desc-only buttons, server field https://wger.de).
    Drive by EditText order + desc taps, verify each field."""
    r = dump(tag + "-setup0"); print("WGER SETUP UI", texts(r), flush=True)
    r = dismiss_dialogs(r, tag)
    if exact_nodes(r, "Use custom server"):
        tap_any([], ["Use custom server"], tag + "-custom"); time.sleep(2)
    # Fill EditTexts in order as they appear: username, password, server
    # (server prefilled https://wger.de). Identify server by its value.
    for attempt in range(4):
        r = dump(tag + f"-form{attempt}"); print("WGER FORM", texts(r), flush=True)
        edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
        vals = [(n.get("text") or "") for n in edits]
        print("wger edits", vals, flush=True)
        server_i = next((i for i, v in enumerate(vals) if "wger.de" in v or v.startswith("http")), None)
        if server_i is not None and vals[server_i] != APP_URL:
            tap_node(edits[server_i]); time.sleep(0.8); clear_field(); type_value(APP_URL); hide_kb(); continue
        others = [i for i in range(len(edits)) if i != server_i]
        # username = first other not containing pass/masked; password = next
        done_user = any(v == USER for v in vals)
        done_pass = any(v and set(v) <= {"\u2022", "*"} for v in vals)
        if not done_user and others:
            tap_node(edits[others[0]]); time.sleep(0.8); clear_field(); type_value(USER); hide_kb(); continue
        if not done_pass and len(others) > 1:
            tap_node(edits[others[1]]); time.sleep(0.8); clear_field(); type_value(PASS); hide_kb(); continue
        if not done_pass:
            swipe("up", tag + "-form-scroll"); continue
        break
    hide_kb(); r = dump(tag + "-setup-filled"); print("WGER FILLED", texts(r), flush=True)
    # Log in button is desc-only; tap lowest exact desc.
    cands = [n for n in nodes(r) if (n.get("content-desc") or "").strip() == "Log in"]
    if not cands: raise RuntimeError(f"wger setup: no Log in button ui={texts(r)}")
    cands.sort(key=lambda n: center(n)[1]); tap_node(cands[-1]); time.sleep(7)
    r = dump(tag + "-after-setup"); print("WGER AFTER SETUP", texts(r), flush=True)
    r = dismiss_dialogs(r, tag)
    if find(r, substr="Couldn't connect to server"):
        # App synced exercises then showed this (51302814988); OK -> home.
        try_tap([], ["OK"], tag + "-conn-ok"); time.sleep(4)
        r = dump(tag + "-after-ok"); print("WGER AFTER OK", texts(r), flush=True)
    if find(r, substr="Use custom server") or find(r, substr="password is too short"):
        raise RuntimeError(f"wger setup gate: still on login ui={texts(r)}")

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
    wger_setup(tag); time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", str(after)[:800], flush=True)
    return {"tag": tag, "before": before, "after": after}
if __name__ == "__main__":
    run_main(arm)
