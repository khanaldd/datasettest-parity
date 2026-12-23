#!/usr/bin/env python3
"""nextcloud-deck-1887 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier A 14.
Bug: editing coloured card clears color FF5733 -> null. Right: FF5733 kept.
Seed via Deck REST (board Parity/stack To do/label Parity/card colour FF5733),
reset by deleting Parity boards and recreating. Check GET card via stacks API.
Companion: Nextcloud Files SSO (COMPANION_APK)."""
import os, sys, time, datetime
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from nc_common import nc_client, enable_app, companion_login, deck_choose_account, find_id, find_card

PORT, PKG = 12400, "it.niedermann.nextcloud.deck"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
API = "/index.php/apps/deck/api/v1.0"
_ids = {}

def seed():
    c = nc_client(PORT); enable_app(c, "deck")
    code, boards = c.json("GET", API + "/boards")
    if isinstance(boards, list):
        for b in boards:
            if isinstance(b, dict) and b.get("title") == "Parity":
                print("delete board", b.get("id"),
                      c.req("DELETE", f"{API}/boards/{b['id']}")[0], flush=True)
    code, board = c.json("POST", API + "/boards",
                         {"title": "Parity", "color": "FF5733"})
    bid = find_id(board, "Parity") or (board.get("id") if isinstance(board, dict) else None)
    code, stack = c.json("POST", f"{API}/boards/{bid}/stacks", {"title": "To do", "order": 1})
    sid = stack.get("id") if isinstance(stack, dict) else find_id(stack, "To do")
    c.json("POST", f"{API}/boards/{bid}/labels",
           {"title": "Parity", "color": "FF5733"})
    code, card = c.json("POST", f"{API}/boards/{bid}/stacks/{sid}/cards",
                        {"title": "Parity colour card", "type": "plain",
                         "order": 1, "description": "Seeded card",
                         "color": "FF5733"})
    cid = card.get("id") if isinstance(card, dict) else None
    if cid and isinstance(card, dict) and card.get("color") != "FF5733":
        c.json("PUT", f"{API}/boards/{bid}/stacks/{sid}/cards/{cid}",
               {**card, "color": "FF5733"})
    _ids.update(board=bid, stack=sid, card=cid)
    print("seed ids", _ids, flush=True)
    return get()

def get():
    c = nc_client(PORT)
    code, boards = c.json("GET", API + "/boards")
    bid = _ids.get("board") or find_id(boards, "Parity")
    code, stacks = c.json("GET", f"{API}/boards/{bid}/stacks")
    for title in ("Parity colour card updated", "Parity colour card"):
        card = find_card(stacks, title)
        if card:
            print("card raw", card, flush=True)
            col = card.get("color")
            return {"color": col.upper() if isinstance(col, str) else col}
    print("card not found in stacks payload", str(stacks)[:1500], flush=True)
    return {"color": None}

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
        if exact_nodes(r, "Parity colour card") or exact_nodes(r, "Parity"):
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
    if not exact_nodes(r, "Parity colour card"):
        tap_any([], ["Parity"], tag + "-board"); time.sleep(4)
        r = dump(tag+"-board-open"); print("BOARD OPEN", texts(r), flush=True)
        if exact_nodes(r, "Enter search term"):
            back(); time.sleep(2)
    tap_any([], ["Parity colour card"], tag + "-card"); time.sleep(3); dump(tag + "-card-open")
    if not second:
        tap_any(["title"], ["Parity colour card"], tag + "-title-open"); time.sleep(1.5)
        set_field(["title"], ["Title"], "Parity colour card updated", tag + "-title")
    hide_kb(); swipe("up", tag+"-scroll-desc"); time.sleep(2)
    tap_any(["description"], ["Seeded card", "Description", "Updated from Parity journey"], tag + "-desc-open")
    time.sleep(1.5); dump(tag + "-desc-form")
    set_field(["description", "edit"], ["Description"],
              "Updated from Parity journey", tag + "-desc")
    dump(tag + "-before-save-desc")
    # 51435861421: Save exits card to board; due/labels rows live on the
    # same card screen, so set them BEFORE the single Save (buggy-1 color
    # already cleared by that save: after {color: None}).
    if not second:
        due = (datetime.date.today().replace(day=28) + datetime.timedelta(days=4)).replace(day=15)
        print("due target 15th next month", due, flush=True)
        if try_tap([], ["Due date", "Set due date", "Due"], tag + "-due-open"):
            time.sleep(2); dump(tag + "-due-picker")
            try_tap(["mdtp_next_month_arrow", "next"], ["Next Month", "Next month"],
                    tag + "-due-next")
            time.sleep(1.5); dump(tag + "-due-picker2")
            if not try_tap([], [due.strftime("%d %B %Y").lstrip("0")],
                           tag + "-due-15"):
                try_tap([], ["15"], tag + "-due-15b")
            dump(tag + "-before-save-due")
            tap_any([], ["OK", "Done", "Set"], tag + "-due-ok")
            time.sleep(2); dump(tag + "-after-save-due")
        if try_tap(["labels"], ["Select Tags", "Labels", "Add label"], tag + "-labels-open"):
            time.sleep(2); dump(tag + "-labels")
            try_tap([], ["Parity"], tag + "-label-parity")
            dump(tag + "-before-save-labels"); back(); time.sleep(1.5)
            dump(tag + "-after-save-labels")
    dump(tag + "-before-save")
    tap_any(["action_card_save", "save", "done"], ["Save", "Done", "OK"],
            tag + "-save")
    time.sleep(5); dump(tag + "-after-save")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    if str(before.get("color")).upper() != "FF5733":
        raise RuntimeError(f"seed gate: color not FF5733 before run: {before}")
    for _try in range(3):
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
