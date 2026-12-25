#!/usr/bin/env python3
"""nextcloud-deck-204: moving a card to another stack resets duedate
time 09:30 -> 12:00 UTC server (0:00 local in report) (buggy 0.0.12; fixed 0.0.15 keeps 09:30).

Journey (locked): Files companion SSO login, Deck choose-account,
create card in Stack A via FAB, type title, set due date (picker day
15 + OK), set due time 09:30 (picker + OK), save, then long-press
drag the card to the right screen edge (CrossTabDragAndDrop switches
to Stack B tab) and drop. Second route: create in Stack B, drag to
the left edge into Stack A. Seed (harness only): board + Stack A/B.
Website arm seeds the card via API and drags it in Deck web UI.
Emulator TZ pinned UTC so 12:00 vs 09:30 is deterministic.
Made-up accounts only; no secrets printed."""
import os, sys, time, re
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from nc_common import nc_client, ensure_user, enable_app, companion_login, deck_choose_account, ensure_trusted_and_app
PORT, PKG = 12904, "it.niedermann.nextcloud.deck"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
BOARD, CARD = "Parity Deck 204", "Parity card 204"

def _boards(cu):
    code, data = cu.json("GET", "/index.php/apps/deck/api/v1.0/boards")
    return data if isinstance(data, list) else []

def seed(with_card=False):
    c = nc_client(PORT, "parityadmin"); ensure_user(c, USER)
    if not enable_app(nc_client(PORT, "parityadmin"), "deck"):
        print("SEED GATE: deck server app not enabled", flush=True)
    ensure_trusted_and_app(PORT, "deck")
    cu = nc_client(PORT)
    for b in _boards(cu):
        if isinstance(b, dict) and b.get("title") == BOARD:
            print("delete prior board", b.get("id"),
                  cu.req("DELETE", f"/index.php/apps/deck/api/v1.0/boards/{b.get('id')}")[0], flush=True)
    code, board = cu.json("POST", "/index.php/apps/deck/api/v1.0/boards",
                          {"title": BOARD, "color": "0082c9"})
    bid = board.get("id") if isinstance(board, dict) else None
    print("board", code, bid, flush=True)
    stacks = {}
    if bid:
        for i, title in enumerate(["Stack A", "Stack B"]):
            code, st = cu.json("POST", f"/index.php/apps/deck/api/v1.0/boards/{bid}/stacks",
                               {"title": title, "order": i})
            print("stack", title, code, str(st)[:200], flush=True)
            stacks[title] = st.get("id") if isinstance(st, dict) else None
    if with_card and stacks.get("Stack A"):
        code, card = cu.json("POST", f"/index.php/apps/deck/api/v1.0/boards/{bid}/stacks/{stacks['Stack A']}/cards",
                             {"title": CARD, "type": "plain", "order": 1})
        cid = card.get("id") if isinstance(card, dict) else None
        print("seed card", code, cid, flush=True)
        if cid:
            code, upd = cu.json("PUT", f"/index.php/apps/deck/api/v1.0/boards/{bid}/stacks/{stacks['Stack A']}/cards/{cid}",
                                {"title": CARD, "type": "plain", "order": 1,
                                 "duedate": "2027-01-15T09:30:00+00:00", "owner": USER})
            print("seed duedate", code, str(upd)[:300], flush=True)
    return get()

def get():
    cu = nc_client(PORT); out = []
    for b in _boards(cu):
        # Board delete is soft (deletedAt set, still listed): full
        # 51744965654 read back buggy-1's card for every later arm.
        if not isinstance(b, dict) or b.get("title") != BOARD: continue
        if b.get("deletedAt"): continue
        code, stacks = cu.json("GET", f"/index.php/apps/deck/api/v1.0/boards/{b.get('id')}/stacks")
        for s in stacks if isinstance(stacks, list) else []:
            for card in (s.get("cards") or []) if isinstance(s, dict) else []:
                if card.get("deletedAt"): continue
                out.append({"stack": s.get("title"), "card": card.get("title"),
                            "duedate": card.get("duedate")})
    print("deck cards", out, flush=True)
    cand = [x for x in out if x["card"] == CARD]
    # Soft-deleted boards still list cards; newest board is last.
    due = str(cand[-1]["duedate"]) if cand else ""
    m = re.search(r"T(\d{2}):(\d{2})", due) or re.search(r"(\d{2}):(\d{2})", due)
    return {"duedate_time": f"{m.group(1)}:{m.group(2)}" if m else None,
            "stack": cand[-1]["stack"] if cand else None}

def _poll_get(want_stack=None, tries=8):
    val = get()
    for _ in range(tries):
        if val["stack"] is not None and (want_stack is None or val["stack"] == want_stack):
            break
        time.sleep(4); val = get()
    return val

def _set_time_picker(tag):
    r = dump(tag + "-time-picker"); print("TIME PICKER", texts(r), flush=True)
    toggles = [n for n in nodes(r) if "text input" in (n.get("content-desc") or "").lower()
               or "keyboard" in (n.get("content-desc") or "").lower()
               or (n.get("resource-id") or "").endswith("material_timepicker_mode_button")
               or (n.get("resource-id") or "").endswith("toggle_mode")]
    if toggles:
        tap_node(toggles[0]); time.sleep(1.5)
        r = dump(tag + "-time-text"); print("TIME TEXT", texts(r), flush=True)
    edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
    print("time edits", [(n.get("text"), n.get("resource-id"), n.get("bounds")) for n in edits], flush=True)
    if len(edits) >= 2:
        # 09:30 not 14:30: explore 51736978048 showed buggy edit-save
        # maps 14:30 -> 02:30 UTC and move -> 12:00 (12h HOUR bug), so
        # a morning time keeps right=09:30, wrong=12:00 unambiguous.
        for node, val in [(edits[0], "09"), (edits[1], "30")]:
            tap_node(node); time.sleep(0.8)
            adb("shell", "input", "keyevent", "KEYCODE_CTRL_A")
            type_value(val); time.sleep(0.8)
        dump(tag + "-time-filled")
    else:
        print("TIME PICKER: no text fields, clock/spinner shape in dump above", flush=True)
    dump(tag + "-before-save-due")
    tap_any([], ["OK"], tag + "-time-ok"); time.sleep(2)

def _drag_card(tag, to_right=True):
    r = dump(tag + "-pre-drag"); print("PRE DRAG", texts(r), flush=True)
    hit = exact_nodes(r, CARD)
    if not hit:
        raise RuntimeError(f"card not visible for drag ui={texts(r)}")
    x, y = center(hit[0])
    edge_x = 1070 if to_right else 10
    dump(tag + "-before-save")
    print(f"drag card ({x},{y}) -> ({edge_x},{y + 120})", flush=True)
    adb("shell", "input", "draganddrop", str(x), str(y), str(edge_x), str(y + 120), "6000")
    time.sleep(4); dump(tag + "-after-drag")

def do_task(tag, second=False):
    r = dump(tag + "-board-ready"); print("BOARD READY", texts(r), flush=True)
    if not find(r, rid="fab") and exact_nodes(r, BOARD):
        tap_any([], [BOARD], tag + "-open-board"); time.sleep(3)
        r = dump(tag + "-board-open"); print("BOARD OPEN", texts(r), flush=True)
    src, dst = ("Stack B", "Stack A") if second else ("Stack A", "Stack B")
    if second:
        tap_any([], ["STACK B", "Stack B"], tag + "-tab-b"); time.sleep(2)
    tap_any(["fab"], ["Add card", "New card"], tag + "-fab"); time.sleep(2)
    dump(tag + "-card-form")
    set_field(["title"], ["Title"], CARD, tag + "-card-title")
    hide_kb(); time.sleep(1)
    # Due-on-create was separately broken in this era (#274/#354):
    # explore 51734715743 set 09:30 on create, server duedate stayed
    # null. Create title-only, save, reopen, then set due in edit.
    dump(tag + "-before-save-create")
    tap_any(["action_card_save"], ["Save"], tag + "-save-create"); time.sleep(5)
    r = dump(tag + "-after-create"); print("AFTER CREATE", texts(r), flush=True)
    tap_any([], [CARD], tag + "-open-card"); time.sleep(3)
    r = dump(tag + "-card-edit"); print("CARD EDIT", texts(r), flush=True)
    tap_any(["dueDateDate"], ["Due date"], tag + "-due-date"); time.sleep(2)
    r = dump(tag + "-date-picker"); print("DATE PICKER", texts(r), flush=True)
    try_tap([], ["15"], tag + "-pick-day"); time.sleep(1)
    tap_any([], ["OK"], tag + "-date-ok"); time.sleep(2)
    tap_any(["dueDateTime"], ["Due time"], tag + "-due-time"); time.sleep(2)
    _set_time_picker(tag)
    r = dump(tag + "-form-filled"); print("FORM FILLED", texts(r), flush=True)
    dump(tag + "-before-save-card")
    tap_any(["action_card_save"], ["Save"], tag + "-save-card"); time.sleep(5)
    r = dump(tag + "-after-save-card"); print("AFTER SAVE CARD", texts(r), flush=True)
    pre = _poll_get(want_stack=src)
    print(tag, "pre-move api", pre, flush=True)
    _drag_card(tag, to_right=not second)
    post = _poll_get(want_stack=dst, tries=6)
    print(tag, "post-drag api", post, flush=True)
    if post["stack"] != dst:
        print("drag did not move card; retrying drag once", flush=True)
        try_tap([], ["STACK " + src[-1], src], tag + "-tab-src"); time.sleep(2)
        try:
            _drag_card(tag + "-retry", to_right=not second)
        except RuntimeError as e:
            print("drag retry miss (card may already be in dst)", e, flush=True)
            try_tap([], ["STACK " + dst[-1], dst], tag + "-tab-dst2"); time.sleep(2)
        post = _poll_get(want_stack=dst, tries=6)
        print(tag, "post-retry api", post, flush=True)
    try_tap([], ["STACK " + dst[-1], dst], tag + "-tab-dst"); time.sleep(2)
    dump(tag + "-after-save")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    adb("shell", "setprop", "persist.sys.timezone", "UTC")
    adb("shell", "settings", "put", "global", "time_zone", "UTC")
    print("tz", adb("shell", "getprop", "persist.sys.timezone").stdout, flush=True)
    pkg = install_discover(apk, tag, PKG)
    launch(pkg, tag)
    if not companion_login(tag, PORT):
        raise RuntimeError("companion gate: Nextcloud Files companion missing")
    # Full 51740767061 buggy-2: SSO landed back in Files main UI and
    # deck_choose_account mistook it for past-sign-in. Verify the
    # Deck board is actually showing; relaunch + re-choose if not.
    for attempt in range(3):
        adb("shell", "am", "force-stop", pkg); time.sleep(1)
        launch(pkg, tag + "-deck")
        deck_choose_account(tag, PORT)
        time.sleep(5); r = dump(tag + "-ready")
        t = " ".join((x[0] or "") for x in texts(r))
        print(tag, "ready check", attempt, t[:200], flush=True)
        if BOARD in t or "STACK A" in t:
            break
        print(tag, "not on Deck board, retrying launch", flush=True)
    else:
        raise RuntimeError("deck board never showed after SSO retries")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
