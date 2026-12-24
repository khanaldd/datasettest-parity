#!/usr/bin/env python3
"""nextcloud-talk-4248 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier A 15.
Bug: custom reminder date saved on run-date weekday in target week.
Right: run-date+10d 16:48. Check GET spreed reminder API. Pin TZ in runner."""
import os, sys, time, datetime, urllib.parse
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from nc_common import nc_client, enable_app, ensure_trusted_and_app

PORT, PKG = 12401, "com.nextcloud.talk2"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
ROOM, MSG = "Parity Talk 4248", "Parity reminder message 4248"
_token = None
_msg_cur = MSG

def target_wrong():
    today = datetime.date.today()
    target = today + datetime.timedelta(days=10)
    # same weekday as today, in target week (Mon-start week containing target)
    # Sunday-start week (51472512653: target Sun Jan3 -> wrong Thu Jan7)
    sunday = target - datetime.timedelta(days=(target.weekday() + 1) % 7)
    wrong = sunday + datetime.timedelta(days=(today.weekday() + 1) % 7)
    fmt = lambda d: datetime.datetime(d.year, d.month, d.day, 16, 45)
    return fmt(target), fmt(wrong)

def seed():
    global _token
    ensure_trusted_and_app(PORT, "spreed")
    c = nc_client(PORT)
    if not enable_app(c, "spreed"):
        raise RuntimeError("seed gate: spreed (Talk) server app not installed/enabled")
    code, rooms = c.json("GET", "/ocs/v2.php/apps/spreed/api/v4/room?format=json")
    # Round4: rooms payload was a list -> AttributeError on .get.
    data = (rooms.get("ocs", {}).get("data", [])
            if isinstance(rooms, dict) else rooms if isinstance(rooms, list) else [])
    if isinstance(data, dict):
        data = [data]
    for r in data if isinstance(data, list) else []:
        if isinstance(r, dict) and r.get("displayName") == ROOM:
            _token = r.get("token")
    if not _token:
        code, room = c.json("POST", "/ocs/v2.php/apps/spreed/api/v4/room?format=json",
                            {"roomType": 2, "roomName": ROOM}, form=True)
        d = room.get("ocs", {}).get("data", {}) if isinstance(room, dict) else {}
        if isinstance(d, list):
            d = d[0] if d else {}
        if not isinstance(d, dict) or not d.get("token"):
            raise RuntimeError(f"seed gate: room create failed code={code} room={str(room)[:500]}")
        _token = d.get("token")
    t, w = target_wrong()
    print("seed room token", _token, "target", t, int(t.timestamp()),
          "wrong", w, int(w.timestamp()), flush=True)
    return get()

def _message_id(c):
    code, msgs = c.json("GET", f"/ocs/v2.php/apps/spreed/api/v1/chat/{_token}"
                        "?format=json&lookIntoFuture=0&limit=100")
    data = msgs.get("ocs", {}).get("data", []) if isinstance(msgs, dict) else []
    ids = [m["id"] for m in data if isinstance(m, dict) and m.get("message") == _msg_cur]
    return max(ids) if ids else None

def get():
    if not _token:
        return {"reminder_is_target": False, "reminder_is_wrong_weekday": False}
    c = nc_client(PORT)
    mid = _message_id(c)
    if not mid:
        return {"reminder_is_target": False, "reminder_is_wrong_weekday": False}
    code, rem = c.json("GET", f"/ocs/v2.php/apps/spreed/api/v1/chat/{_token}/{mid}/reminder?format=json")
    d = rem.get("ocs", {}).get("data", rem) if isinstance(rem, dict) else rem
    t, w = target_wrong()
    print("reminder raw", d, "mid", mid, "target", int(t.timestamp()), "wrong", int(w.timestamp()), flush=True)
    epoch = None
    def find_epoch(o):
        if isinstance(o, (int, float)) and o > 1000000000: return int(o)
        if isinstance(o, dict):
            for v in o.values():
                e = find_epoch(v)
                if e: return e
        if isinstance(o, list):
            for v in o:
                e = find_epoch(v)
                if e: return e
        if isinstance(o, str) and o.isdigit() and int(o) > 1000000000: return int(o)
        return None
    epoch = find_epoch(d)
    return {"reminder_is_target": epoch is not None and abs(epoch-int(t.timestamp())) < 3600,
            "reminder_is_wrong_weekday": epoch is not None and abs(epoch-int(w.timestamp())) < 3600}

def do_task(tag, second=False):
    global _msg_cur
    # Unique message per arm (51489073731: identical messages accumulate,
    # long-press hits oldest, readback checks newest -> reminder missed)
    _msg_cur = MSG + " " + tag
    target, wrong = target_wrong()
    tap_any([], [ROOM], tag + "-room"); time.sleep(3); dump(tag + "-room-open")
    r = dump(tag+"-room-ui"); print("ROOM UI", texts(r), flush=True)
    # set_field splice-check fails on Talk message box (51472512653)
    edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
    if edits:
        tap_node(edits[-1]); time.sleep(1); type_value(_msg_cur); dump(tag + "-msg-typed")
    dump(tag + "-before-save-message")
    tap_any(["send"], ["Send"], tag + "-send"); time.sleep(3); dump(tag + "-after-save-message")
    long_press_text(_msg_cur, tag + "-longpress"); time.sleep(2); dump(tag + "-actions")
    tap_any([], ["Remind me later", "Remind", "Reminder"], tag + "-remind")
    time.sleep(2); dump(tag + "-remind-menu")
    tap_any([], ["Custom", "Personalized", "Pick a date", "Choose date"], tag + "-custom")
    time.sleep(2); dump(tag + "-date-picker")
    r = dump(tag+"-date-ui"); print("DATE UI", texts(r), flush=True)
    edits = [n for n in nodes(r) if "EditText" in n.get("class","")]
    if edits:
        try_tap([], ["Switch to calendar input mode"], tag+"-cal-mode"); time.sleep(2)
        r = dump(tag+"-cal-ui"); print("CAL UI", texts(r), flush=True)
        if target.month != datetime.date.today().month:
            try_tap([], ["Next month"], tag+"-next-month"); time.sleep(1.5)
            r = dump(tag+"-cal-next"); print("CAL NEXT", texts(r), flush=True)
        tap_any([], [str(target.day)], tag+"-pick-day"); time.sleep(1.5)
        dump(tag+"-date-typed")
    else:
        if target.month != datetime.date.today().month:
            try_tap([], ["Next month"], tag + "-next-month"); time.sleep(1.5)
        tap_any([], [str(target.day)], tag + "-pick-day"); time.sleep(1.5)
    r = dump(tag + "-before-save-date")
    print("DATE SELECTED", texts(r)[:4], flush=True)
    tap_any([], ["OK", "Done", "Set"], tag + "-date-ok"); time.sleep(2)
    dump(tag + "-time-picker")
    # Material time picker (51306875192: 12:00 AM, typed set_field failed)
    r = dump(tag+"-time-ui"); print("TIME UI", texts(r), flush=True)
    if exact_nodes(r, "PM"):
        try_tap([], ["PM"], tag+"-pm"); time.sleep(1)
    for desc in ["4 o'clock", "45 minutes"]:
        r = dump(tag+"-clock")
        hits = [n for n in nodes(r) if desc in (n.get("content-desc") or "")]
        print("clock", desc, [(n.get("text"), n.get("bounds")) for n in hits], flush=True)
        if hits:
            tap_node(hits[0]); time.sleep(1.5); dump(tag+"-clock-tapped")
    r = dump(tag+"-time-filled"); print("TIME FILLED", texts(r), flush=True)
    dump(tag + "-before-save")
    tap_any([], ["OK", "Done", "Set", "Set reminder", "Confirm"], tag + "-confirm")
    time.sleep(3); dump(tag + "-after-save")
    # confirmation dialog may show wrong date (caveat in bug.md): record, do not retry
    r = dump(tag+"-confirm2-probe"); print("CONFIRM2 UI", texts(r), flush=True)
    if not try_tap([], ["Set reminder", "Set", "Confirm"], tag + "-confirm2"):
        # tap the timestamp row (first Remind me later row)
        hits = [n for n in nodes(r) if (n.get("resource-id") or "").endswith("date_time_picker_timestamp")]
        if hits: tap_node(hits[0]); time.sleep(3)
    time.sleep(3); dump(tag + "-after-save2")
    back(); time.sleep(2); dump(tag + "-list")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    pkg = install_discover(apk, tag, PKG); launch(pkg, tag)
    setup_server_login(tag, APP_URL); time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
