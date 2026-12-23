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
    # 51307578431: WebView nodes bounds [0,0][0,0]; poster at
    # (182,1470) on home. Coordinate tap, then Play/Resume.
    adb("shell", "input", "tap", "182", "1470"); time.sleep(3)
    r = dump(tag + "-item-open"); print("ITEM OPEN", texts(r), flush=True)
    # detail Play icon (365,1210) 51309760095 screenshot
    adb("shell", "input", "tap", "365", "1210")
    time.sleep(4)
    r = dump(tag + "-chooser"); print("JF CHOOSER", texts(r), flush=True)
    if exact_nodes(r, "Open with"):
        adb("shell", "input", "tap", "165", "1925"); time.sleep(1)
        adb("shell", "input", "tap", "742", "2245"); time.sleep(5)
    r = dump(tag + "-playing")
    print("JF PLAYING", texts(r), flush=True)
    if exact_nodes(r, "Got it"):
        adb("shell", "input", "tap", "1542", "527"); time.sleep(2)
    # MPV controls: tap centre (landscape 2400x1080), dump seek UI
    adb("shell", "input", "tap", "1200", "540"); time.sleep(2)
    r = dump(tag + "-controls"); print("JF CONTROLS", texts(r), flush=True)
    # seek via MPV UI to target, play briefly, back/stop
    try_tap([], [seek_label], tag + "-seek")
    time.sleep(5); dump(tag + "-before-save")
    back(); time.sleep(4); dump(tag + "-after-save")

def external_player(tag):
    adb("shell", "input", "tap", "1015", "205"); time.sleep(3)
    r = dump(tag + "-avatar"); print("JF AVATAR", texts(r), flush=True)
    # avatar opens Settings list directly (51312754011 screenshot):
    # Client Settings row ~(250,1395), Playback ~(200,1105)
    adb("shell", "input", "tap", "250", "1395"); time.sleep(3)
    r = dump(tag + "-client-settings")
    print("JF CLIENT SETTINGS", texts(r), flush=True)
    # Video player type row (300,900) -> External player (51315419597)
    adb("shell", "input", "tap", "300", "900"); time.sleep(3)
    r = dump(tag + "-player-type"); print("JF PLAYER TYPE", texts(r), flush=True)
    adb("shell", "input", "tap", "160", "1455"); time.sleep(1)
    dump(tag + "-extplayer-selected")
    adb("shell", "input", "tap", "895", "1645"); time.sleep(3)
    r = dump(tag + "-extplayer"); print("JF EXTPLAYER", texts(r), flush=True)
    # back to home
    for _ in range(4):
        back(); time.sleep(2)
        r = dump(tag + "-home-back")
        if find(r, substr="Latest") or find(r, substr="My Media"):
            break
    print("JF HOME BACK", texts(r), flush=True)

def do_task(tag, second=False):
    external_player(tag)
    # external-player setting is setup (explore: Settings>Playback)
    play_stop(tag + "-first", "5:00")
    time.sleep(3); print(tag, "mid", get(), flush=True)
    play_stop(tag + "-second", "6:00")

def setup_jellyfin(tag):
    """51304702393: host_input -> CONNECT -> battery snackbar (never
    tap its OK: opens Settings) -> WebView sign-in txtManualName /
    txtManualPassword -> Sign in."""
    r = dump(tag + "-jf-setup0"); print("JF SETUP", texts(r), flush=True)
    r = dismiss_dialogs(r, tag)
    set_field(["host_input"], ["Host"], APP_URL, tag + "-jf-host")
    hide_kb()
    tap_any(["connect_button"], ["CONNECT", "Connect"], tag + "-jf-connect")
    for i in range(10):
        time.sleep(3)
        r = dump(f"{tag}-jf-signin{i}")
        print("JF SIGNIN", i, texts(r), flush=True)
        if find(r, rid="txtManualName") or exact_nodes(r, "Please sign in"):
            break
    try:
        set_field_by_rid("txtManualName", USER, tag + "-jf-user")
    except Exception as e:
        print("txtManualName miss", e, flush=True)
        set_field(["txtManualName", "user"], ["User:"], USER, tag + "-jf-user2")
    try:
        set_field_by_rid("txtManualPassword", PASS, tag + "-jf-pass")
    except Exception as e:
        print("txtManualPassword miss", e, flush=True)
        set_field(["txtManualPassword", "password"], ["Password:"], PASS,
                  tag + "-jf-pass2")
    hide_kb(); dump(tag + "-jf-filled")
    tap_any([], ["Sign in"], tag + "-jf-signin-btn")
    for i in range(10):
        time.sleep(4)
        r = dump(f"{tag}-jf-after{i}")
        print("JF AFTER", i, texts(r), flush=True)
        if exact_nodes(r, ITEM) or find(r, substr="Movies"):
            return r
        if exact_nodes(r, "Please sign in") and i >= 4:
            raise RuntimeError(f"jellyfin login gate ui={texts(r)}")
    return r


def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    companion(tag)
    pkg = install_discover(apk, tag, "")
    launch(pkg, tag)
    setup_jellyfin(tag); time.sleep(6); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
