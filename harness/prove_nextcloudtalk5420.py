#!/usr/bin/env python3
"""nextcloud-talk-5420: deleting space after @bob mention drops mention;
buggy sends plain bob, fixed/web keep mention parameter.
Full-action journey (incl. login): server, advance, user, pass, log in,
grant, new conversation, create-new, name, participant search, pick bob,
create, message field/@, pick mention, backspace, space, body, send.
Prior full runs (e.g. 51355392908) were harness failures, not verdicts:
old code tapped 'bob' (1-to-1) instead of 'Create a new conversation',
then tapped the header (suggestion popup is not in uiautomator dump),
and get() returned mention_present=False for a non-existent room.
Made-up accounts only; tokens in memory, never printed."""
import os, sys, time, re
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from nc_common import nc_client, ensure_user, enable_app
PORT, PKG = 12900, "com.nextcloud.talk2"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
ROOM = "Mention Parity5420"

def _rooms(cu):
    code, rooms = cu.json("GET", "/ocs/v2.php/apps/spreed/api/v4/room?format=json")
    data = rooms.get("ocs", {}).get("data", []) if isinstance(rooms, dict) else []
    return data if isinstance(data, list) else []

def seed():
    c = nc_client(PORT, "parityadmin"); ensure_user(c, USER); ensure_user(c, "bob")
    if not enable_app(nc_client(PORT, "parityadmin"), "spreed"):
        # 51718704319: spreed UI 200 but enable_app verify said False.
        code, _ = nc_client(PORT, "parityadmin").req("GET", "/apps/spreed/")
        print("spreed ui fallback code", code, flush=True)
        if code != 200 and not enable_app(nc_client(PORT, "parityadmin"), "spreed"):
            raise RuntimeError("seed gate: spreed server app not installed")
    cu = nc_client(PORT)
    for r in _rooms(cu):
        if isinstance(r, dict) and r.get("canDeleteConversation"):
            print("delete prior room", r.get("displayName"),
                  cu.req("DELETE", f"/ocs/v2.php/apps/spreed/api/v4/room/{r.get('token')}?format=json")[0],
                  flush=True)
    return get()

def get(require=False):
    cu = nc_client(PORT)
    cand = []
    for r in _rooms(cu):
        if not isinstance(r, dict) or not r.get("token"):
            continue
        code, msgs = cu.json("GET", f"/ocs/v2.php/apps/spreed/api/v1/chat/{r['token']}?format=json&lookIntoFuture=0&limit=100")
        rows = msgs.get("ocs", {}).get("data", []) if isinstance(msgs, dict) else []
        for m in rows if isinstance(rows, list) else []:
            if isinstance(m, dict) and "timetable" in str(m.get("message")):
                cand.append((m.get("id") or 0, r.get("displayName"),
                             m.get("message"), m.get("messageParameters")))
    cand.sort(key=lambda x: x[0])
    print("talk timetable messages", cand, flush=True)
    if not cand:
        if require:
            raise RuntimeError("harness gate: no timetable message stored on server")
        return {"mention_present": False}
    mp = cand[-1][3]
    return {"mention_present": bool(mp) and "bob" in str(mp).lower()}

def _edit_text(r):
    vals = [(n.get("text") or "") for n in nodes(r) if "EditText" in n.get("class", "")]
    print("EDITTEXTS", vals, flush=True)
    return vals

def _mention_and_send(tag, second=False):
    # Tap message input, type @ (real keyevent path via adb text).
    r = dump(tag + "-room-open"); print("ROOM UI", texts(r), flush=True)
    edits = [n for n in nodes(r) if "messageInput" in (n.get("resource-id") or "")]
    if not edits:
        raise RuntimeError(f"harness gate: no messageInput ui={texts(r)}")
    tap_node(edits[-1]); time.sleep(1)
    type_value("@"); time.sleep(3)
    r = dump(tag + "-mention-suggest"); print("SUGGEST UI", texts(r), flush=True)
    _edit_text(r)
    # Suggestion popup visible in screenshot but absent from uiautomator
    # hierarchy. Group: bob/parity/group rows (51717088863 screenshot);
    # 1-to-1: bob/parity. Bob is top row, ~207px/row above input.
    edits = [n for n in nodes(r) if "messageInput" in (n.get("resource-id") or "")]
    top = 1370
    if edits:
        m = re.match(r"\[(\d+),(\d+)\]", edits[-1].get("bounds") or "")
        if m: top = int(m.group(2))
    rows = 2 if second else 3
    x, y = 400, top - 105 - (rows - 1) * 207
    print("tap mention suggestion bob at", x, y, "input_top", top, flush=True)
    adb("shell", "input", "tap", str(x), str(y)); time.sleep(2)
    r = dump(tag + "-mention-inserted"); print("INSERTED UI", texts(r), flush=True)
    vals = _edit_text(r)
    if not any("bob" in v.lower() for v in vals):
        raise RuntimeError(f"harness gate: mention not inserted vals={vals} ui={texts(r)}")
    adb("shell", "input", "keyevent", "KEYCODE_DEL"); time.sleep(1)  # BUG STEP
    r = dump(tag + "-after-backspace"); _edit_text(r)
    adb("shell", "input", "keyevent", "KEYCODE_SPACE"); time.sleep(0.5)
    type_value("please check the timetable"); time.sleep(1)
    r = dump(tag + "-before-save"); print("BEFORE SAVE UI", texts(r), flush=True)
    vals = _edit_text(r)
    if not any("timetable" in v for v in vals):
        raise RuntimeError(f"harness gate: body not typed vals={vals}")
    tap_any(["messageSendButton"], ["Send message"], tag + "-send")
    time.sleep(4); dump(tag + "-after-save")

def do_task(tag, second=False):
    r = dump(tag + "-home-probe"); r = dismiss_dialogs(r, tag)
    print("HOME", texts(r), flush=True)
    tap_any([], ["New conversation"], tag + "-new"); time.sleep(2)
    r = dump(tag + "-new-menu"); print("NEW MENU", texts(r), flush=True)
    if second:
        # Second sensible route: 1-to-1 conversation with bob.
        tap_any([], ["bob"], tag + "-direct-bob"); time.sleep(3)
        dump(tag + "-direct-room")
        _mention_and_send(tag, second=True)
        return
    tap_any([], ["Create a new conversation"], tag + "-create-new")
    time.sleep(2)
    r = dump(tag + "-group-form"); print("GROUP FORM", texts(r), flush=True)
    set_field(["name", "title"], ["Conversation name", "Name"], ROOM, tag + "-name")
    time.sleep(1)
    r = dump(tag + "-after-name"); print("AFTER NAME", texts(r), flush=True)
    # Participants: tap "Add participants" row -> picker (explore
    # 51715330195: typing into nearest EditText hit description field).
    hide_kb(); time.sleep(1)
    tap_any([], ["Add participants"], tag + "-add-participants"); time.sleep(2)
    r = dump(tag + "-picker"); print("PICKER", texts(r), flush=True)
    if not [n for n in exact_nodes(r, "bob") if "EditText" not in n.get("class", "")]:
        set_field(["search"], ["Search", "Search participants"], "bob", tag + "-search-bob")
        time.sleep(2)
        r = dump(tag + "-bob-results"); print("BOB RESULTS", texts(r), flush=True)
    hits = [n for n in exact_nodes(r, "bob") if "EditText" not in n.get("class", "")]
    if not hits:
        raise RuntimeError(f"harness gate: bob participant not listed ui={texts(r)}")
    tap_node(hits[-1]); time.sleep(2)
    r = dump(tag + "-bob-picked"); print("BOB PICKED", texts(r), flush=True)
    # Picker may need Done/OK, or back returns to form with bob added.
    if exact_nodes(r, "Create conversation"):
        pass
    elif exact_nodes(r, "Done") or exact_nodes(r, "OK") or exact_nodes(r, "Add"):
        tap_any([], ["Done", "OK", "Add"], tag + "-picker-done"); time.sleep(2)
    else:
        back(); time.sleep(2)
    r = dump(tag + "-form-filled"); print("FORM FILLED", texts(r), flush=True)
    dump(tag + "-before-save-room")
    tap_any([], ["Create conversation", "Create", "Done"], tag + "-create")
    time.sleep(4)
    r = dump(tag + "-after-save-room"); print("AFTER CREATE", texts(r), flush=True)
    if exact_nodes(r, "Conversation name"):
        raise RuntimeError(f"harness gate: still on creation form ui={texts(r)}")
    if exact_nodes(r, ROOM) and not [n for n in nodes(r) if "messageInput" in (n.get("resource-id") or "")]:
        tap_any([], [ROOM], tag + "-open-room"); time.sleep(3)
    _mention_and_send(tag)

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    pkg = install_discover(apk, tag, PKG)
    launch(pkg, tag)
    try:
        setup_server_login(tag, APP_URL)
    except Exception as e:
        print("setup retry after", e, flush=True)
        adb("shell", "pm", "clear", pkg)
        adb("shell", "pm", "clear", "com.android.chrome")
        time.sleep(1); launch(pkg, tag + "-relaunch")
        setup_server_login(tag + "-retry", APP_URL)
    time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(require=True); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
