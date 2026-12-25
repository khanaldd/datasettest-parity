#!/usr/bin/env python3
"""element-1506 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B 6.
Mention paritybot (markdown ON both arms): buggy body = markdown-link form,
fixed/website body = 'paritybot: parity hello'. Fresh room per arm."""
import os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from matrix_common import fresh_room, messages, setup_matrix

PORT, WEB_PORT, SERVER = 12811, 12812, "parity.local"
APP_URL = f"http://10.0.2.2:{PORT}"
_state = {}

def seed():
    cu, cb, room = fresh_room(PORT, SERVER, "Parity 1506")
    _state.update(cu=cu, room=room)
    return get()

def get():
    evs = messages(_state["cu"], _state["room"])
    mine = [e["content"].get("body") for e in evs
            if "parity hello" in (e.get("content", {}).get("body") or "")]
    print("raw bodies", mine, flush=True)
    return {"body": mine[-1] if mine else None}

def do_task(tag, second=False):
    adb("shell", "input", "tap", "400", "440"); time.sleep(3)
    dump(tag + "-room-first")
    for _ in range(2):
        if try_tap([], ["Skip"], tag + "-verify-skip"):
            time.sleep(2)
    dump(tag + "-rooms-list")
    adb("shell", "input", "tap", "400", "440"); time.sleep(3); dump(tag + "-room-open")
    adb("shell", "input", "swipe", "540", "1800", "540", "800", "400")
    time.sleep(2); dump(tag + "-room-scrolled")
    # markdown ON is seeded setup (explore: Settings>Preferences); record dump
    adb("shell", "input", "tap", "450", "2280"); time.sleep(2); dump(tag + "-composer")
    type_text("@par", tag + "-mention-type"); time.sleep(4); dump(tag + "-suggest")
    for attempt in range(3):
        adb("shell", "input", "tap", "400", "1335"); time.sleep(2)
        r = dump(tag + "-mention-picked")
        comp = [n.get("text") for n in nodes(r)
                if "EditText" in n.get("class", "")]
        print("composer after mention tap", attempt, comp, flush=True)
        if any("paritybot" in (c or "") for c in comp):
            break
        time.sleep(2)
    # mention inserts "paritybot " (51736248226 body had space-colon);
    # backspace the trailing space so fixed body is exactly right form
    adb("shell", "input", "keyevent", "67"); time.sleep(0.8)
    type_text(": parity hello", tag + "-body-type")
    hide_kb(); dump(tag + "-before-save")
    tap_any(["send"], ["Send"], tag + "-send")
    time.sleep(4); dump(tag + "-after-save")

def enable_markdown(tag):
    """51736248226: fresh install markdown OFF, body plain. Reporter
    gate is markdown ON both arms. Drawer>Settings>Preferences."""
    for attempt in range(4):
        try_tap([], ["Skip"], tag + "-verify-skip")
        if not try_tap([], ["Open the navigation drawer"], tag + "-drawer"):
            adb("shell", "input", "tap", "84", "200")
        time.sleep(2); r = dump(tag + "-drawer-open")
        print("DRAWER UI", attempt, texts(r), flush=True)
        if exact_nodes(r, "Settings"):
            break
        try_tap([], ["Skip"], tag + "-verify-skip2"); time.sleep(2)
    tap_any([], ["Settings"], tag + "-settings"); time.sleep(3)
    r = dump(tag + "-settings-open"); print("SETTINGS UI", texts(r), flush=True)
    if not try_tap([], ["Preferences"], tag + "-prefs"):
        swipe("up", tag + "-settings-scroll")
        try_tap([], ["Preferences"], tag + "-prefs2")
    time.sleep(3); r = dump(tag + "-prefs-open")
    print("PREFS UI", texts(r), flush=True)
    toggle_near("markdown", True, tag + "-markdown")
    r = dump(tag + "-markdown-toggled")
    print("MARKDOWN UI", texts(r), flush=True)
    back(); time.sleep(2); back(); time.sleep(2)
    dump(tag + "-back-rooms")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    pkg = install_discover(apk, tag, "im.vector.app")
    launch(pkg, tag)
    setup_matrix(tag, APP_URL, "Parity 1506"); time.sleep(5); dump(tag + "-ready")
    enable_markdown(tag)
    do_task(tag, second=second); time.sleep(3)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
