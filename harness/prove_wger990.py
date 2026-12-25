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
    # wger-1084 pattern: routine+day+slot+entry+configs first,
    # prior log linked routine+slot_entry, start -7d/end +7d.
    # 51747624031: unlinked log + today..+30 routine -> app
    # Routines empty ("Ready to start?").
    global _ex
    import datetime
    c = auth_client()
    code, out = c.json("GET", "/api/v2/exerciseinfo/?limit=5")
    results = out.get("results", []) if isinstance(out, dict) else []
    if not results: raise RuntimeError("SEED GATE: no exercise stock data")
    _ex = results[0]["id"]
    today = datetime.date.today()
    code, out = c.json("GET", "/api/v2/workoutlog/?limit=200")
    for log in out.get("results", []) if isinstance(out, dict) else []:
        if log.get("exercise") == _ex:
            print("delete log", log.get("id"), c.req("DELETE", f"/api/v2/workoutlog/{log['id']}/")[0], flush=True)
    code, out = c.json("GET", "/api/v2/routine/?limit=50")
    for r in out.get("results", []) if isinstance(out, dict) else []:
        if r.get("name") == "Parity Routine 990":
            print("delete routine", r["id"], c.req("DELETE", f"/api/v2/routine/{r['id']}/")[0], flush=True)
    start = (today - datetime.timedelta(days=7)).isoformat()
    end = (today + datetime.timedelta(days=7)).isoformat()
    code, out = c.json("POST", "/api/v2/routine/",
                       {"name": "Parity Routine 990", "start": start, "end": end})
    print("routine", code, out, flush=True)
    rid = out.get("id") if isinstance(out, dict) else None
    eid = None
    if rid:
        code, day = c.json("POST", "/api/v2/day/",
                           {"routine": rid, "order": 1, "name": "Day 1",
                            "description": "", "is_rest": False,
                            "need_logs_to_advance": False})
        print("day", code, day, flush=True)
        did = day.get("id") if isinstance(day, dict) else None
        if did:
            code, slot = c.json("POST", "/api/v2/slot/",
                                {"day": did, "order": 1, "comment": ""})
            print("slot", code, slot, flush=True)
            sid = slot.get("id") if isinstance(slot, dict) else None
            if sid:
                code, entry = c.json("POST", "/api/v2/slot-entry/",
                                     {"slot": sid, "exercise": _ex, "order": 1,
                                      "type": "normal", "comment": ""})
                print("slot-entry", code, entry, flush=True)
                eid = entry.get("id") if isinstance(entry, dict) else None
                if eid:
                    for route, val in [("sets-config", 1),
                                       ("repetitions-config", 8),
                                       ("weight-config", 40)]:
                        code, out = c.json("POST", f"/api/v2/{route}/",
                                           {"slot_entry": eid, "iteration": 1,
                                            "value": val, "operation": "r",
                                            "step": "abs", "repeat": False})
                        print(route, eid, code, out, flush=True)
    # CONT2F-RETRY: prior log YESTERDAY like proven wger-1084
    # (51780045904 today-log seed -> routine never synced, empty
    # Routines). Copy-previous is from a previous day in the report.
    code, out = c.json("POST", "/api/v2/workoutlog/",
                       {"exercise": _ex,
                        "date": (today - datetime.timedelta(days=1)).isoformat(),
                        "repetitions": 8, "weight": 40,
                        "repetitions_unit": 1, "weight_unit": 1,
                        "rir": None, "routine": rid, "slot_entry": eid})
    print("seed previous log rir=null linked", code, out, flush=True)
    return get()
def get():
    c = auth_client()
    code, out = c.json("GET", "/api/v2/workoutlog/?limit=200")
    logs = [l for l in out.get("results", []) if l.get("exercise") == _ex] if isinstance(out, dict) else []
    logs.sort(key=lambda l: l.get("id") or 0)
    print("logs", [(l.get("id"), l.get("rir"), l.get("reps"), str(l.get("weight"))) for l in logs], flush=True)
    if len(logs) < 2:
        return {"rir": None, "log_count": len(logs)}
    v = logs[-1].get("rir")
    if v is not None:
        v = float(v); v = int(v) if v == int(v) else v
    return {"rir": v}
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
    hide_kb()
    for _try in range(3):
        r = dump(tag + "-setup-filled")
        ds = [d for _t, d, *_ in texts(r)]
        if any("Error Occurred" in d or "Couldn't connect" in d for d in ds):
            oks = [n for n in nodes(r) if (n.get("content-desc") or "").strip() == "OK"]
            if oks: tap_node(oks[0]); time.sleep(2); continue
        break
    print("WGER FILLED", texts(r), flush=True)
    # Log in button is desc-only; tap lowest exact desc.
    cands = [n for n in nodes(r) if (n.get("content-desc") or "").strip() == "Log in"]
    if not cands: raise RuntimeError(f"wger setup: no Log in button ui={texts(r)}")
    cands.sort(key=lambda n: center(n)[1]); tap_node(cands[-1]); time.sleep(7)
    r = dump(tag + "-after-setup"); print("WGER AFTER SETUP", texts(r), flush=True)
    r = dismiss_dialogs(r, tag)
    if find(r, substr="Couldn't connect to server"):
        # CONT2F-RETRY: capture technical details (sync chain breaks
        # before routine fetch in 1.9.1 AND 1.9.2, runs 51785079168/
        # 51787304239), then OK -> home.
        if try_tap([], ["Technical details"], tag + "-tech"):
            time.sleep(2); r = dump(tag + "-tech-detail")
            print("WGER TECH DETAIL", texts(r), flush=True)
            adb("shell","input","keyevent","KEYCODE_BACK"); time.sleep(2)
        try_tap([], ["OK"], tag + "-conn-ok"); time.sleep(4)
        r = dump(tag + "-after-ok"); print("WGER AFTER OK", texts(r), flush=True)
    if find(r, substr="Use custom server") or find(r, substr="password is too short"):
        raise RuntimeError(f"wger setup gate: still on login ui={texts(r)}")

def do_task(tag, second=False):
    # Gym-mode copy-previous as proven wger-1084: dashboard routine ->
    # Day 1 -> Start -> exercise detail -> next-arrow log page -> tap
    # past-log tile "8 x 40 kg/<date>" (copies into New entry; buggy
    # RiR becomes 0) -> Save.
    import re as _re
    def routine_visible(r):
        return bool(exact_nodes(r, "Go to detail page")
                    or find(r, substr="Parity Routine"))
    r = dump(tag + "-dashboard"); print("WGER990 DASH", texts(r), flush=True)
    for attempt in range(8):
        if routine_visible(r):
            break
        print("routine not synced, refresh attempt", attempt, flush=True)
        swipe("down", tag + f"-dash-refresh{attempt}"); time.sleep(8)
        r = dump(tag + f"-dash{attempt}"); print("WGER990 DASH R", texts(r), flush=True)
        if routine_visible(r):
            break
        adb("shell", "input", "tap", "324", "2263"); time.sleep(6)  # Workout tab
        swipe("down", tag + f"-workout-refresh{attempt}"); time.sleep(8)
        r = dump(tag + f"-workout{attempt}"); print("WGER990 WORKOUT", texts(r), flush=True)
        if routine_visible(r):
            break
        if attempt == 3:
            adb("shell", "am", "force-stop", PKG); time.sleep(2)
            launch(PKG, tag + "-relaunch"); time.sleep(12)
            r = dump(tag + "-relaunch-probe")
            if find(r, substr="Couldn't connect"):
                try_tap([], ["OK"], tag + "-relaunch-ok"); time.sleep(6)
        else:
            adb("shell", "input", "tap", "108", "2263"); time.sleep(5)  # Dashboard tab
        r = dump(tag + f"-dash-back{attempt}"); print("WGER990 DASH B", texts(r), flush=True)
    if not routine_visible(r):
        raise RuntimeError(f"wger routine sync gate: ui={texts(r)}")
    if exact_nodes(r, "Go to detail page"):
        tap_any([], ["Go to detail page"], tag + "-routine")
    else:
        tap_any([], ["Parity Routine 990"], tag + "-routine")
    time.sleep(3); r = dump(tag + "-routine-detail"); print("WGER990 ROUTINE", texts(r), flush=True)
    if exact_nodes(r, "Day 1"):
        tap_any([], ["Day 1"], tag + "-day1"); time.sleep(3)
        r = dump(tag + "-day-open"); print("WGER990 DAY", texts(r), flush=True)
    if exact_nodes(r, "Start"):
        tap_any([], ["Start"], tag + "-start"); time.sleep(3)
        r = dump(tag + "-gym-open"); print("WGER990 GYM", texts(r), flush=True)
    if second:
        # second route: leave gym mode, re-enter via routine, then copy
        adb("shell", "input", "tap", "70", "200"); time.sleep(3)
        r = dump(tag + "-second-left"); print("WGER990 SECOND LEFT", texts(r), flush=True)
        for lab in ["Go to detail page", "Parity Routine 990", "Day 1", "Start"]:
            r = dump(tag + "-second-probe")
            if exact_nodes(r, lab):
                tap_any([], [lab], tag + f"-second-{lab}"); time.sleep(3)
    copied = False
    for pg in range(5):
        r = dump(f"{tag}-gympage{pg}"); print("WGER990 GYM PAGE", texts(r), flush=True)
        for n in nodes(r):
            d = (n.get("content-desc") or "").strip()
            if _re.fullmatch(r"8 \u00d7 40 kg[^\n]*\n\d{1,2}/\d{1,2}/\d{4}", d) \
                    and "Button" in n.get("class", ""):
                print("wger990 copy previous log", repr(d), n.get("bounds"), flush=True)
                tap_node(n); time.sleep(2.5); copied = True; break
        if copied:
            break
        if any(k in str(texts(r)) for k in ("New entry", "Add set")):
            # on log page but tile below fold
            adb("shell", "input", "swipe", "540", "1800", "540", "700", "400"); time.sleep(1.5)
            continue
        adb("shell", "input", "tap", "1010", "2280"); time.sleep(2)  # next arrow
    r = dump(tag + "-after-copy"); print("WGER990 AFTER COPY", texts(r), flush=True)
    if not copied:
        raise RuntimeError(f"wger990 copy gate: past-log tile not found ui={texts(r)}")
    edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
    print("wger990 entry edits", [(n.get("text"), n.get("bounds")) for n in edits], flush=True)
    dump(tag + "-before-save")
    tap_any(["save", "done"], ["Save", "Done", "Add", "Confirm"], tag + "-save")
    time.sleep(4); dump(tag + "-after-save")

def arm(apk, tag, second=False):
    # CONT2F-RETRY: seed AFTER login + relaunch (routine seeded
    # before login never syncs on era alpha2 server, both APKs)
    auth_client()  # register made-up user so app login can succeed
    pkg = install_discover(apk, tag, PKG)
    launch(pkg, tag)
    wger_setup(tag); time.sleep(5); dump(tag + "-ready")
    before = seed(); print(tag, "before", str(before)[:800], flush=True)
    adb("shell","am","force-stop",PKG); time.sleep(2)
    launch(PKG, tag + "-seeded-relaunch"); time.sleep(12)
    r = dump(tag + "-seeded-probe")
    if find(r, substr="Couldn't connect"):
        try_tap([], ["OK"], tag + "-seeded-ok"); time.sleep(6)
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", str(after)[:800], flush=True)
    return {"tag": tag, "before": before, "after": after}
if __name__ == "__main__":
    run_main(arm)
