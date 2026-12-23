#!/usr/bin/env python3
"""findroid-406 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B 6-9.
Download ~60min item, finish offline, go online/sync, wait >=11min:
buggy Played=true + position>0, fixed/website position=0."""
import os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from jellyfin_common import auth, ensure_item, userdata, reset_userdata

PORT = 12808
APP_URL = f"http://10.0.2.2:{PORT}"
ITEM = os.environ.get("PARITY_ITEM", "Parity Movie")
WAIT_S = int(os.environ.get("PARITY_WAIT_S", "660"))
_state = {}

def seed():
    # ~60min fixture (load-bearing runtime) + Movies library seed
    c, uid, item = ensure_item(PORT, "findroid-406", ITEM, 3600)
    _state.update(c=c, uid=uid, item=item["Id"])
    reset_userdata(c, uid, item["Id"])
    return get()

def get():
    raw = userdata(_state["c"], _state["uid"], _state["item"])
    print("raw userdata", raw, flush=True)
    return {"Played": raw.get("Played"),
            "position_positive": bool(raw.get("PlaybackPositionTicks"))}

def do_task(tag, second=False):
    tap_any([], [ITEM], tag + "-item"); time.sleep(3); dump(tag + "-item-open")
    tap_any([], ["Download"], tag + "-download"); time.sleep(10)
    dump(tag + "-downloaded")
    # offline mode (settings nav in ceiling; airplane-mode route = second)
    if second:
        adb("shell", "cmd", "connectivity", "airplane-mode", "enable")
    else:
        try_tap([], ["Offline mode", "Offline"], tag + "-offline")
    time.sleep(2); dump(tag + "-offline-on")
    tap_any([], [ITEM], tag + "-dl-item"); time.sleep(2)
    tap_any([], ["Play"], tag + "-play"); time.sleep(6); dump(tag + "-playing")
    # seek near end and let it finish (51301684881: Played stayed
    # false, position>0 - single swipe insufficient)
    r0 = dump(tag + "-playing0")
    if exact_nodes(r0, "Got it"):
        adb("shell", "input", "tap", "1542", "527"); time.sleep(2)
    adb("shell", "input", "tap", "1200", "540"); time.sleep(2)
    r = dump(tag + "-controls"); print("FINDROID CONTROLS", texts(r), flush=True)
    for i in range(8):
        swipe("right", f"{tag}-seek{i}"); time.sleep(3)
        r = dump(f"{tag}-seek{i}")
        print("FINDROID SEEK", i, texts(r), flush=True)
    time.sleep(15); dump(tag + "-before-save")
    back(); time.sleep(3); dump(tag + "-finished")
    if second:
        adb("shell", "cmd", "connectivity", "airplane-mode", "disable")
    else:
        try_tap([], ["Offline mode", "Offline", "Online"], tag + "-online")
    time.sleep(10); dump(tag + "-after-save")
    print(f"waiting {WAIT_S}s post-sync (idle timer gate)", flush=True)
    time.sleep(WAIT_S); dump(tag + "-waited")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    pkg = install_discover(apk, tag, "dev.jdtech.jellyfin")
    launch(pkg, tag)
    setup_server_login(tag, APP_URL); time.sleep(6); dump(tag + "-ready")
    do_task(tag, second=second)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
