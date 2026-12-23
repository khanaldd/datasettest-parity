#!/usr/bin/env python3
"""wger-1084 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B floor11.
Bug: copy previous workout entries, adjust, finish: log saved under earlier
seeded date, today empty. Right: log date = today.
Seed: register made-up user via API/UI gate, routine+2 exercises+prior-date
log via wger API v2 (routes explore-locked, raw printed). Token in memory.
Check: GET /api/v2/workoutlog/ dates for seeded exercises (today vs earlier)."""
import os, sys, time, datetime
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from api import Client, wait_health

PORT = 12604
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
TODAY = datetime.date.today().isoformat()
EARLIER = (datetime.date.today() - datetime.timedelta(days=3)).isoformat()
_token = None

def client():
    c = Client(BASE); wait_health(c, "/", want=(200, 302, 401, 403))
    return c

def token():
    global _token
    if _token: return _token
    c = client()
    code, out = c.json("POST", "/api/v2/register/",
                       {"username": USER, "password": PASS,
                        "email": f"{USER}@example.com"})
    print("register", code, flush=True)
    code, out = c.json("POST", "/api/v2/token",
                       {"username": USER, "password": PASS})
    print("token", code, "keys", list(out) if isinstance(out, dict) else type(out),
          flush=True)
    if isinstance(out, dict):
        _token = out.get("access") or out.get("token")
    if not _token:
        raise RuntimeError("SEED GATE: wger API token not obtained (register/token route)")
    return _token

def auth_client():
    c = client(); c.headers["Authorization"] = f"Bearer {token()}"
    return c

def seed():
    c = auth_client()
    # discover exercises (stock data must exist; gate if empty DB)
    code, out = c.json("GET", "/api/v2/exerciseinfo/?limit=5")
    results = out.get("results", []) if isinstance(out, dict) else []
    print("exercises", code, len(results), flush=True)
    if len(results) < 2:
        raise RuntimeError("SEED GATE: wger exercise stock data absent (load fixtures)")
    ex_ids = [r["id"] for r in results[:2]]
    # delete prior logs for today+earlier on these exercises (reset each arm)
    code, out = c.json("GET", "/api/v2/workoutlog/?limit=200")
    for log in out.get("results", []) if isinstance(out, dict) else []:
        if log.get("exercise") in ex_ids and str(log.get("date", ""))[:10] in (TODAY, EARLIER):
            print("delete log", log.get("id"),
                  c.req("DELETE", f"/api/v2/workoutlog/{log['id']}/")[0], flush=True)
    # prior-date entries to copy from
    for ex in ex_ids:
        code, out = c.json("POST", "/api/v2/workoutlog/",
                           {"exercise": ex, "date": EARLIER, "reps": 8,
                            "weight": 40, "repetitions_unit": 1, "weight_unit": 1})
        print("seed prior log", ex, code, out, flush=True)
    # routine for app navigation (shape explore-locked)
    code, out = c.json("POST", "/api/v2/routine/",
                       {"name": "Parity Routine 1084", "start": TODAY, "end": TODAY})
    print("routine", code, out, flush=True)
    return get(ex_ids)

def get(ex_ids=None):
    c = auth_client()
    if ex_ids is None:
        code, out = c.json("GET", "/api/v2/exerciseinfo/?limit=5")
        ex_ids = [r["id"] for r in out.get("results", [])[:2]]
    code, out = c.json("GET", "/api/v2/workoutlog/?limit=200")
    logs = [{"exercise": l.get("exercise"), "date": str(l.get("date"))[:10],
             "reps": l.get("reps"), "weight": str(l.get("weight"))}
            for l in out.get("results", []) if l.get("exercise") in ex_ids] \
        if isinstance(out, dict) else []
    print("logs", logs, "today", TODAY, "earlier", EARLIER, flush=True)
    return {"today": TODAY, "earlier": EARLIER, "logs": logs,
            "today_count": sum(1 for l in logs if l["date"] == TODAY)}

def do_task(tag, second=False):
    tap_any([], ["Parity Routine 1084", "Workout", "Routines", "Training"],
            tag + "-routine"); time.sleep(3); dump(tag + "-routine-detail")
    for i in (1, 2):
        # open exercise i (labels unknown until explore: tap first rows)
        r = dump(f"{tag}-ex{i}-probe"); print("UI ex", texts(r), flush=True)
        if not try_tap([], ["Copy", "Copy previous", "Previous entry"],
                       f"{tag}-copy{i}"):
            tap_any([], ["Log", "Add log", "New entry", "+"], f"{tag}-log{i}")
            time.sleep(2); dump(f"{tag}-logform{i}")
            try_tap([], ["Copy previous", "Copy"], f"{tag}-copy{i}b")
        time.sleep(2); dump(f"{tag}-entry{i}")
        try: set_field(["weight"], ["Weight"], "42.5", f"{tag}-weight{i}")
        except Exception as e: print("weight miss", e, flush=True)
        try: set_field(["reps", "repetitions"], ["Reps", "Repetitions"], "9",
                       f"{tag}-reps{i}")
        except Exception as e: print("reps miss", e, flush=True)
        hide_kb(); dump(f"{tag}-before-save{i}")
        tap_any(["save", "done"], ["Save", "Done", "Add"], f"{tag}-save{i}")
        time.sleep(3); dump(f"{tag}-after-save{i}")
        if i == 1:
            adb("shell", "input", "keyevent", "KEYCODE_BACK"); time.sleep(2)
            swipe("up", tag + "-scroll-ex2")
    dump(tag + "-before-save")
    tap_any([], ["Finish", "Finish workout", "Complete", "Done"], tag + "-finish")
    time.sleep(4); dump(tag + "-after-save")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    pkg = install_discover(apk, tag, "de.wger.flutter")
    launch(pkg, tag)
    setup_server_login(tag, APP_URL); time.sleep(6); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(5)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
