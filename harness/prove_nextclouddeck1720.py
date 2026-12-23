#!/usr/bin/env python3
"""nextcloud-deck-1720 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier A 15.
Bug: view-mode checkbox ticks not persisted to markdown. Right: - [x] milk/eggs.
FLAG: fixed APK URL vc1025005 vs stated 1.24.5 (see case.json). Companion SSO."""
import os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from nc_common import nc_client, enable_app, companion_login, deck_choose_account, find_id, find_card

PORT, PKG = 12402, "it.niedermann.nextcloud.deck"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
API = "/index.php/apps/deck/api/v1.0"
DESC = "- [ ] Buy milk\n- [ ] Buy eggs\n- [ ] Buy bread"
_ids = {}

def seed():
    c = nc_client(PORT)
    if not enable_app(c, "deck"):
        raise RuntimeError("seed gate: deck server app not installed/enabled")
    code, boards = c.json("GET", API + "/boards")
    if isinstance(boards, list):
        for b in boards:
            if isinstance(b, dict) and b.get("title") == "Parity Board 1720":
                print("delete board", c.req("DELETE", f"{API}/boards/{b['id']}")[0], flush=True)
    code, board = c.json("POST", API + "/boards",
                         {"title": "Parity Board 1720", "color": "FF5733"})
    bid = board.get("id") if isinstance(board, dict) else find_id(board, "Parity Board 1720")
    if not bid:
        raise RuntimeError(f"seed gate: board create failed code={code} board={str(board)[:500]}")
    code, stack = c.json("POST", f"{API}/boards/{bid}/stacks", {"title": "To do", "order": 1})
    sid = stack.get("id") if isinstance(stack, dict) else None
    if not sid:
        raise RuntimeError(f"seed gate: stack create failed code={code} stack={str(stack)[:500]}")
    c.json("POST", f"{API}/boards/{bid}/labels", {"title": "parity", "color": "FF5733"})
    code, card = c.json("POST", f"{API}/boards/{bid}/stacks/{sid}/cards",
                        {"title": "Parity Card 1720", "type": "plain",
                         "order": 1, "description": DESC})
    cid = card.get("id") if isinstance(card, dict) else None
    if not cid:
        raise RuntimeError(f"seed gate: card create failed code={code} card={str(card)[:500]}")
    # Deck card-create may ignore description; set it explicitly and
    # verify the unchecked checklist is really stored before any arm.
    if not (isinstance(card, dict) and "- [ ] Buy milk" in (card.get("description") or "")):
        code, upd = c.json("PUT", f"{API}/boards/{bid}/stacks/{sid}/cards/{cid}",
                           {"title": "Parity Card 1720", "type": "plain",
                            "order": 1, "description": DESC,
                            "owner": USER})
        print("card description update", code, str(upd)[:400], flush=True)
    _ids.update(board=bid, stack=sid, card=cid)
    print("seed ids", _ids, flush=True)
    return get()

def get():
    c = nc_client(PORT)
    code, boards = c.json("GET", API + "/boards")
    bid = _ids.get("board") or find_id(boards, "Parity Board 1720")
    code, stacks = c.json("GET", f"{API}/boards/{bid}/stacks")
    card = find_card(stacks, "Parity Card 1720")
    if not card:
        print("card not found", str(stacks)[:1500], flush=True)
        return {"description": None}
    print("card raw", card.get("description"), card.get("duedate"),
          [l.get("title") for l in card.get("labels", []) if isinstance(l, dict)], flush=True)
    return {"description": card.get("description")}

def do_task(tag, second=False):
    r = dump(tag+"-drawer-probe")
    acct = [n for n in nodes(r) if (n.get("resource-id") or "").endswith("accountName")]
    if acct:
        tap_node(acct[0]); time.sleep(5); dump(tag+"-drawer-closed")
    elif exact_nodes(r, "Manage accounts"):
        back(); time.sleep(3); dump(tag+"-drawer-closed")
    # 51449189560 fixed-1: empty board screen, sync lag; wait for board/card
    for _w in range(36):
        r = dump(tag+"-board-probe"); print("BOARD PROBE", _w, texts(r), flush=True)
        if exact_nodes(r, "Parity Card 1720") or exact_nodes(r, "Parity Board 1720"):
            break
        if exact_nodes(r, "Manage accounts"):
            back(); time.sleep(3); continue
        if _w in (8, 20):
            swipe("down", tag+"-board-refresh")
        if _w == 14:
            try_tap([], ["Open navigation drawer"], tag+"-drawer-open")
            time.sleep(3); dump(tag+"-drawer-list")
        time.sleep(5)
    if exact_nodes(r, "Enter search term"):
        back(); time.sleep(2); r = dump(tag+"-board-probe2")
    if not exact_nodes(r, "Parity Card 1720"):
        tap_any([], ["Parity Board 1720"], tag + "-board"); time.sleep(4)
        r = dump(tag+"-board-open2"); print("BOARD OPEN", texts(r), flush=True)
        if exact_nodes(r, "Enter search term"):
            back(); time.sleep(2)
    tap_any([], ["Parity Card 1720"], tag + "-card"); time.sleep(3); dump(tag + "-card-open")
    hide_kb(); time.sleep(1)
    swipe("up", tag+"-scroll-desc"); time.sleep(2)
    # 51435867866: description opens in EDIT mode (raw markdown, eye icon
    # descriptionToggle). Tap eye -> view/preview mode with real checkboxes
    # (bug is view-mode tick not persisted).
    try_tap(["descriptionToggle"], ["Edit description", "Preview"], tag + "-desc-preview")
    time.sleep(2)
    r = dump(tag + "-checklist"); print("CHECKLIST", texts(r), flush=True)
    order = ["Buy eggs", "Buy milk"] if second else ["Buy milk", "Buy eggs"]
    for item in order:  # BUG STEP: view-mode tick (checkbox left of text)
        r = dump(tag+"-tick-probe")
        hits = [n for n in nodes(r) if item in (n.get("text") or "")]
        print("tick", item, [(n.get("text"), n.get("bounds"), n.get("class")) for n in hits], flush=True)
        if hits:
            import re as _re
            m = _re.findall(r"\d+", hits[0].get("bounds") or "")
            if len(m) == 4:
                x1, y1, x2, y2 = map(int, m)
                if "- [" in (hits[0].get("text") or ""):
                    line = {"Buy milk": 0, "Buy eggs": 1, "Buy bread": 2}[item]
                    ly = y1 + (y2 - y1) * (2 * line + 1) // 6
                else:
                    ly = (y1 + y2) // 2
                adb("shell","input","tap","130",str(ly))
            else:
                tap_node(hits[0])
        else:
            tap_any([], [item], tag + "-tick-" + item.split()[-1])
        time.sleep(2); dump(tag + "-ticked-" + item.split()[-1])
    if try_tap([], ["Due date", "Set due date", "Due"], tag + "-due-open"):
        time.sleep(2); dump(tag + "-due-picker")
        # picker opens current month (Dec 2026); target 2027-01-15
        import datetime as _dt
        _today = _dt.date.today()
        _months = (2027 - _today.year) * 12 + (1 - _today.month)
        for _i in range(max(0, _months)):
            try_tap(["mdtp_next_month_arrow"], ["Next Month"], tag + "-due-next")
            time.sleep(1.5)
        dump(tag + "-due-picker2")
        if not try_tap([], ["15 January 2027"], tag + "-due-15"):
            try_tap([], ["15"], tag + "-due-15b")
        dump(tag + "-before-save-due")
        try_tap([], ["OK", "Done", "Set"], tag + "-due-ok"); time.sleep(2)
        dump(tag + "-after-save-due")
    if try_tap(["labels"], ["Select Tags", "Labels", "Add label"], tag + "-labels-open"):
        time.sleep(2); dump(tag + "-labels"); try_tap([], ["parity"], tag + "-label")
        dump(tag + "-before-save-labels"); back(); time.sleep(1.5)
        dump(tag + "-after-save-labels")
    dump(tag + "-before-save")
    if not try_tap(["save", "done"], ["Save", "Done"], tag + "-save"):
        back()
    time.sleep(5); dump(tag + "-after-save")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    if not before.get("description") or "- [ ] Buy milk" not in before["description"]:
        raise RuntimeError(f"seed gate: checklist not seeded unchecked: {before}")
    for _try in range(3):  # companion web-login flake (51435867866 buggy-2)
        try:
            companion_login(tag, PORT); break
        except Exception as e:
            print("companion_login retry", _try, e, flush=True)
            if _try == 2: raise
    pkg = install_discover(apk, tag, PKG); launch(pkg, tag)
    deck_choose_account(tag, PORT)  # round5: Choose account SSO first
    time.sleep(4); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(5)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
