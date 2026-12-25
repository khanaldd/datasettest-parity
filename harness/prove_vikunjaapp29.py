#!/usr/bin/env python3
"""vikunja-app-29 prove attempt CONTINUE-3E. Beta2 buggy / beta3 fixed.
Select-all + AOSP-keyboard delete in list description keeps text (buggy).
Explore-first: dump every screen. Delete via on-screen keyboard Delete
key if exposed (adb KEYCODE_DEL is a backspace key event, which PR says
does NOT trigger); fallback tap keyboard delete area, then keyevent."""
import os, sys, time, re
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa
from vicu_common import seed as vseed, tasks as vtasks

PORT, TITLE, ITEM = 13041, "Parity Vikunja 29", "Parity list item"
APP_URL = f"http://10.0.2.2:{PORT}"
_client = None

def seed():
    global _client
    _client, _ = vseed(PORT, TITLE)
    return get()

def _desc_text(html):
    t = re.sub(r"<[^>]+>", " ", html or "")
    return re.sub(r"\s+", " ", t).strip()

def get():
    rows = vtasks(_client, TITLE)
    if not rows:
        return {"title": TITLE, "description_has_text": False}
    code, d = _client.json("GET", f"/api/v1/tasks/{rows[-1]['id']}")
    desc = (d or {}).get("description") if isinstance(d, dict) else ""
    print("vikunja29 description raw", repr(desc)[:600], flush=True)
    return {"title": TITLE, "description_has_text": bool(_desc_text(desc))}

def type_words(text):
    for w in text.split(" "):
        adb("shell", "input", "text", w)
        adb("shell", "input", "text", "%s")
        time.sleep(0.5)

def tap_desc_area(tag):
    r = dump(tag + "-desc-probe"); print("DESC PROBE", texts(r), flush=True)
    if try_tap([], ["Description", "Add description", "Edit description"], tag + "-desc"):
        time.sleep(2); dump(tag + "-desc-open"); return True
    # scroll and retry once
    adb("shell", "input", "swipe", "540", "1800", "540", "700", "300"); time.sleep(1)
    r = dump(tag + "-desc-probe2"); print("DESC PROBE2", texts(r), flush=True)
    if try_tap([], ["Description", "Add description"], tag + "-desc2"):
        time.sleep(2); dump(tag + "-desc-open2"); return True
    return False

def keyboard_delete(tag):
    r = dump(tag + "-kb"); print("KB UI", texts(r), flush=True)
    # on-screen keyboard delete key node if exposed
    for n in nodes(r):
        lab = ((n.get("content-desc") or "") + " " + (n.get("text") or "")).lower()
        if "delete" in lab or "backspace" in lab:
            print("kb delete node", n.get("bounds"), lab, flush=True)
            tap_node(n); time.sleep(1.5); dump(tag + "-after-kb-delete"); return "node"
    # AOSP keyboard: delete key bottom-right above enter; tap approx
    # (explore screenshot/dump calibrates). Screen 1080x2400 pixel_6.
    print("kb delete fallback tap 965,2050", flush=True)
    adb("shell", "input", "tap", "965", "2050"); time.sleep(1.5)
    dump(tag + "-after-kb-tap")
    return "tap"

def vikunja_setup(tag):
    """Explore 51738009725: server field -> Continue -> 'Connect without
    encryption?' Connect -> Server found -> Continue to sign-in ->
    browser sign-in page. IME is LatinIME (AOSP keyboard)."""
    r = dump(tag + "-setup0"); print("SETUP UI", texts(r), flush=True)
    dismiss_dialogs(r, tag)
    edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
    if edits:
        tap_node(edits[0]); time.sleep(1)
    adb("shell", "input", "text", APP_URL); time.sleep(1)
    r = dump(tag + "-server-typed"); print("SERVER TYPED", texts(r), flush=True)
    hide_kb(); time.sleep(1)
    tap_any([], ["Continue"], tag + "-continue"); time.sleep(3)
    r = dump(tag + "-http-dialog"); print("HTTP DIALOG", texts(r), flush=True)
    if exact_nodes(r, "Connect"):
        tap_any([], ["Connect"], tag + "-connect-http"); time.sleep(4)
    r = dump(tag + "-server-found"); print("SERVER FOUND", texts(r), flush=True)
    if exact_nodes(r, "Continue to sign-in"):
        tap_any([], ["Continue to sign-in"], tag + "-to-signin"); time.sleep(5)
    r = dump(tag + "-signin"); print("SIGNIN UI", texts(r), flush=True)
    # explore2 51741629542: 'Sign in at 127.0.0.1:13041?' dialog
    if any("Sign in at" in (n.get("content-desc") or "") for n in nodes(r)):
        tap_any([], ["Sign in"], tag + "-signin-confirm"); time.sleep(5)
        r = dump(tag + "-signin2"); print("SIGNIN2 UI", texts(r), flush=True)
    dismiss_dialogs(r, tag)
    # browser sign-in form: username/password EditTexts
    for attempt in range(3):
        r = dump(tag + f"-signin-probe{attempt}")
        edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
        print("signin edits", [(n.get("text"), n.get("bounds")) for n in edits], texts(r), flush=True)
        if len(edits) >= 2:
            break
        time.sleep(3)
    if len(edits) >= 2:
        tap_node(edits[0]); time.sleep(1); adb("shell", "input", "text", USER); time.sleep(0.5)
        r = dump(tag + "-user-typed"); print("USER TYPED", texts(r), flush=True)
        edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
        if len(edits) >= 2:
            tap_node(edits[1]); time.sleep(1)
        # password has no spaces; type directly
        adb("shell", "input", "text", PASS); time.sleep(1)
        dump(tag + "-pass-typed")
    else:
        # fallback generic field setters
        set_field(["username"], ["Username"], USER, tag + "-user")
        set_field(["password"], ["Password"], PASS, tag + "-pass")
    hide_kb(); time.sleep(1)
    r = dump(tag + "-signin-filled"); print("SIGNIN FILLED", texts(r), flush=True)
    tap_any([], ["Login", "Log in", "Sign in"], tag + "-login"); time.sleep(6)
    r = dump(tag + "-after-login"); print("AFTER LOGIN", texts(r), flush=True)
    dismiss_dialogs(r, tag)
    for lab in ["Grant access", "Allow", "Continue", "OK", "Skip", "Not now"]:
        rr = dump(tag + "-post-probe")
        if exact_nodes(rr, lab):
            try_tap([], [lab], tag + "-post"); time.sleep(3)
    r = dump(tag + "-ready"); print("READY UI", texts(r), flush=True)

def do_task(tag, second=False):
    r = dump(tag + "-home"); print("HOME", texts(r), flush=True)
    dismiss_dialogs(r, tag)
    try_tap([], ["Parity Project"], tag + "-project"); time.sleep(2)
    r = dump(tag + "-project-open"); print("PROJECT", texts(r), flush=True)
    if not try_tap(["fab", "add"], ["New task", "Add task", "Create task", "Add a task", "+"], tag + "-new"):
        # bottom-right FAB approx
        adb("shell", "input", "tap", "965", "2150"); time.sleep(2)
    r = dump(tag + "-task-form"); print("TASK FORM", texts(r), flush=True)
    edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
    if edits:
        tap_node(edits[0]); time.sleep(1)
    type_words(TITLE); time.sleep(1); dump(tag + "-title-typed")
    # create/save first if description not in create form
    if not any("description" in ((n.get("text") or "") + (n.get("content-desc") or "")).lower() for n in nodes(dump(tag + "-form2"))):
        try_tap([], ["Create", "Save", "Add", "Done"], tag + "-create"); time.sleep(3)
        r = dump(tag + "-created"); print("CREATED", texts(r), flush=True)
        # reopen task
        if exact_nodes(r, TITLE):
            tap_any([], [TITLE], tag + "-reopen"); time.sleep(2)
    dump(tag + "-detail")
    tap_desc_area(tag + "-first")
    r = dump(tag + "-editor"); print("EDITOR", texts(r), flush=True)
    # list toggle: bullet list toolbar
    try_tap([], ["Bullet list", "Unordered list", "List", "Bulleted list"], tag + "-list-toggle")
    time.sleep(1); dump(tag + "-list-on")
    type_words(ITEM); time.sleep(1); dump(tag + "-item-typed")
    hide_kb(); time.sleep(1)
    dump(tag + "-before-first-save")
    try_tap([], ["Save", "Done", "Create"], tag + "-first-save"); time.sleep(3)
    dump(tag + "-after-first-save")
    mid = get(); print(tag, "mid after create", mid, flush=True)
    if not mid["description_has_text"]:
        print("GATE WARN description empty after create; route may have failed", flush=True)
    # reopen task + description
    r = dump(tag + "-reopen-probe"); print("REOPEN PROBE", texts(r), flush=True)
    if exact_nodes(r, TITLE):
        tap_any([], [TITLE], tag + "-reopen2"); time.sleep(2)
    dump(tag + "-detail2")
    tap_desc_area(tag + "-second")
    r = dump(tag + "-editor2"); print("EDITOR2", texts(r), flush=True)
    if second:
        # second route: Ctrl+A select all then keyboard delete
        adb("shell", "input", "keycombination", "113", "29"); time.sleep(1)
        dump(tag + "-ctrl-a")
    else:
        # long tap on item text -> Select All
        if find(r, substr=ITEM):
            long_press_text(ITEM, tag + "-longtap")
        else:
            # long press centre of editor area
            adb("shell", "input", "swipe", "400", "900", "400", "900", "900"); time.sleep(1.5)
            dump(tag + "-longtap-centre")
        r = dump(tag + "-select-menu"); print("SELECT MENU", texts(r), flush=True)
        try_tap([], ["Select all", "Select All", "SELECT ALL"], tag + "-select-all")
        time.sleep(1); dump(tag + "-selected")
    dump(tag + "-before-save")
    keyboard_delete(tag)
    time.sleep(1); dump(tag + "-after-delete")
    hide_kb(); time.sleep(1)
    dump(tag + "-before-final-save")
    try_tap([], ["Save", "Done"], tag + "-final-save"); time.sleep(3)
    dump(tag + "-after-save")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    # pin AOSP keyboard if present
    print("ime list", adb("shell", "ime", "list", "-s").stdout, flush=True)
    pkg = install_discover(apk, tag, "")
    adb("shell", "setprop", "persist.sys.locale", "en-US")
    launch(pkg, tag)
    vikunja_setup(tag)
    do_task(tag, second=second)
    time.sleep(3)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
