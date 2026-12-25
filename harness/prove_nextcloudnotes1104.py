#!/usr/bin/env python3
"""nextcloud-notes-1104: dash in note title stripped on save (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B.
Arms: MODE=explore one buggy arm; full buggy x3/fixed x3/second-route.
Every step dumps UI+screenshot; before-save/after-save around saves.
Made-up accounts only; tokens in memory, never printed."""
import os, sys, time, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from nc_common import nc_client, ensure_user, enable_app, dav, hrefs, companion_login, ensure_trusted_and_app
PORT, PKG = 12903, "it.niedermann.owncloud.notes"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"

TITLE = '2021-03-24 - Example note title'
def seed(second=False):
    c = nc_client(PORT, "parityadmin"); ensure_user(c, USER)
    if not enable_app(nc_client(PORT, "parityadmin"), "notes"):
        print("SEED GATE: install Notes server Notes 3.6.4 via occ, occ app:list verify, abort if different", flush=True)
    ensure_trusted_and_app(PORT, "notes")
    cu = nc_client(PORT)
    code, notes = cu.json("GET", "/index.php/apps/notes/api/v1/notes")
    for n in notes if isinstance(notes, list) else []:
        if isinstance(n, dict) and ("Example note" in str(n.get("title")) or "Test" in str(n.get("title"))):
            print("delete prior note", n.get("id"), cu.req("DELETE", f"/index.php/apps/notes/api/v1/notes/{n.get('id')}")[0], flush=True)
    if second:
        code, out = cu.json("POST", "/index.php/apps/notes/api/v1/notes",
                            {"title": TITLE, "content": TITLE + "\nParity seed body."})
        print("seed existing note", code, str(out)[:300], flush=True)
        time.sleep(2)
    return get()
def get():
    ensure_trusted_and_app(PORT, "notes")
    cu = nc_client(PORT)
    code, notes = cu.json("GET", "/index.php/apps/notes/api/v1/notes")
    rows = [{"id": n.get("id"), "title": n.get("title"), "content": str(n.get("content"))[:120]} for n in notes if isinstance(n, dict)] if isinstance(notes, list) else []
    code2, txt = dav(cu, "PROPFIND", f"/remote.php/dav/files/{USER}/Notes/", b"<?xml version=\"1.0\"?><d:propfind xmlns:d=\"DAV:\"><d:prop><d:getetag/></d:prop></d:propfind>", depth=1)
    print("notes", rows, "dav", code2, hrefs(txt), flush=True)
    cand = [r for r in rows if "Example note" in str(r.get("title"))]
    return {"title": cand[0]["title"] if cand else None}
def do_task(tag, second=False):
    if second:
        # Second route (report): existing note with correct dash title
        # seeded via API in seed(second=True); open it, edit body, back
        # to save -> dash stripped from filename/title.
        for _i in range(6):
            r = dump(tag+"-pre-task")
            if exact_nodes(r, "Allow"):
                adb("shell","input","tap","922","1340"); time.sleep(4); continue
            break
        time.sleep(3); dump(tag+"-list")
        tap_any([], [TITLE, "Example note"], tag+"-open-note"); time.sleep(3)
        dump(tag+"-editor")
        tap_any(["editContent"], [], tag+"-body-tap")
        type_text("\nEdited body.", tag+"-body")
        dump(tag+"-before-save")
        hide_kb(); time.sleep(1); back(); time.sleep(4); dump(tag+"-after-save")
        swipe("down", tag+"-refresh"); time.sleep(6); dump(tag+"-synced")
        return
    for _i in range(6):
        r = dump(tag+"-pre-task")
        if exact_nodes(r, "Allow"):
            adb("shell","input","tap","922","1340"); time.sleep(4); continue
        break
    try_tap([], [USER, "parity", "Account"], tag+"-account"); time.sleep(3); dump(tag+"-list")
    tap_any(["fab","new","create"], ["New note", "Create note", "+"], tag+"-new"); time.sleep(2); dump(tag+"-editor")
    set_field(["title","content","edit"], ["Title", "Note"], TITLE, tag+"-title")
    try_tap([], ["Parity seed body."[:0] or "Body"], tag+"-body-tap")
    type_text("\nParity seed body.", tag+"-body")
    dump(tag+"-before-save")
    for _bi in range(3):  # fixed: back hides kb, header New note/Edit
        back(); time.sleep(3)
        r = dump(tag+f"-after-back{_bi}")
        if not (exact_nodes(r, "Edit") or exact_nodes(r, "New note")):
            break
    dump(tag+"-after-save")  # save on back: bug step
    swipe("down", tag+"-refresh"); time.sleep(4); dump(tag+"-synced")

def arm(apk, tag, second=False):
    before = seed(second=second); print(tag, "before", str(before)[:900], flush=True)
    pkg = install_discover(apk, tag, PKG)
    launch(pkg, tag)
    if not companion_login(tag, PORT):
        raise RuntimeError("companion gate: Nextcloud Files companion missing (51294285431 Files-not-installed dialog); pin companion_apk in case.json and push workflow+harness+cases together")
    adb("shell","am","force-stop",pkg); time.sleep(1)
    launch(pkg, tag+"-notes")
    for step in range(16):
        r = dump(f"{tag}-choose{step}"); r = dismiss_dialogs(r, tag)
        print("NOTES CHOOSE", step, texts(r), flush=True)
        # Allow/OK BEFORE Files-foreground relaunch: the Allow dialog is
        # a com.nextcloud.client screen, so relaunch-first looped forever
        # (1104 full 51379859859 fixed arms never got past Allow).
        if exact_nodes(r, "Allow"):
            adb("shell","input","tap","922","1340"); time.sleep(4); continue
        if exact_nodes(r, "CHOOSE ACCOUNT") or exact_nodes(r, "Choose account"):
            try_tap([], ["CHOOSE ACCOUNT", "Choose account"], tag+"-choose"); time.sleep(3); continue
        if any("com.nextcloud.client" in (n.get("resource-id") or "") for n in nodes(r)):
            print("notes: Files foreground, relaunch Notes", flush=True)
            launch(pkg, tag+"-notes-relaunch"); time.sleep(4); continue
        if exact_nodes(r, "OK") and any("@" in (n.get("text") or "") for n in nodes(r)):
            for n in nodes(r):
                if "@" in (n.get("text") or ""):
                    tap_node(n); time.sleep(1); break
            try_tap([], ["OK"], tag+"-choose-ok"); time.sleep(4); continue
        picked = False
        if not any("owncloud.notes" in (n.get("resource-id") or "") for n in nodes(r)):
            break
        for lab in (USER, "parity", "10.0.2.2"):
            hit = [n for n in nodes(r) if lab.lower() in ((n.get("text") or "")+" "+(n.get("content-desc") or "")).lower() and "choose" not in (n.get("text") or "").lower() and "welcome" not in (n.get("text") or "").lower()]
            if hit: tap_node(hit[0]); time.sleep(4); picked = True; break
        if picked: continue
        break
    time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(8)
    after = get(); print(tag, "after", str(after)[:900], flush=True)
    return {"tag": tag, "before": before, "after": after}
if __name__ == "__main__":
    run_main(arm)
