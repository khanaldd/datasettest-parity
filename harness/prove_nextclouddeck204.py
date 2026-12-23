#!/usr/bin/env python3
"""nextcloud-deck-204: moving card to another stack resets duedate time 14:30->00:00 UTC (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B.
Arms: MODE=explore one buggy arm; full buggy x3/fixed x3/second-route.
Every step dumps UI+screenshot; before-save/after-save around saves.
Made-up accounts only; tokens in memory, never printed."""
import os, sys, time, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from nc_common import nc_client, ensure_user, enable_app, dav, hrefs, companion_login, deck_choose_account, ensure_trusted_and_app
PORT, PKG = 12904, "it.niedermann.nextcloud.deck"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"

BOARD = "Parity Deck 204"
def _boards(cu):
    code, data = cu.json("GET", "/index.php/apps/deck/api/v1.0/boards")
    return data if isinstance(data, list) else []
def seed():
    c = nc_client(PORT, "parityadmin"); ensure_user(c, USER)
    if not enable_app(nc_client(PORT, "parityadmin"), "deck"):
        print("SEED GATE: install Deck server 0.6.4 tarball + occ enable; TZ=UTC emulator", flush=True)
    ensure_trusted_and_app(PORT, "deck")
    cu = nc_client(PORT)
    for b in _boards(cu):
        if isinstance(b, dict) and b.get("title") == BOARD:
            print("delete prior board", b.get("id"), cu.req("DELETE", f"/index.php/apps/deck/api/v1.0/boards/{b.get('id')}")[0], flush=True)
    code, board = cu.json("POST", "/index.php/apps/deck/api/v1.0/boards", {"title": BOARD, "color": "0082c9"})
    bid = board.get("id") if isinstance(board, dict) else None
    print("board", code, bid, flush=True)
    stacks = {}
    if bid:
        for title in ["Stack A", "Stack B"]:
            code, st = cu.json("POST", f"/index.php/apps/deck/api/v1.0/boards/{bid}/stacks", {"title": title, "order": 1})
            print("stack", title, code, str(st)[:300], flush=True)
            stacks[title] = st.get("id") if isinstance(st, dict) else None
    if stacks.get("Stack A"):
        # Seed card with duedate 14:30 UTC via API; app task is only the
        # move to Stack B (bug step), no date-picker fragility.
        for due in ("2027-01-15T14:30:00+00:00", "2027-01-15 14:30:00"):
            code, card = cu.json("POST", f"/index.php/apps/deck/api/v1.0/boards/{bid}/stacks/{stacks['Stack A']}/cards",
                                 {"title": "Parity card 204", "type": "plain", "order": 1, "duedate": due})
            print("seed card", due, code, str(card)[:500], flush=True)
            if isinstance(card, dict) and card.get("id"):
                cid = card["id"]
                for due2 in (due, "2027-01-15T14:30:00.000Z", 1799994600):
                    code2, upd = cu.json("PUT", f"/index.php/apps/deck/api/v1.0/boards/{bid}/stacks/{stacks['Stack A']}/cards/{cid}",
                                         {"title": "Parity card 204", "type": "plain", "order": 1, "duedate": due2, "owner": USER})
                    print("seed card duedate update", due2, code2, str(upd)[:400], flush=True)
                    if isinstance(upd, dict) and upd.get("duedate"): break
                break
    return get()
def get():
    cu = nc_client(PORT); out = []
    for b in _boards(cu):
        if not isinstance(b, dict) or b.get("title") != BOARD: continue
        code, stacks = cu.json("GET", f"/index.php/apps/deck/api/v1.0/boards/{b.get('id')}/stacks")
        for s in stacks if isinstance(stacks, list) else []:
            for card in (s.get("cards") or []) if isinstance(s, dict) else []:
                out.append({"stack": s.get("title"), "card": card.get("title"), "duedate": card.get("duedate")})
    print("deck cards", out, flush=True)
    cand = [x for x in out if x["card"] == "Parity card 204"]
    due = str(cand[0]["duedate"]) if cand else ""
    m = re.search(r"(\d{2}):(\d{2})", due)
    return {"duedate_time": f"{m.group(1)}:{m.group(2)}" if m else None,
            "stack": cand[0]["stack"] if cand else None}
def do_task(tag, second=False):
    tap_any([], [BOARD], tag+"-board"); time.sleep(3); dump(tag+"-board-open")
    r = dump(tag+"-board-probe")
    if exact_nodes(r, "Parity card 204"):
        r = dump(tag+"-card-probe")
        menus = [n for n in nodes(r) if (n.get("resource-id") or "").endswith("card_menu")]
        if menus: tap_node(menus[0]); time.sleep(2)
        else: long_press_text("Parity card 204", tag+"-card-lp"); time.sleep(1.5)
        r = dump(tag+"-card-menu"); print("CARD MENU", texts(r), flush=True)
        back(); time.sleep(1)
        tap_any([], ["Parity card 204"], tag+"-open-card2"); time.sleep(3)
        r = dump(tag+"-card-detail2"); print("CARD DETAIL", texts(r), flush=True)
        try_tap([], ["More options"], tag+"-detail-more"); time.sleep(2)
        r = dump(tag+"-detail-menu"); print("DETAIL MENU", texts(r), flush=True)
        if try_tap([], ["Move card", "Move", "Move to stack", "Move to another stack", "Move to"], tag+"-move"):
            time.sleep(2); dump(tag+"-move-dialog"); dump(tag+"-before-save")
            tap_any([], ["Stack B"], tag+"-pick-stack-b"); time.sleep(4); dump(tag+"-after-save")
            return
        # drag fallback: long-press then swipe right to Stack B column
        dump(tag+"-before-save")
        adb("shell","input","swipe","300","1200","850","1200","800"); time.sleep(4); dump(tag+"-after-save")
        return
    tap_any(["add","fab"], ["Add card", "New card", "+"], tag+"-add-card"); time.sleep(2); dump(tag+"-card-form")
    set_field(["title"], ["Card title", "Title"], "Parity card 204", tag+"-card-title")
    dump(tag+"-before-save-card")
    tap_any(["save","done"], ["Save", "Create", "Done", "Add"], tag+"-save-card"); time.sleep(3); dump(tag+"-after-save-card")
    tap_any([], ["Parity card 204"], tag+"-open-card"); time.sleep(2); dump(tag+"-card-detail")
    tap_any(["due","date"], ["Due date", "Set due date", "Date"], tag+"-due"); time.sleep(2); dump(tag+"-date-picker")
    try_tap([], ["15"], tag+"-pick-day"); time.sleep(1.5); dump(tag+"-time-picker")
    # time picker shape explore-lock: try text fields then OK (target 14:30 UTC)
    for lab, val in [("Hour", "14"), ("Minute", "30")]:
        try: set_field([], [lab], val, tag+"-"+lab.lower())
        except Exception as e: print("time field miss", lab, e, flush=True)
    dump(tag+"-before-save-due")
    tap_any([], ["OK", "Done", "Set", "Save"], tag+"-due-ok"); time.sleep(3); dump(tag+"-after-save-due")
    back(); time.sleep(2); dump(tag+"-board-again")
    long_press_text("Parity card 204", tag+"-card-lp"); time.sleep(1.5); dump(tag+"-card-menu")
    tap_any([], ["Move card", "Move", "Move to stack"], tag+"-move"); time.sleep(2); dump(tag+"-move-dialog")
    dump(tag+"-before-save")
    tap_any([], ["Stack B"], tag+"-pick-stack-b"); time.sleep(4); dump(tag+"-after-save")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", str(before)[:900], flush=True)
    pkg = install_discover(apk, tag, PKG)
    launch(pkg, tag)
    if not companion_login(tag, PORT):
        raise RuntimeError("companion gate: Nextcloud Files companion missing (51294277416 Files-not-installed dialog); pin companion_apk in case.json and push workflow+harness+cases together")
    adb("shell","am","force-stop",pkg); time.sleep(1)
    launch(pkg, tag+"-deck")
    deck_choose_account(tag, PORT)
    time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", str(after)[:900], flush=True)
    return {"tag": tag, "before": before, "after": after}
if __name__ == "__main__":
    run_main(arm)
