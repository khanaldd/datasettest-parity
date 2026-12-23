#!/usr/bin/env python3
"""nextcloud-5416: creating Grüße file saves gr??e on server (encoding) (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B.
Arms: MODE=explore one buggy arm; full buggy x3/fixed x3/second-route.
Every step dumps UI+screenshot; before-save/after-save around saves.
Made-up accounts only; tokens in memory, never printed."""
import os, sys, time, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from nc_common import nc_client, ensure_user, enable_app, dav, hrefs, companion_login
PORT, PKG = 12905, "com.nextcloud.client"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"

def seed():
    c = nc_client(PORT, "parityadmin"); ensure_user(c, USER); cu = nc_client(PORT)
    code, txt = dav(cu, "PROPFIND", f"/remote.php/dav/files/{USER}/", b"<?xml version=\"1.0\"?><d:propfind xmlns:d=\"DAV:\"><d:prop><d:getetag/></d:prop></d:propfind>", depth=1)
    for h in hrefs(txt):
        if "gr" in h.lower() and (h.endswith(".md") or h.endswith(".txt") or "%3F" in h):
            print("delete prior", h, cu.req("DELETE", h)[0], flush=True)
    return get()
def get():
    cu = nc_client(PORT)
    code, txt = dav(cu, "PROPFIND", f"/remote.php/dav/files/{USER}/", b"<?xml version=\"1.0\"?><d:propfind xmlns:d=\"DAV:\"><d:prop><d:displayname/></d:prop></d:propfind>", depth=1)
    names = re.findall(r"<d:displayname>([^<]*)</d:displayname>", txt)
    print("files", code, names, hrefs(txt), flush=True)
    cand = [n for n in names if n.lower().startswith("gr") and n.lower().endswith((".md", ".txt"))]
    return {"filename": cand[0].lower() if cand else None}
def do_task(tag, second=False):
    tap_any(["fab","add"], ["New", "Add", "+"], tag+"-fab"); time.sleep(2); dump(tag+"-create-menu")
    # 51297435342 menu: Upload files/content/camera, Create new folder,
    # "text document" (creator_name). Tap that exact row.
    tap_any([], ["text document", "New file", "Create file", "New text file"], tag+"-new-file"); time.sleep(2); dump(tag+"-name-form")
    # unicode typing explore-lock: adb input text may drop ü/ß; dump shows field, never self-correct silently
    # 51301597476: dialog EditText rid=filename prefilled ".md";
    # generic set_field checked a different field ("Filename").
    r = dump(tag+"-name-form2"); print("NAME FORM", texts(r), flush=True)
    hits = find(r, rid="filename")
    if hits:
        tap_node(hits[0]); time.sleep(1.5); clear_field()
        for chunk in ["Gr", "ü", "ß", "e.md"]:
            type_value(chunk); time.sleep(1)
            rr = dump(tag+"-chunk"); print("CHUNK", chunk, texts(rr), flush=True)
    else:
        set_field(["filename"], ["Filename"], "Grüße.md", tag+"-name")
    r = dump(tag+"-name-typed2"); print("NAME TYPED", texts(r), flush=True)
    dump(tag+"-name-typed")
    try_tap([], ["Empty file"], tag+"-type"); time.sleep(1.5); dump(tag+"-type-picked")
    dump(tag+"-before-save")
    if not try_tap([], ["Create", "Save", "Done", "OK"], tag+"-create"):
        adb("shell","input","keyevent","KEYCODE_ENTER")
    time.sleep(5); dump(tag+"-after-save")
    try_tap([], ["OK", "Close"], tag+"-dismiss-error"); time.sleep(2); dump(tag+"-list")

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
