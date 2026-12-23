#!/usr/bin/env python3
"""jellyfin-565 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B 7-9.
External MPV: play to 5:00 stop, resume to 6:00 stop. Buggy resume ~11:00
(sum), fixed/website ~6:00. HARD gate: subtitle-bearing fixture."""
import os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from jellyfin_common import auth, ensure_item, userdata, reset_userdata

PORT = 12803
APP_URL = f"http://10.0.2.2:{PORT}"
ITEM = os.environ.get("PARITY_ITEM", "Parity Movie")
_state = {}

def seed():
    # 20min subtitle fixture + Movies library seed (was: empty volume)
    c, uid, item = ensure_item(PORT, "jellyfin-565", ITEM, 1200,
                               subtitles=True)
    _state.update(c=c, uid=uid, item=item["Id"])
    reset_userdata(c, uid, item["Id"])
    return get()

def get():
    raw = userdata(_state["c"], _state["uid"], _state["item"])
    ms = raw.get("resume_ms") or 0
    print("raw userdata", raw, flush=True)
    bucket = ("6min" if 300000 <= ms <= 450000 else
              "sum-11min" if 570000 <= ms <= 780000 else f"other-{int(ms)}")
    return {"resume_bucket": bucket}

def companion(tag):
    apk = os.environ.get("COMPANION_APK", "")
    if apk and not os.path.exists(apk): apk = ""  # workflow sets env always
    if not apk:
        raise RuntimeError("companion gate: COMPANION_APK=MPV 2022-07-30 x86_64")
    install_discover(apk, tag + "-mpv", "is.xyz.mpv")
    dump(tag + "-mpv-installed")

def play_stop(tag, seek_label):
    tap_any([], [ITEM], tag + "-item"); time.sleep(3); dump(tag + "-item-open")
    tap_any([], ["Play", "Resume"], tag + "-play"); time.sleep(6)
    dump(tag + "-playing")  # external MPV foreground (explore-lock controls)
    # seek via MPV UI to target, play briefly, back/stop
    try_tap([], [seek_label], tag + "-seek")
    time.sleep(5); dump(tag + "-before-save")
    back(); time.sleep(4); dump(tag + "-after-save")

def do_task(tag, second=False):
    # external-player setting is setup (explore: Settings>Playback)
    play_stop(tag + "-first", "5:00")
    time.sleep(3); print(tag, "mid", get(), flush=True)
    play_stop(tag + "-second", "6:00")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    companion(tag)
    pkg = install_discover(apk, tag, "")
    launch(pkg, tag)
    setup_server_login(tag, APP_URL); time.sleep(6); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
