#!/usr/bin/env python3
"""nextcloud-notes-935: manually set title Foo Bar overwritten by first line This is a note. Buggy 3.0.0 fixed 3.0.1 (#935 changelog).
Arms: MODE=explore one buggy arm; full buggy x3/fixed x3/second-route.
Every step dumps UI+screenshot; before-save/after-save around saves.
Made-up accounts only; tokens in memory, never printed."""
import os, sys, time, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from nc_common import nc_client, ensure_user, enable_app, dav, hrefs, companion_login, ensure_trusted_and_app, occ
PORT, PKG = 12971, "it.niedermann.owncloud.notes"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"

TITLE = 'Foo Bar'
BODY = 'This is a note'
def seed():
    c = nc_client(PORT, "parityadmin"); ensure_user(c, USER)
    if not enable_app(nc_client(PORT, "parityadmin"), "notes"):
        print("SEED: Notes server app via occ", flush=True)
    ensure_trusted_and_app(PORT, "notes")
    cu = nc_client(PORT)
    code, notes = cu.json("GET", "/index.php/apps/notes/api/v1/notes")
    for n in notes if isinstance(notes, list) else []:
        if isinstance(n, dict) and ("Foo Bar" in str(n.get("title")) or "This is a note" in str(n.get("title"))):
            print("delete prior note", n.get("id"), cu.req("DELETE", f"/index.php/apps/notes/api/v1/notes/{n.get('id')}")[0], flush=True)
    return get()
def get():
    ensure_trusted_and_app(PORT, "notes")
    cu = nc_client(PORT)
    code, notes = cu.json("GET", "/index.php/apps/notes/api/v1/notes")
    rows = [{"id": n.get("id"), "title": n.get("title"), "content": str(n.get("content"))[:120]} for n in notes if isinstance(n, dict)] if isinstance(notes, list) else []
    code2, txt = dav(cu, "PROPFIND", f"/remote.php/dav/files/{USER}/Notes/", b"<?xml version=\"1.0\"?><d:propfind xmlns:d=\"DAV:\"><d:prop><d:getetag/></d:prop></d:propfind>", depth=1)
    print("notes", rows, "dav", code2, hrefs(txt), flush=True)
    cand = [r for r in rows if r.get("title") in ("Foo Bar","This is a note")]
    files=[]
    import urllib.parse as _up
    return {"title": (cand[0]["title"].removesuffix(".md") if cand else None)}
def do_task(tag, second=False):
    for _i in range(6):
        r = dump(tag+"-pre-task")
        if exact_nodes(r, "Allow"):
            adb("shell","input","tap","922","1340"); time.sleep(4); continue
        break
    dump(tag+"-list")
    tap_any(["fab","new","create"], ["New note", "Create note", "+"], tag+"-new"); time.sleep(2); r=dump(tag+"-editor")
    print("EDITOR", texts(r), [(n.get("resource-id"),n.get("text"),n.get("class")) for n in nodes(r) if "EditText" in n.get("class","")], flush=True)
    edits=[n for n in nodes(r) if "EditText" in n.get("class","")]
    edits.sort(key=lambda n:center(n)[1])
    if second:
        # Route 2 (reporter steps 5-7): body first, then manually edit title back, exit.
        if edits: tap_node(edits[-1]); time.sleep(1)
        type_text(BODY, tag+"-body")
        hide_kb(); time.sleep(1)
        r=dump(tag+"-editor2")
        # title edit affordance: title field / overflow / edit title label
        if not try_tap(["title","edit_title"], ["Edit title","Rename","Title"], tag+"-title-open"):
            edits2=[n for n in nodes(r) if "EditText" in n.get("class","")]
            edits2.sort(key=lambda n:center(n)[1])
            if edits2: tap_node(edits2[0]); time.sleep(1)
        r=dump(tag+"-title-form"); print("TITLE FORM", texts(r), flush=True)
        try:
            set_field(["title"], ["Title"], TITLE, tag+"-title")
        except Exception as e:
            print("title set_field miss, clear+type", e, flush=True)
            clear_field(); type_text(TITLE, tag+"-title-type")
        try_tap([], ["OK","Save","Done"], tag+"-title-ok"); time.sleep(1)
    else:
        # Route 1 (reporter steps 1-4,7): manually set title, then type body, exit/save.
        # Title may be a field at top or via overflow>Edit title.
        done=False
        if len(edits)>=2:
            tap_node(edits[0]); time.sleep(1); clear_field(); type_text(TITLE, tag+"-title")
            done=True
        if not done:
            if try_tap(["title","edit_title"], ["Edit title","Rename","Title"], tag+"-title-open"):
                r=dump(tag+"-title-form"); print("TITLE FORM", texts(r), flush=True)
                try: set_field(["title"], ["Title"], TITLE, tag+"-title")
                except Exception as e:
                    print("title set miss",e,flush=True); clear_field(); type_text(TITLE, tag+"-title-type")
                try_tap([], ["OK","Save","Done"], tag+"-title-ok"); time.sleep(1)
        r=dump(tag+"-editor-body"); print("EDITOR BODY", texts(r), flush=True)
        edits=[n for n in nodes(r) if "EditText" in n.get("class","")]
        edits.sort(key=lambda n:center(n)[1])
        if edits: tap_node(edits[-1]); time.sleep(1)
        # If single-field editor, body goes after title line; first line then is title.
        # Reporter UI had separate title+text area; dump shows which.
        type_text(BODY, tag+"-body")
    dump(tag+"-before-save")
    hide_kb(); time.sleep(1); back(); time.sleep(4); dump(tag+"-after-save")
    r = dump(tag+"-save-probe")
    if any("editContent" in (n.get("resource-id") or "") for n in nodes(r)):
        try_tap([], ["Navigate up"], tag+"-nav-up"); time.sleep(4); dump(tag+"-after-nav")
    for i in range(4):
        swipe("down", tag+f"-refresh{i}"); time.sleep(6); dump(tag+f"-synced{i}")
        if get().get("title"): break

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", str(before)[:900], flush=True)
    pkg = install_discover(apk, tag, PKG)
    launch(pkg, tag)
    if not companion_login(tag, PORT):
        raise RuntimeError("companion gate: Nextcloud Files companion missing (51294294699 Files-not-installed dialog); pin companion_apk in case.json and push workflow+harness+cases together")
    adb("shell","am","force-stop",pkg); time.sleep(1)
    launch(pkg, tag+"-notes")
    for step in range(16):
        r = dump(f"{tag}-choose{step}"); r = dismiss_dialogs(r, tag)
        print("NOTES CHOOSE", step, texts(r), flush=True)
        if any("com.nextcloud.client" in (n.get("resource-id") or "") for n in nodes(r)):
            print("notes: Files foreground, relaunch Notes", flush=True)
            launch(pkg, tag+"-notes-relaunch"); time.sleep(4); continue
        if exact_nodes(r, "CHOOSE ACCOUNT") or exact_nodes(r, "Choose account"):
            try_tap([], ["CHOOSE ACCOUNT", "Choose account"], tag+"-choose"); time.sleep(3); continue
        if exact_nodes(r, "Allow"):
            adb("shell","input","tap","922","1340"); time.sleep(4); continue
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
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", str(after)[:900], flush=True)
    return {"tag": tag, "before": before, "after": after}
if __name__ == "__main__":
    run_main(arm)
