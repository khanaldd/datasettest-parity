#!/usr/bin/env python3
"""owncloud-4222 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier A, 14 actions.
CLASS CAVEAT (pack): wrong = missing copy object (copy rejected
INVALID_COPY_INTO_DESCENDANT), not wrong field. Goal: copy extensionless
'parity-notes' in same folder, rename copy, move to Archive 4222.
Seed/reset each arm via WebDAV as made-up admin: delete+recreate folder tree."""
import os, sys, time, base64
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403

# TeamD: ANR dialog ("X isn't responding", aerr_wait) ate qbit108 full
# 51299026755 / opentasks829 51299088243. Patch common.dismiss_dialogs
# (used by launch/tap_any/set_field/setup) to tap Wait first.
import common as _common
_orig_dismiss_dialogs = _common.dismiss_dialogs
def _dismiss_anr(r, tag, rounds=5):
    for _i in range(6):
        title = " ".join((n.get("text") or "") for n in nodes(r)
                         if (n.get("resource-id") or "").endswith("alertTitle"))
        if "isn't responding" not in title and "keeps stopping" not in title:
            break
        # Launcher/SystemUI ANR: Close app is safe and unblocks the app.
        # App ANR: Wait (never Close, that kills the arm).
        rid = "aerr_close" if ("Launcher" in title or "System UI" in title
                               or "keeps stopping" in title) else "aerr_wait"
        hit = [n for n in nodes(r) if (n.get("resource-id") or "").endswith(rid)]
        if not hit:
            break
        print("dismissing ANR dialog", title, "via", rid, "at", tag, flush=True)
        tap_node(hit[0]); time.sleep(4); r = dump(tag + "-anr-wait")
    try:
        return _orig_dismiss_dialogs(r, tag, rounds=rounds)
    except Exception as e:
        print("dismiss race ignored", e, flush=True)
        return r
_common.dismiss_dialogs = _dismiss_anr
from api import Client, wait_health

PORT, PKG = 12304, "com.owncloud.android"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
ROOT = f"/remote.php/dav/files/{USER}/Parity%20Files%204222"
_c = None

def client():
    global _c
    if _c:
        return _c
    c = Client(BASE); wait_health(c, "/status.php", want=(200,))
    c.headers["Authorization"] = "Basic " + base64.b64encode(
        f"{USER}:{PASS}".encode()).decode()
    _c = c
    return c

def seed():
    c = client()
    c.req("DELETE", ROOT)
    for p in [ROOT, ROOT + "/Archive%204222"]:
        print("mkcol", p, c.req("MKCOL", p)[0], flush=True)
    print("put", c.req("PUT", ROOT + "/parity-notes",
          b"parity notes content 4222\n", {"Content-Type": "text/plain"})[0], flush=True)
    return get()

def get():
    c = client()
    code, txt = c.req("PROPFIND", ROOT + "/Archive%204222",
                      headers={"Depth": "1", "Content-Type": "application/xml"},
                      body=b'<?xml version="1.0"?><d:propfind xmlns:d="DAV:">'
                           b"<d:prop><d:displayname/><d:getcontentlength/></d:prop>"
                           b"</d:propfind>")
    present = "parity-notes-copy" in txt
    print("propfind archive", code, "copy present", present, flush=True)
    return {"copy_present": bool(present),
            "copy_path": "Archive 4222/parity-notes-copy"}

def menu_action(tag, item, action):
    r = dump(tag + "-longpress-probe")
    exact = [n for n in nodes(r) if (n.get("text") or "") == item]
    if exact:
        x, y = center(exact[0])
        adb("shell", "input", "swipe", str(x), str(y), str(x), str(y), "900")
        time.sleep(2); dump(tag + "-longpress")
    else:
        long_press_text(item, tag + "-longpress")
    if not try_tap(["overflow", "more"], ["More", "⋮"], tag + "-overflow"):
        dump(tag + "-menu-probe")
    r = dump(tag + "-menu")
    hit = [n for n in nodes(r) if (n.get("text") or "") == action]
    if not hit:
        raise RuntimeError(f"menu action {action} not exact in {texts(r)}")
    tap_node(hit[0])
    time.sleep(2); dump(tag + "-after-" + action.lower())

def do_task(tag, second=False):
    tap_any([], ["Parity Files 4222"], tag + "-folder")
    time.sleep(2); dump(tag + "-in-folder")
    menu_action(tag + "-copy", "parity-notes", "Copy")
    # destination = same folder
    if not try_tap([], ["Parity Files 4222"], tag + "-dest-same"):
        dump(tag + "-dest-probe")
    dump(tag + "-before-save")  # before copy confirm (bug step)
    tap_any([], ["Copy", "Paste", "Copy here", "Select"], tag + "-copy-confirm")
    time.sleep(3); r = dump(tag + "-after-save")
    if any("File already exists" in (n.get("text") or "") for n in nodes(r)):
        # 51299053000: both arms show conflict dialog; KEEP BOTH is the
        # bug step (buggy extensionless copy then fails, fixed creates (1))
        kb = [n for n in nodes(r) if (n.get("text") or "") == "KEEP BOTH"]
        tap_node(kb[0])  # not tap_any: its dialog-dismiss taps SKIP here
        time.sleep(4); r = dump(tag + "-after-keep-both")
        print("AFTER KEEP BOTH", texts(r), flush=True)
    print("AFTER COPY UI (buggy: error, no copy)", texts(r), flush=True)
    if not find(r, substr="parity-notes (1)"):
        # buggy arm stops here by design; still attempt rename only if copy exists
        print("copy absent in UI - buggy shape, ending task", flush=True)
        return
    # (1) may be read-only until synced/downloaded (51309762451 menu
    # had no Rename/Move): refresh, open it, back, then rename.
    swipe("down", tag + "-refresh-copy"); time.sleep(4); dump(tag + "-after-refresh")
    try:
        tap_any([], ["parity-notes (1)"], tag + "-open-copy"); time.sleep(4)
        dump(tag + "-copy-open"); back(); time.sleep(2)
    except Exception as e:
        print("open copy miss", e, flush=True)
    menu_action(tag + "-rename", "parity-notes (1)", "Rename")
    set_field(["name"], ["Name", "New name"], "parity-notes-copy", tag + "-new-name")
    dump(tag + "-before-save-rename")
    tap_any([], ["OK", "Rename", "Save"], tag + "-rename-ok")
    time.sleep(2); dump(tag + "-after-save-rename")
    back(); time.sleep(2); dump(tag + "-back-to-list")
    menu_action(tag + "-move", "parity-notes-copy", "Move")
    try_tap([], ["Parity Files 4222"], tag + "-dest-parent"); time.sleep(2)
    tap_any([], ["Archive 4222"], tag + "-dest-archive")
    dump(tag + "-before-save-move")
    tap_any([], ["Move", "Paste", "Move here", "Select"], tag + "-move-confirm")
    time.sleep(3); dump(tag + "-after-save-move")

def setup_account(tag):
    """ownCloud 4.1.1 login (explore 51278388409): whatsNew screen
    with SKIP first, then a single 'Server address https://\u2026'
    field (id/hostUrlInput) + embeddedCheckServerButton; username/
    password fields only appear AFTER the server check passes, and
    cleartext http://10.0.2.2 may need an insecure-connection
    confirmation. The generic setup_server_login tried all fields
    against the whatsNew screen, then its submit tap desc-matched
    'Connect' inside 'Refresh connection' and never logged in."""
    r = dump(tag + "-setup0"); print("SETUP UI", texts(r), flush=True)
    for i in range(4):
        if dismiss_permission_dialog(r, tag) or dismiss_update_dialog(r, tag):
            r = dump(tag + f"-setup0-{i}"); continue
        skip = [n for n in nodes(r) if (n.get("text") or "").strip() == "SKIP"
                or n.get("resource-id", "").endswith("/skip")]
        if skip and not find(r, rid="hostUrlInput"):
            print("setup: tapping whatsNew SKIP", flush=True)
            tap_node(skip[0]); time.sleep(2)
            r = dump(tag + "-after-skip"); print("AFTER SKIP", texts(r), flush=True)
            continue
        break
    for attempt in range(2):
        set_field(["hostUrlInput"], ["Server address"], APP_URL, tag + "-server")
        hide_kb()
        r = dump(tag + "-server-filled"); print("SERVER FILLED", texts(r), flush=True)
        vals = [(n.get("text") or "") for n in nodes(r) if "EditText" in n.get("class", "")]
        if not any("10.0.2.2" in v for v in vals):
            raise RuntimeError(f"owncloud server field wrong: {vals} ui={texts(r)}")
        if find(r, rid="embeddedCheckServerButton"):
            tap_rid("embeddedCheckServerButton", tag + "-check-server")
        else:
            adb("shell", "input", "keyevent", "KEYCODE_ENTER")
        # Wait for credential fields, confirming insecure-http /
        # certificate dialogs if they appear (never Cancel).
        for i in range(10):
            time.sleep(3)
            r = dump(tag + f"-check{i}"); print("SERVER CHECK", texts(r), flush=True)
            if dismiss_permission_dialog(r, tag):
                continue
            edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
            t = " ".join((x[0] or "") for x in texts(r))
            if len(edits) >= 2 or "Username" in t or "Password" in t:
                break
            if any(k in t.lower() for k in ("insecure", "not secure", "certificate", "untrusted")):
                if try_tap([], ["Allow", "Continue", "Yes", "OK", "Accept"], tag + "-insecure-ok"):
                    continue
            if any(k in t.lower() for k in ("invalid", "could not", "failed", "error", "https")) and i >= 3:
                break
        else:
            r = dump(tag + "-check-timeout")
        edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
        t = " ".join((x[0] or "") for x in texts(r))
        if len(edits) >= 2 or "Password" in t:
            break
        # http rejected outright? Look in SETTINGS for an
        # insecure/http allowance toggle, enable it, retry once.
        print("owncloud: no credential fields after server check, attempt", attempt, t[:300], flush=True)
        if attempt == 0 and try_tap(["settings_link"], ["SETTINGS", "Settings"], tag + "-settings"):
            time.sleep(2); r = dump(tag + "-settings-screen")
            print("SETTINGS UI", texts(r), flush=True)
            toggled = False
            for lab in ["Allow insecure", "insecure connection", "Allow HTTP", "allow http"]:
                try:
                    toggle_near(lab, True, tag + "-insecure-toggle"); toggled = True; break
                except Exception as e:
                    print("insecure toggle miss", lab, e, flush=True)
            back(); time.sleep(2); dump(tag + "-back-from-settings")
            if toggled:
                continue
        raise RuntimeError(f"owncloud server check gave no credential fields ui={texts(r)}")
    set_field(["username", "user_name", "user"], ["Username", "User name", "User"],
              USER, tag + "-user")
    set_field(["password"], ["Password"], PASS, tag + "-pass")
    hide_kb()
    dump(tag + "-before-login")
    tap_any(["loginButton", "login_button", "login"], ["LOG IN", "Log in", "Login"],
            tag + "-login")
    for i in range(10):
        time.sleep(3)
        r = dump(tag + f"-after-setup{i}"); print("AFTER SETUP", texts(r), flush=True)
        if dismiss_permission_dialog(r, tag) or dismiss_update_dialog(r, tag):
            continue
        t = " ".join((x[0] or "") for x in texts(r))
        if "Parity Files 4222" in t or "hostUrlInput" not in str(texts(r)) and "Server address" not in t:
            return
    raise RuntimeError(f"owncloud still on login screen after Log in ui={texts(r)}")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    pkg = install_discover(apk, tag, PKG)
    launch(pkg, tag); setup_account(tag)
    do_task(tag, second=second); time.sleep(3)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
