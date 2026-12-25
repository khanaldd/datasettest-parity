#!/usr/bin/env python3
"""wger-790 prove. Bug: today's pre-existing workout session has
time_start/time_end null; buggy 1.8.1 stringToTime(null)=00:00 seeds the
gym-mode session form, saving writes 00:00/00:00. Fixed 1.8.2 (PR794)
fills start=gym start, end=now. Website SessionForm (react, Apr 2025 era)
has Start/End TimePickers submitting time_start/time_end.
Seed: routine+Day1+2 exercises+today session null/null via API.
Check: GET /api/v2/workoutsession/ for seeded routine."""
import os, sys, time, datetime
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from api import Client, wait_health

PORT = 12940
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
TODAY = datetime.date.today().isoformat()
ROUTINE = "Parity Routine 790"
_state = {"token": None, "rid": None, "ex": []}

def client():
    c = Client(BASE); wait_health(c, "/", want=(200, 302, 401, 403, 404))
    return c

def auth_client():
    if True:  # fresh token each call: access lifetime is short
        c = client()
        print("register", c.json("POST", "/api/v2/register/",
              {"username": USER, "password": PASS,
               "email": f"{USER}@example.com"})[0], flush=True)
        code, out = c.json("POST", "/api/v2/token",
                           {"username": USER, "password": PASS})
        print("token", code, list(out) if isinstance(out, dict) else type(out), flush=True)
        if isinstance(out, dict):
            _state["token"] = out.get("access") or out.get("token")
        if True:  # fresh token each call: access lifetime is short
            raise RuntimeError("SEED GATE: wger token not obtained")
    c = client(); c.headers["Authorization"] = f"Bearer {_state['token']}"
    return c

def seed():
    c = auth_client()
    code, out = c.json("GET", "/api/v2/exerciseinfo/?limit=5")
    results = out.get("results", []) if isinstance(out, dict) else []
    print("exercises", code, len(results), flush=True)
    if len(results) < 2:
        raise RuntimeError("SEED GATE: wger exercise stock data absent")
    ex_ids = [r["id"] for r in results[:2]]
    _state["ex"] = ex_ids
    # reset: delete prior routine (cascade sessions) + today's logs
    code, out = c.json("GET", "/api/v2/routine/?limit=50")
    for r in out.get("results", []) if isinstance(out, dict) else []:
        if r.get("name") == ROUTINE:
            print("delete routine", r["id"],
                  c.req("DELETE", f"/api/v2/routine/{r['id']}/")[0], flush=True)
    code, out = c.json("GET", "/api/v2/workoutlog/?limit=200")
    for log in out.get("results", []) if isinstance(out, dict) else []:
        if log.get("exercise") in ex_ids and str(log.get("date", ""))[:10] == TODAY:
            print("delete log", log.get("id"),
                  c.req("DELETE", f"/api/v2/workoutlog/{log['id']}/")[0], flush=True)
    code, out = c.json("POST", "/api/v2/routine/",
                       {"name": ROUTINE, "start": TODAY, "end": TODAY})
    print("routine", code, out, flush=True)
    rid = out.get("id") if isinstance(out, dict) else None
    if not rid:
        raise RuntimeError(f"SEED GATE: routine create failed {code} {out}")
    _state["rid"] = rid
    code, day = c.json("POST", "/api/v2/day/",
                       {"routine": rid, "order": 1, "name": "Day 1",
                        "description": "", "is_rest": False,
                        "need_logs_to_advance": False})
    print("day", code, day, flush=True)
    did = day.get("id") if isinstance(day, dict) else None
    _state["did"] = did
    for i, ex in enumerate(ex_ids, 1):
        code, slot = c.json("POST", "/api/v2/slot/",
                            {"day": did, "order": i, "comment": ""})
        sid = slot.get("id") if isinstance(slot, dict) else None
        print("slot", i, code, sid, flush=True)
        code, entry = c.json("POST", "/api/v2/slot-entry/",
                             {"slot": sid, "exercise": ex, "order": 1,
                              "type": "normal", "comment": ""})
        print("slot-entry", i, code, entry, flush=True)
        for ep, val in [("sets-config", 2), ("repetitions-config", 8),
                        ("weight-config", 40)]:
            code, cfg = c.json("POST", f"/api/v2/{ep}/",
                               {"slot_entry": entry.get("id"), "iteration": 1,
                                "value": val, "operation": "r",
                                "step": "abs", "repeat": False})
            print(ep, i, code, cfg, flush=True)
    # today's session, null times (the reported state)
    code, out = c.json("POST", "/api/v2/workoutsession/",
                       {"routine": rid, "day": did, "date": TODAY,
                        "impression": "2", "notes": "",
                        "time_start": None, "time_end": None})
    print("seed session null/null", code, out, flush=True)
    if code not in (200, 201):
        raise RuntimeError(f"SEED GATE: session create failed {code} {out}")
    return get()

def get():
    c = auth_client()
    code, out = c.json("GET", "/api/v2/workoutsession/?limit=200")
    sess = [s for s in out.get("results", [])
            if s.get("routine") == _state["rid"]] if isinstance(out, dict) else []
    print("sessions", sess, flush=True)
    code, out = c.json("GET", "/api/v2/workoutlog/?limit=200")
    logs = [l for l in out.get("results", [])
            if l.get("exercise") in _state["ex"]
            and str(l.get("date", ""))[:10] == TODAY] if isinstance(out, dict) else []
    print("today logs", [(l.get("exercise"), l.get("reps"), str(l.get("weight"))) for l in logs], flush=True)
    if not sess:
        return {"session_times": "missing"}
    s = sess[-1]
    ts, te = s.get("time_start"), s.get("time_end")
    print("raw time_start/time_end", ts, te, flush=True)
    if ts is None and te is None:
        return {"session_times": "null"}
    def norm(v):
        return str(v)[:5] if v else None
    if norm(ts) == "00:00" and norm(te) == "00:00":
        return {"session_times": "00:00/00:00"}
    if ts and te and norm(ts) != "00:00" and norm(te) != "00:00":
        return {"session_times": "actual"}
    return {"session_times": f"other:{ts}/{te}"}

def wger_setup(tag):
    """Same login drive as wger-1084/990 (desc-only buttons, server field)."""
    r = dump(tag + "-setup0"); print("WGER SETUP UI", texts(r), flush=True)
    r = dismiss_dialogs(r, tag)
    if exact_nodes(r, "Use custom server"):
        tap_any([], ["Use custom server"], tag + "-custom"); time.sleep(2)
    for attempt in range(4):
        r = dump(tag + f"-form{attempt}"); print("WGER FORM", texts(r), flush=True)
        edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
        vals = [(n.get("text") or "") for n in edits]
        print("wger edits", vals, flush=True)
        server_i = next((i for i, v in enumerate(vals)
                         if "wger.de" in v or v.startswith("http")), None)
        if server_i is not None and vals[server_i] != APP_URL:
            tap_node(edits[server_i]); time.sleep(0.8); clear_field()
            type_value(APP_URL); hide_kb(); continue
        others = [i for i in range(len(edits)) if i != server_i]
        done_user = any(v == USER for v in vals)
        done_pass = any(v and set(v) <= {"\u2022", "*"} for v in vals)
        if not done_user and others:
            tap_node(edits[others[0]]); time.sleep(0.8); clear_field()
            type_value(USER); hide_kb(); continue
        if not done_pass and len(others) > 1:
            tap_node(edits[others[1]]); time.sleep(0.8); clear_field()
            type_value(PASS); hide_kb(); continue
        if not done_pass:
            swipe("up", tag + "-form-scroll"); continue
        break
    hide_kb(); r = dump(tag + "-setup-filled")
    print("WGER FILLED", texts(r), flush=True)
    cands = [n for n in nodes(r) if (n.get("content-desc") or "").strip() == "Log in"]
    if not cands:
        raise RuntimeError(f"wger setup: no Log in button ui={texts(r)}")
    cands.sort(key=lambda n: center(n)[1]); tap_node(cands[-1]); time.sleep(7)
    r = dump(tag + "-after-setup"); print("WGER AFTER SETUP", texts(r), flush=True)
    r = dismiss_dialogs(r, tag)
    if find(r, substr="Couldn't connect to server"):
        try_tap([], ["OK"], tag + "-conn-ok"); time.sleep(4)
        r = dump(tag + "-after-ok"); print("WGER AFTER OK", texts(r), flush=True)
    if find(r, substr="Use custom server") or find(r, substr="password is too short"):
        raise RuntimeError(f"wger setup gate: still on login ui={texts(r)}")

def next_page(tag):
    adb("shell", "input", "tap", "1010", "2280"); time.sleep(2.5)
    r = dump(tag); print("WGER PAGE", tag, texts(r), flush=True)
    return r

def on_log_page(r):
    t = str(texts(r))
    return "New entry" in t or ("Repetitions" in t and "Weight" in t)

def on_session_page(r):
    t = str(texts(r))
    return any(k in t for k in ("Time start", "Start time", "time_start")) or \
        ("00:00" in t and "Save" in t) or "impression" in t.lower()

def log_set(tag, reps, weight):
    r = dump(tag + "-form")
    edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
    print("entry edits", [(n.get("text"), n.get("bounds")) for n in edits], flush=True)
    # EditTexts [repetitions, weight, ...]; fill first two
    for idx, val in [(0, reps), (1, weight)]:
        if idx < len(edits):
            tap_node(edits[idx]); time.sleep(0.8); clear_field()
            type_value(val); hide_kb(); time.sleep(0.8)
            r = dump(f"{tag}-form{idx}")
            edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
    hide_kb(); dump(tag + "-before-save")
    tap_any(["save", "done"], ["Save", "Done", "Add"], tag + "-save")
    time.sleep(3); dump(tag + "-after-save")

def walk_to_session(tag, log_sets=True):
    """Advance gym-mode pages: log each set on log pages until the
    Workout session page. Returns sets logged."""
    logged = 0
    for pg in range(30):
        r = dump(f"{tag}-walk{pg}")
        print("WGER WALK", pg, texts(r), flush=True)
        if on_session_page(r):
            return logged
        if on_log_page(r) and log_sets:
            logged += 1
            log_set(f"{tag}-set{logged}", "8", "40" if logged % 2 else "42.5")
            continue
        r = next_page(f"{tag}-walk-next{pg}")
        if on_session_page(r):
            return logged
    raise RuntimeError("session page not reached")

def do_task(tag, second=False):
    r = dump(tag + "-dashboard"); print("WGER DASH", texts(r), flush=True)
    if exact_nodes(r, "Go to detail page"):
        tap_any([], ["Go to detail page"], tag + "-routine")
    else:
        tap_any([], [ROUTINE, "Workout", "Routines"], tag + "-routine")
    time.sleep(3); r = dump(tag + "-routine-detail")
    print("WGER ROUTINE", texts(r), flush=True)
    if exact_nodes(r, "Day 1"):
        tap_any([], ["Day 1"], tag + "-day1"); time.sleep(3)
        r = dump(tag + "-day-open"); print("WGER DAY", texts(r), flush=True)
    if exact_nodes(r, "Start"):
        tap_any([], ["Start"], tag + "-start"); time.sleep(3)
        r = dump(tag + "-gym-open"); print("WGER GYM", texts(r), flush=True)
    logged = walk_to_session(tag, log_sets=True)
    print("sets logged", logged, flush=True)
    if second:
        # second route: leave gym mode and return, then save session
        adb("shell", "input", "tap", "70", "200"); time.sleep(3)
        r = dump(tag + "-second-left"); print("SECOND LEFT", texts(r), flush=True)
        for lab in ["Go to detail page", ROUTINE, "Day 1", "Start"]:
            r = dump(tag + "-second-probe")
            if exact_nodes(r, lab):
                tap_any([], [lab], tag + f"-second-{lab}"); time.sleep(3)
        walk_to_session(tag + "-second", log_sets=False)
    dump(tag + "-before-save")
    tap_any(["save", "done"], ["Save", "Done"], tag + "-session-save")
    time.sleep(4); dump(tag + "-after-save")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    pkg = install_discover(apk, tag, "de.wger.flutter")
    launch(pkg, tag)
    wger_setup(tag); time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
