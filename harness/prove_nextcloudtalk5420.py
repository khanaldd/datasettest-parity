#!/usr/bin/env python3
"""nextcloud-talk-5420: deleting space after @bob mention drops mention; buggy sends plain bob, fixed/web mention parameter present (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B.
Arms: MODE=explore one buggy arm; full buggy x3/fixed x3/second-route.
Every step dumps UI+screenshot; before-save/after-save around saves.
Made-up accounts only; tokens in memory, never printed."""
import os, sys, time, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from nc_common import nc_client, ensure_user, enable_app, dav, hrefs, companion_login
PORT, PKG = 12900, "com.nextcloud.talk2"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"

ROOM = "Mention Parity5420"
def seed():
    c = nc_client(PORT, "parityadmin"); ensure_user(c, USER); ensure_user(c, "bob")
    if not enable_app(nc_client(PORT, "parityadmin"), "spreed"):
        raise RuntimeError("seed gate: spreed server app not installed (occ install, record version)")
    cu = nc_client(PORT)
    code, rooms = cu.json("GET", "/ocs/v2.php/apps/spreed/api/v4/room?format=json")
    data = rooms.get("ocs", {}).get("data", []) if isinstance(rooms, dict) else []
    for r in data if isinstance(data, list) else []:
        if isinstance(r, dict) and r.get("displayName") == ROOM:
            print("delete prior room", cu.req("DELETE", f"/ocs/v2.php/apps/spreed/api/v4/room/{r.get('token')}?format=json")[0], flush=True)
    return get()
def get():
    cu = nc_client(PORT)
    code, rooms = cu.json("GET", "/ocs/v2.php/apps/spreed/api/v4/room?format=json")
    data = rooms.get("ocs", {}).get("data", []) if isinstance(rooms, dict) else []
    tok = next((r.get("token") for r in data if isinstance(r, dict) and r.get("displayName") == ROOM), None) if isinstance(data, list) else None
    if not tok: return {"mention_present": False}
    code, msgs = cu.json("GET", f"/ocs/v2.php/apps/spreed/api/v1/chat/{tok}?format=json&lookIntoFuture=0&limit=100")
    rows = msgs.get("ocs", {}).get("data", []) if isinstance(msgs, dict) else []
    out = [{"message": m.get("message"), "messageParameters": m.get("messageParameters")} for m in rows if isinstance(m, dict)]
    print("talk messages", out, flush=True)
    cand = [m for m in out if "timetable" in str(m.get("message"))]
    mp = cand[-1].get("messageParameters") if cand else None
    present = bool(mp) and "bob" in str(mp).lower()
    return {"mention_present": present}
def do_task(tag, second=False):
    r = dump(tag+"-home-probe"); r = dismiss_dialogs(r, tag); print("HOME", texts(r), flush=True)
    if exact_nodes(r, "bob") and any("timetable" in (n.get("text") or "") for n in nodes(r)):
        tap_any([], ["bob"], tag+"-open-bob"); time.sleep(4); dump(tag+"-room-open")
        _r=dump(tag+"-msg-probe"); _e=[n for n in nodes(_r) if "EditText" in n.get("class","")]
        (tap_node(_e[-1]) if _e else None); time.sleep(1); type_value("@"); time.sleep(2); dump(tag+"-mention-suggest")
        tap_any([], ["bob"], tag+"-mention-bob"); time.sleep(1.5); dump(tag+"-mention-inserted")
        adb("shell","input","keyevent","KEYCODE_DEL"); time.sleep(1)
        type_text(" please check the timetable", tag+"-body"); dump(tag+"-before-save")
        tap_any(["send"], ["Send"], tag+"-send"); time.sleep(4); dump(tag+"-after-save")
        return
    if exact_nodes(r, ROOM):
        tap_any([], [ROOM], tag+"-open-room"); time.sleep(4); dump(tag+"-room-open")
        _r=dump(tag+"-msg-probe"); _e=[n for n in nodes(_r) if "EditText" in n.get("class","")]
        (tap_node(_e[-1]) if _e else None); time.sleep(1); type_value("@"); time.sleep(2); dump(tag+"-mention-suggest")
        tap_any([], ["bob"], tag+"-mention-bob"); time.sleep(1.5); dump(tag+"-mention-inserted")
        adb("shell","input","keyevent","KEYCODE_DEL"); time.sleep(1)
        dump(tag+"-after-backspace")
        type_text(" please check the timetable", tag+"-body")
        dump(tag+"-before-save")
        tap_any(["send"], ["Send"], tag+"-send"); time.sleep(4); dump(tag+"-after-save")
        return
    tap_any(["fab","new"], ["New conversation", "Create conversation", "+"], tag+"-new"); time.sleep(2); dump(tag+"-new-menu")
    tap_any([], ["bob", "Create a new conversation"], tag+"-group"); time.sleep(2); dump(tag+"-group-form")
    set_field(["name","title"], ["Conversation name", "Name"], ROOM, tag+"-name")
    set_field(["search","participant"], ["Add participants", "Search", "Participants"], "bob", tag+"-search-bob"); time.sleep(2); dump(tag+"-bob-results")
    tap_any([], ["bob"], tag+"-pick-bob"); time.sleep(1.5); dump(tag+"-bob-picked")
    dump(tag+"-before-save-room")
    tap_any(["create","done"], ["Create", "Done", "Next"], tag+"-create"); time.sleep(4); dump(tag+"-after-save-room")
    set_field(["message","input","edit"], ["Message", "Write a message"], "@", tag+"-at"); time.sleep(2); dump(tag+"-mention-suggest")
    tap_any([], ["bob"], tag+"-mention-bob"); time.sleep(1.5); dump(tag+"-mention-inserted")
    adb("shell","input","keyevent","KEYCODE_DEL"); time.sleep(1)  # BUG STEP: delete trailing space
    dump(tag+"-after-backspace")
    type_text(" please check the timetable", tag+"-body")
    dump(tag+"-before-save")
    tap_any(["send"], ["Send"], tag+"-send"); time.sleep(4); dump(tag+"-after-save")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", str(before)[:900], flush=True)
    pkg = install_discover(apk, tag, PKG)
    launch(pkg, tag)
    setup_server_login(tag, APP_URL)
    time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", str(after)[:900], flush=True)
    return {"tag": tag, "before": before, "after": after}
if __name__ == "__main__":
    run_main(arm)
