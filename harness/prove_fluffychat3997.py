#!/usr/bin/env python3
"""fluffychat-3997 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B 6-8.
Forward thread reply to same room: buggy keeps m.relates_to m.thread,
fixed/website strip it. Fresh room+root+thread-reply seeded per arm."""
import os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from matrix_common import fresh_room, send, messages, find_by_body
from common import USER, PASS

PORT, WEB_PORT, SERVER = 12800, 12801, "parity.local"
APP_URL = f"http://10.0.2.2:{PORT}"
BODY = "parity thread reply 3997"
_state = {}

def seed(tag="explore"):
    # unique room per arm (element-1506 51745956223 contamination)
    name = f"Parity 3997 {tag}"
    cu, cb, room = fresh_room(PORT, SERVER, name)
    root = send(cu, room, "parity root 3997")
    reply = send(cb, room, BODY, {"m.relates_to": {
        "rel_type": "m.thread", "event_id": root, "is_falling_back": True,
        "m.in_reply_to": {"event_id": root}}})
    _state.update(cu=cu, room=room, root=root, reply=reply, room_name=name)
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
    tap_any([], [_state["room_name"]], tag + "-room"); time.sleep(3); dump(tag + "-room-open")
    # open thread on root, long-press the thread reply, Forward to same room
    if not try_tap([], ["1 reply", "replies", "Thread", "View thread"], tag + "-thread"):
        long_press_text("parity root 3997", tag + "-root-lp")
        try_tap([], ["Reply in thread", "Thread"], tag + "-thread2")
    time.sleep(2); dump(tag + "-thread-open")
    long_press_text(BODY, tag + "-reply-lp")
    r = dump(tag + "-reply-lp-menu")
    if exact_nodes(r, "One of your devices is not verified"):
        # 51752846666: banner covers bottom Forward button; X dismiss
        adb("shell", "input", "tap", "970", "2230"); time.sleep(2)
        dump(tag + "-unverified-dismissed")
    tap_any([], ["Forward"], tag + "-forward"); time.sleep(2); dump(tag + "-fwd-dialog")
    dump(tag + "-before-save")
    tap_any([], [_state["room_name"]], tag + "-fwd-room"); time.sleep(2)
    dump(tag + "-fwd-preview")
    tap_any(["send"], ["Send", "Forward", "Next", "Done"], tag + "-send")
    time.sleep(3); r = dump(tag + "-fwd-confirm")
    # 51746518981: "Forward one message?" dialog needs Forward tap
    if exact_nodes(r, "Forward one message?") or exact_nodes(r, "Forward"):
        try_tap([], ["Forward"], tag + "-fwd-confirm-tap")
        time.sleep(4)
    dump(tag + "-after-save")

def setup_fluffy(tag):
    """51736268063: setup_matrix refilled homeserver forever; Fluffy
    homeserver is a tappable list entry, then username/password."""
    for step in range(20):
        r = dump(f"{tag}-fl-step{step}"); r = dismiss_dialogs(r, tag)
        flat = " ".join((x[0] or "") + " " + (x[1] or "") for x in texts(r))
        print("FL", step, texts(r), flush=True)
        if "isn't responding" in flat:
            print("fl: ANR dialog, tapping Wait", flush=True)
            try_tap([], ["Wait"], tag + "-fl-anr-wait")
            time.sleep(4); continue
        if _state.get("room_name", "Parity 3997") in flat:
            print("fl: room list reached", flush=True); return
        edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
        if edits and "password" in flat.lower():
            # username first edit, password second (labels in dump)
            set_field(["username", "user", "matrix id"],
                      ["Username", "User", "Matrix ID"], USER, tag + "-fl-user")
            set_field(["password"], ["Password"], PASS, tag + "-fl-pass")
            hide_kb(); dump(tag + "-fl-filled")
            tap_any(["login", "sign_in"],
                    ["Login", "Sign in", "Log in", "Continue"], tag + "-fl-submit")
            time.sleep(10); continue
        if edits and ("homeserver" in flat.lower() or "matrix.org" in flat):
            # entry already showing our URL? tap it
            entry = [n for n in nodes(r)
                     if APP_URL in (n.get("content-desc") or "")]
            if entry:
                # 51740138767 screenshot: entry auto-selected, big
                # Continue button at bottom (540,2230)
                print("fl: select entry row then Continue", flush=True)
                adb("shell", "input", "tap", "400", "640"); time.sleep(2)
                dump(tag + "-fl-entry-tapped")
                adb("shell", "input", "tap", "540", "2230")
                time.sleep(8); continue
            set_field(["homeserver", "server", "url"],
                      ["Homeserver", "Server", "URL"], APP_URL, tag + "-fl-server")
            hide_kb(); time.sleep(2)
            r2 = dump(tag + "-fl-server-filled")
            print("FL SERVER FILLED", texts(r2), flush=True)
            entry = [n for n in nodes(r2)
                     if APP_URL in (n.get("content-desc") or "")]
            if entry:
                adb("shell", "input", "tap", "400", "640"); time.sleep(2)
                dump(tag + "-fl-entry-tapped2")
                adb("shell", "input", "tap", "540", "2230")
                time.sleep(8)
            else:
                try_tap([], ["Continue", "Next", "Login", "Sign in"],
                        tag + "-fl-server-next")
                time.sleep(5)
            continue
        if "Restore Crypto Identity" in flat:
            # 51750728126 buggy-2: repeat login asks verify; Close skips
            print("fl: restore crypto, tapping Close", flush=True)
            try_tap([], ["Close"], tag + "-fl-restore-close")
            time.sleep(4); continue
        acted = False
        for lab in ["Sign in", "Log in", "Login", "I already have an account",
                    "Continue", "Next", "Skip", "Not now", "Start"]:
            if exact_nodes(r, lab):
                print("fl advancing via", lab, flush=True)
                try_tap([], [lab], tag + "-fl-advance")
                time.sleep(4); acted = True; break
        if acted:
            continue
        if not texts(r):
            time.sleep(5); continue
        raise RuntimeError(f"fluffy setup gate step {step} ui={texts(r)}")
    raise RuntimeError("fluffy setup gate: room never visible")

def arm(apk, tag, second=False):
    before = seed(tag); print(tag, "before", before, flush=True)
    pkg = install_discover(apk, tag, "chat.fluffy.fluffychat")
    launch(pkg, tag)
    setup_fluffy(tag); time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(3)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
