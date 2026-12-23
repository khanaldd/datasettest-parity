#!/usr/bin/env python3
"""fluffychat-3997 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B 6-8.
Forward thread reply to same room: buggy keeps m.relates_to m.thread,
fixed/website strip it. Fresh room+root+thread-reply seeded per arm."""
import os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from matrix_common import fresh_room, send, messages, find_by_body, setup_matrix

PORT, WEB_PORT, SERVER = 12800, 12801, "parity.local"
APP_URL = f"http://10.0.2.2:{PORT}"
BODY = "parity thread reply 3997"
_state = {}

def seed():
    cu, cb, room = fresh_room(PORT, SERVER, "Parity 3997")
    root = send(cu, room, "parity root 3997")
    reply = send(cb, room, BODY, {"m.relates_to": {
        "rel_type": "m.thread", "event_id": root, "is_falling_back": True,
        "m.in_reply_to": {"event_id": root}}})
    _state.update(cu=cu, room=room, root=root, reply=reply)
    return get()

def get():
    evs = messages(_state["cu"], _state["room"])
    fwd = find_by_body(evs, BODY, exclude_ids=(_state["reply"],))
    rel = fwd[0]["content"].get("m.relates_to") if fwd else None
    print("raw forwarded", len(fwd), rel, flush=True)
    kind = None
    if fwd:
        kind = (rel or {}).get("rel_type") if rel else "absent"
    return {"m_relates_to": kind}

def do_task(tag, second=False):
    tap_any([], ["Parity 3997"], tag + "-room"); time.sleep(3); dump(tag + "-room-open")
    # open thread on root, long-press the thread reply, Forward to same room
    if not try_tap([], ["1 reply", "replies", "Thread", "View thread"], tag + "-thread"):
        long_press_text("parity root 3997", tag + "-root-lp")
        try_tap([], ["Reply in thread", "Thread"], tag + "-thread2")
    time.sleep(2); dump(tag + "-thread-open")
    long_press_text(BODY, tag + "-reply-lp")
    tap_any([], ["Forward"], tag + "-forward"); time.sleep(2); dump(tag + "-fwd-dialog")
    dump(tag + "-before-save")
    tap_any([], ["Parity 3997"], tag + "-fwd-room"); time.sleep(2)
    dump(tag + "-fwd-preview")
    tap_any(["send"], ["Send", "Forward", "Next", "Done"], tag + "-send")
    time.sleep(4); dump(tag + "-after-save")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    pkg = install_discover(apk, tag, "")
    launch(pkg, tag)
    setup_matrix(tag, APP_URL, "Parity 3997"); time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(3)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
