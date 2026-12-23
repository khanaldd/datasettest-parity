#!/usr/bin/env python3
"""nextcloud-7925 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier A 12.
Bug: sharing subfolder B by email shares parent A.
Right: share path /ParityA7925/ParityB7925. Folders built in-app.
Gate: share RECORD path wrong, not only email text. No real mail leaves."""
import os, sys, time, re, urllib.parse
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from nc_common import nc_client, ensure_user, dav, occ

PORT, PKG = 12502, "com.nextcloud.client"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
A, B, EMAIL = "ParityA7925", "ParityB7925", "parity-ext@example.invalid"

def seed():
    c = nc_client(PORT); ensure_user(c, "parity2")
    for k, v in [("mail_smtpmode","smtp"),("mail_smtphost","127.0.0.1"),("mail_smtpport","25"),("mail_from_address","parity"),("mail_domain","example.invalid")]:
        print("occ mail", k, occ(PORT, "config:system:set", k, "--value="+v), flush=True)
    # do NOT bind EMAIL to parity2: app then offers user share, not email
    for s in get_raw():
        if s.get("id"):
            print("delete share", s["id"], c.req(
                "DELETE", "/ocs/v2.php/apps/files_sharing/api/v1/shares/"
                + str(s["id"]))[0], flush=True)
    print("delete A", c.req(
        "DELETE", f"/remote.php/dav/files/{USER}/{A}")[0], flush=True)
    return get()

def get():
    c = nc_client(PORT)
    code, out = c.json(
        "GET", "/ocs/v2.php/apps/files_sharing/api/v1/shares?format=json")
    shares = []
    try:
        for s in out["ocs"]["data"]:
            shares.append({"id": s.get("id"), "path": s.get("path"),
                           "file_target": s.get("file_target"),
                           "share_with": s.get("share_with"),
                           "share_type": s.get("share_type")})
    except Exception as e:
        print("shares parse gate", code, e, str(out)[:400], flush=True)
    print("shares raw", shares, flush=True)
    cand = [s for s in shares if s.get("path") and "Parity" in str(s["path"])]
    return {"share.path": cand[0]["path"] if cand else None}
def get_raw():
    c = nc_client(PORT)
    code, out = c.json("GET", "/ocs/v2.php/apps/files_sharing/api/v1/shares?format=json")
    try: return out["ocs"]["data"]
    except Exception: return []

def new_folder(tag, name):
    tap_any(["add", "fab", "create"], ["+", "New", "Add"], tag + "-plus")
    time.sleep(2); dump(tag + "-plus-menu")
    tap_any([], ["New folder", "Create folder", "Folder"], tag + "-newfolder")
    time.sleep(2); dump(tag + "-name-form")
    set_field(["name", "folder"], ["Folder name", "Name"], name, tag + "-name")
    dump(tag + "-before-save-folder")
    tap_any(["create", "ok", "save"], ["Create", "OK", "Save"], tag + "-create")
    time.sleep(3); dump(tag + "-after-save-folder")

def do_task(tag, second=False):
    dump(tag + "-files-root")
    new_folder(tag + "-a", A)
    tap_any([], [A], tag + "-open-a"); time.sleep(3); dump(tag + "-a-open")
    new_folder(tag + "-b", B)
    dump(tag + "-b-listed")
    # Creating B auto-opens B (51304580346 title=ParityB7925); back to A list.
    r = dump(tag+"-b-open-probe")
    if exact_nodes(r, B) and exact_nodes(r, "No files here"):
        back(); time.sleep(3); dump(tag+"-back-in-a")
    long_press_text(B, tag + "-b-longpress"); time.sleep(2); dump(tag+"-b-menu")
    tap_any([], ["Share"], tag + "-share-menu")
    time.sleep(3); dump(tag + "-share-open")
    r = dump(tag+"-share-form"); print("SHARE FORM", texts(r), flush=True)
    fields = [n for n in nodes(r) if "EditText" in n.get("class", "") or "AutoComplete" in n.get("class", "")]
    if fields:
        tap_node(fields[0]); time.sleep(1); clear_field(); type_value(EMAIL); time.sleep(3)
        dump(tag+"-email-typed")
    else:
        set_field(["share", "email", "search", "user"],
                  ["Share with", "Email", "Search", "Name or email"],
                  EMAIL, tag + "-email")
    time.sleep(3); dump(tag + "-email-typed")
    dump(tag + "-before-save")
    # BUG STEP: tap the email share option that pops up
    r = dump(tag+"-suggest"); print("SUGGEST", texts(r), flush=True)
    sugg = [n for n in nodes(r) if EMAIL in (n.get("text") or "")
            and "search_src_text" not in (n.get("resource-id") or "")]
    if sugg:
        tap_node(sugg[0])
    elif not try_tap([], ["Send link via email", "Share via email",
                        "Email link"], tag + "-email-option"):
        # dropdown popup absent from a11y tree (51459729578): tap email row
        adb("shell", "input", "tap", "500", "760")  # sole email row (external)
        time.sleep(3); dump(tag + "-email-row-tapped")
        if not get().get("share.path"):
            adb("shell", "input", "tap", "500", "940")  # second-row layout
            time.sleep(3); dump(tag + "-email-row2-tapped")
    time.sleep(4); dump(tag + "-after-save")
    try_tap([], ["OK", "Done", "Close"], tag + "-share-done")
    time.sleep(2); dump(tag + "-settled")

def pre_login(tag):
    # 51435890709: Pixel Launcher ANR dialog overlays What's-new screen;
    # setup taps on "Log in" never landed. Dismiss ANR (Wait), then tap
    # login button by rid, before generic setup.
    for i in range(8):
        r = dump(tag + "-prelogin")
        print("PRELOGIN UI", i, texts(r), flush=True)
        if exact_nodes(r, "Wait") or exact_nodes(r, "Close app"):
            try_tap(["aerr_wait"], ["Wait"], tag + "-anr-wait")
            time.sleep(3); continue
        if [n for n in nodes(r) if "EditText" in n.get("class", "")]:
            return
        login = [n for n in nodes(r)
                 if (n.get("resource-id") or "").endswith(":id/login")]
        if login:
            tap_node(login[0]); time.sleep(3); continue
        time.sleep(2)

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    pkg = install_discover(apk, tag, PKG); launch(pkg, tag)
    pre_login(tag)
    setup_server_login(tag, APP_URL); time.sleep(6); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
