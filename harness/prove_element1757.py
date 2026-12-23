#!/usr/bin/env python3
"""element-1757 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B 5-6.
Reply 'blubb blibli <3 testo': buggy formatted_body suffix raw '<3',
fixed/website '&lt;3'. Oracle = suffix after </mx-reply> ONLY."""
import os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from matrix_common import fresh_room, send, messages, setup_matrix

PORT, WEB_PORT, SERVER = 12809, 12810, "parity.local"
APP_URL = f"http://10.0.2.2:{PORT}"
SEEDED, REPLY = "testo pesto <3 blabla", "blubb blibli <3 testo"
_state = {}

def seed():
    cu, cb, room = fresh_room(PORT, SERVER, "Parity 1757")
    _state.update(cu=cu, room=room, seeded=send(cb, room, SEEDED))
    return get()

def get():
    evs = messages(_state["cu"], _state["room"])
    out = []
    for e in evs:
        fb = e.get("content", {}).get("formatted_body") or ""
        if "</mx-reply>" in fb:
            out.append(fb.split("</mx-reply>", 1)[1])
    print("raw suffixes", out, flush=True)
    return {"formatted_body_suffix": out[-1] if out else None}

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
    long_press_text(SEEDED, tag + "-seeded-lp")
    tap_any([], ["Reply"], tag + "-reply"); time.sleep(2); dump(tag + "-composer")
    set_field(["composer", "message"], ["Send a message", "Message"], REPLY,
              tag + "-reply-text")
    hide_kb(); dump(tag + "-before-save")
    tap_any(["send"], ["Send"], tag + "-send")
    time.sleep(4); dump(tag + "-after-save")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    pkg = install_discover(apk, tag, "im.vector.app")
    launch(pkg, tag)
    setup_matrix(tag, APP_URL, "Parity 1757"); time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(3)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
