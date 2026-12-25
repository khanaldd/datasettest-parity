#!/usr/bin/env python3
"""wger-1084 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B floor11.
Bug: copy previous workout entries, adjust, finish: log saved under earlier
seeded date, today empty. Right: log date = today.
Seed: register made-up user via API/UI gate, routine+2 exercises+prior-date
log via wger API v2 (routes explore-locked, raw printed). Token in memory.
Check: GET /api/v2/workoutlog/ dates for seeded exercises (today vs earlier)."""
import os, sys, time, datetime, re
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
    # fresh JWT each call: access token expires ~15min (51726004070)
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
        if log.get("exercise") in ex_ids:
            print("delete log", log.get("id"),
                  c.req("DELETE", f"/api/v2/workoutlog/{log['id']}/")[0], flush=True)
    # routine + day + slots + entries first, so prior logs can link to
    # routine/slot_entry (51715074029: unlinked logs -> routine logs []
    # -> no copy-to-new-entry in gym mode, the actual bug trigger)
    code, out = c.json("GET", "/api/v2/routine/?limit=50")
    for r in out.get("results", []) if isinstance(out, dict) else []:
        if r.get("name") == "Parity Routine 1084":
            print("delete routine", r["id"], c.req("DELETE", f"/api/v2/routine/{r['id']}/")[0], flush=True)
    start = (datetime.date.today() - datetime.timedelta(days=7)).isoformat()
    end = (datetime.date.today() + datetime.timedelta(days=7)).isoformat()
    code, out = c.json("POST", "/api/v2/routine/",
                       {"name": "Parity Routine 1084", "start": start, "end": end})
    print("routine", code, out, flush=True)
    rid = out.get("id") if isinstance(out, dict) else None
    entry_ids = []
    if rid:
        code, day = c.json("POST", "/api/v2/day/",
                           {"routine": rid, "order": 1, "name": "Day 1",
                            "description": "", "is_rest": False,
                            "need_logs_to_advance": False})
        print("day", code, day, flush=True)
        did = day.get("id") if isinstance(day, dict) else None
        if did:
            for i, ex in enumerate(ex_ids, 1):
                code, slot = c.json("POST", "/api/v2/slot/",
                                    {"day": did, "order": i, "comment": ""})
                print("slot", code, slot, flush=True)
                sid = slot.get("id") if isinstance(slot, dict) else None
                if sid:
                    code, entry = c.json("POST", "/api/v2/slot-entry/",
                                         {"slot": sid, "exercise": ex, "order": 1,
                                          "type": "normal", "comment": ""})
                    print("slot-entry", code, entry, flush=True)
                    eid = entry.get("id") if isinstance(entry, dict) else None
                    entry_ids.append(eid)
                    # Planned-set configs: without them web add-logs
                    # rows exist but Submit posts only the session
                    # (51723828894/51724404273, configs [] in structure)
                    if eid:
                        for route, val in [("sets-config", 1),
                                           ("repetitions-config", 8),
                                           ("weight-config", 40)]:
                            code, out = c.json("POST", f"/api/v2/{route}/",
                                               {"slot_entry": eid, "iteration": 1,
                                                "value": val})
                            print(route, eid, code, out, flush=True)
    # prior-date entries to copy from, linked to routine + slot_entry
    for ex, eid in zip(ex_ids, entry_ids):
        code, out = c.json("POST", "/api/v2/workoutlog/",
                           {"exercise": ex, "date": EARLIER, "repetitions": 8,
                            "weight": 40, "repetitions_unit": 1, "weight_unit": 1,
                            "routine": rid, "slot_entry": eid})
        print("seed prior log", ex, code, out, flush=True)
    if rid:
        code, out = c.json("GET", f"/api/v2/routine/{rid}/logs/")
        print("routine logs", code, out, flush=True)
        code, out = c.json("GET", f"/api/v2/routine/{rid}/structure/")
        print("routine structure", code, str(out)[:3000], flush=True)
    return get(ex_ids)

def get(ex_ids=None):
    c = auth_client()
    if ex_ids is None:
        code, out = c.json("GET", "/api/v2/exerciseinfo/?limit=5")
        ex_ids = [r["id"] for r in out.get("results", [])[:2]]
    code, out = c.json("GET", "/api/v2/workoutlog/?limit=200")
    logs = [{"exercise": l.get("exercise"), "date": str(l.get("date"))[:10],
             "reps": l.get("repetitions"), "weight": str(l.get("weight"))}
            for l in out.get("results", []) if l.get("exercise") in ex_ids] \
        if isinstance(out, dict) else []
    print("logs", logs, "today", TODAY, "earlier", EARLIER, flush=True)
    # Adjusted entries only (9 reps x 42 kg, vs seeded 8x40): a save that
    # never happened must not read as "earlier date" (51726004070 route
    # never tapped the past log, so buggy saved today like fixed).
    adj = [l for l in logs if str(l["reps"]) in ("9", "9.00")
           and str(l["weight"]) in ("42", "42.00")]
    tc = sum(1 for l in adj if l["date"] == TODAY)
    ec = sum(1 for l in adj if l["date"] < TODAY)
    print("adjusted today_count", tc, "earlier_count", ec, flush=True)
    if tc and not ec:
        return {"log_date": "today"}
    if ec and not tc:
        return {"log_date": "earlier seeded date"}
    return {"log_date": f"none-or-mixed today_adj={tc} earlier_adj={ec}"}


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
    for attempt in range(30):
        r = dump(tag + f"-form{attempt}"); print("WGER FORM", texts(r), flush=True)
        if find(r, substr="An Error Occurred"):
            # Stacked error dialogs, one per server-field keystroke
            # (51741917142: OK x30 in loop never cleared the stack).
            # Tap OK coords repeatedly without a dump between taps.
            for _ in range(60):
                adb("shell", "input", "tap", "824", "1558"); time.sleep(0.35)
            time.sleep(2); continue
        edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
        vals = [(n.get("text") or "") for n in edits]
        print("wger edits", vals, flush=True)
        server_i = next((i for i, v in enumerate(vals) if "wger.de" in v or v.startswith("http")), None)
        if server_i is not None and vals[server_i] != APP_URL:
            tap_node(edits[server_i]); time.sleep(0.8); adb("shell","input","keycombination","113","29"); time.sleep(0.4); type_value(APP_URL); hide_kb(); continue
        others = [i for i in range(len(edits)) if i != server_i]
        # username = first other not containing pass/masked; password = next
        done_user = any(v == USER for v in vals)
        done_pass = any(v and set(v) <= {"\u2022", "*"} for v in vals)
        if not done_user and others:
            tap_node(edits[others[0]]); time.sleep(0.8); type_value(USER); hide_kb(); continue
        if not done_pass and len(others) > 1:
            tap_node(edits[others[1]]); time.sleep(0.8); type_value(PASS); hide_kb(); continue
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
    r = dump(tag + "-dashboard"); print("WGER DASH", texts(r), flush=True)
    if exact_nodes(r, "Go to detail page"):
        tap_any([], ["Go to detail page"], tag + "-routine")
    else:
        tap_any([], ["Parity Routine 1084", "Workout", "Routines", "Training"],
                tag + "-routine")
    time.sleep(3); r = dump(tag + "-routine-detail"); print("WGER ROUTINE", texts(r), flush=True)
    if exact_nodes(r, "Day 1"):
        tap_any([], ["Day 1"], tag + "-day1"); time.sleep(3)
        r = dump(tag + "-day-open"); print("WGER DAY", texts(r), flush=True)
        if exact_nodes(r, "Start"):
            tap_any([], ["Start"], tag + "-start-workout"); time.sleep(3)
            r = dump(tag + "-workout-open"); print("WGER WORKOUT", texts(r), flush=True)
    for i in ((1,) if second else (1, 2)):
        # Gym mode is paged: exercise detail -> next-arrow (bottom right)
        # is the log page (51344829698 workout-open screenshot).
        for pg in range(3):
            r = dump(f"{tag}-gympage{i}-{pg}"); print("WGER GYM PAGE", texts(r), flush=True)
            if any(k in str(texts(r)) for k in ("Copy", "Weight", "Repetitions", "New entry", "Add set")):
                break
            adb("shell", "input", "tap", "1010", "2280"); time.sleep(2)
        for j in range(5):
            r = dump(f"{tag}-ex{i}-probe{j}"); print("UI ex", texts(r), flush=True)
            if any(k in str(texts(r)) for k in ("Copy", "Log", "Weight", "Reps", "Save", "Add set")):
                break
            adb("shell", "input", "swipe", "540", "1800", "540", "700", "400"); time.sleep(1.5)
        r = dump(f"{tag}-entry-probe{i}")
        # Copy-to-new-entry (bug trigger, fix 1d2bcc62 setLog date):
        # previous training log button "8 \u00d7 40 kg\n<earlier date>".
        # Tapping it copies into New entry; buggy keeps earlier date.
        # 51726004070: loose "x/kg/Button" matched the full-screen header
        # container ("33%, <exercise> 8 x 40 kg 1/1"), tap did nothing,
        # default New entry (today) was edited instead of the copied log.
        # Past-log tile is exactly "8 \u00d7 40 kg\n<date>" (log_page.dart
        # LogsPastLogsWidget ListTile onTap -> setLog(pastLog)).
        copied = False
        for n in nodes(r):
            d = (n.get("content-desc") or "").strip()
            if re.fullmatch(r"8 \u00d7 40 kg\n\d{1,2}/\d{1,2}/\d{4}", d) \
                    and "Button" in n.get("class", ""):
                print("wger copy previous log", repr(d), n.get("bounds"), flush=True)
                tap_node(n); time.sleep(2.5); copied = True; break
        r = dump(f"{tag}-after-copy{i}")
        print("WGER AFTER COPY", texts(r), flush=True)
        if not copied:
            raise RuntimeError(f"wger copy gate: past-log tile not found ex{i} ui={texts(r)}")
        time.sleep(2); dump(f"{tag}-entry{i}")
        # New entry form: EditTexts [repetitions, weight]; both required
        # (51353486925 weight empty -> no POST).
        r = dump(f"{tag}-entryform{i}")
        edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
        print("wger entry edits", [(n.get("text"), n.get("bounds")) for n in edits], flush=True)
        # Buggy 1.10.0 keyboard disappears per keystroke (issue #1084):
        # type one char, re-tap field, next char. Integer weight avoids
        # decimal-separator crash seen in 51715074029 ("42.5" -> "4" +
        # error dialog). Select-all only; mass DEL also loses focus.
        for idx, val in [(0, "9"), (1, "42")]:
            for attempt in range(3):
                r = dump(f"{tag}-entryform{i}-{idx}-{attempt}")
                if find(r, substr="An Error Occurred"):
                    try_tap([], ["OK"], f"{tag}-err-ok{i}"); time.sleep(2); continue
                edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
                if idx >= len(edits): break
                if (edits[idx].get("text") or "") == val: break
                tap_node(edits[idx]); time.sleep(0.8)
                adb("shell", "input", "keycombination", "113", "29"); time.sleep(0.4)
                for ch in val:
                    type_value(ch); time.sleep(0.6)
                    r = dump(f"{tag}-entryform{i}-{idx}-ch")
                    if find(r, substr="An Error Occurred"):
                        try_tap([], ["OK"], f"{tag}-err-ok{i}"); time.sleep(2); break
                    edits2 = [n for n in nodes(r) if "EditText" in n.get("class", "")]
                    if idx < len(edits2):
                        tap_node(edits2[idx]); time.sleep(0.6)
            r = dump(f"{tag}-entryform{i}-{idx}")
            print("wger entry after type", i, idx,
                  [(n.get("text")) for n in nodes(r) if "EditText" in n.get("class", "")],
                  flush=True)
        hide_kb(); dump(f"{tag}-before-save{i}")
        tap_any(["save", "done"], ["Save", "Done", "Add"], f"{tag}-save{i}")
        time.sleep(3); dump(f"{tag}-after-save{i}")
        if i == 1:
            # advance gym pages (pause -> exercise 2 detail -> log)
            for pg in range(4):
                adb("shell", "input", "tap", "1010", "2280"); time.sleep(2)
                r = dump(f"{tag}-advance{pg}"); print("WGER ADVANCE", texts(r), flush=True)
                if exact_nodes(r, "New entry"):
                    break
    dump(tag + "-before-save")
    for pg in range(8 if second else 3):
        if try_tap([], ["Finish", "Finish workout", "Complete", "Done"], tag + "-finish"):
            break
        adb("shell", "input", "tap", "1010", "2280"); time.sleep(2); dump(tag + f"-finish-advance{pg}")
    time.sleep(4); dump(tag + "-after-save")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    pkg = install_discover(apk, tag, "de.wger.flutter")
    launch(pkg, tag)
    try:
        wger_setup(tag)
    except RuntimeError as e:
        # 51735926717 fixed-3: flaky "An Error Occurred" dialog loop
        # during login form fill (buggy3/3 + fixed2/2 already clean).
        # Harness retry from clean app data, once.
        print(tag, "setup retry after", e, flush=True)
        adb("shell", "pm", "clear", pkg); time.sleep(2)
        launch(pkg, tag + "-retry")
        wger_setup(tag + "-retry")
    time.sleep(6); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(5)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
