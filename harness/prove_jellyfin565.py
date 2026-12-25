#!/usr/bin/env python3
"""jellyfin-565 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B 7-9.
External MPV: play to 5:00 stop, resume to 6:00 stop. Buggy resume ~11:00
(sum), fixed/website ~6:00. HARD gate: subtitle-bearing fixture."""
import os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from jellyfin_common import auth, ensure_item, userdata, reset_userdata
import common as _common
_orig_dismiss = _common.dismiss_dialogs
def _dismiss_anr(r, tag, rounds=5):
    for _i in range(6):
        title = " ".join((n.get("text") or "") for n in nodes(r)
                         if (n.get("resource-id") or "").endswith("alertTitle"))
        if "isn't responding" not in title and "keeps stopping" not in title:
            break
        rid = "aerr_close" if ("Launcher" in title or "System UI" in title
                               or "keeps stopping" in title) else "aerr_wait"
        hit = [n for n in nodes(r) if (n.get("resource-id") or "").endswith(rid)]
        if not hit: break
        print("dismissing ANR", title, rid, tag, flush=True)
        tap_node(hit[0]); time.sleep(4); r = dump(tag + "-anr")
    try: return _orig_dismiss(r, tag, rounds=rounds)
    except Exception as e:
        print("dismiss race ignored", e, flush=True); return r
_common.dismiss_dialogs = _dismiss_anr
dismiss_dialogs = _dismiss_anr

PORT = 12803
APP_URL = f"http://10.0.2.2:{PORT}"
ITEM = os.environ.get("PARITY_ITEM", "Parity Movie")
_state = {}

def seed():
    # 20min subtitle fixture + Movies library seed (was: empty volume)
    c, uid, item = ensure_item(PORT, "jellyfin-565", ITEM, 1200,
                               subtitles=True)
    _state.update(c=c, uid=uid, item=item["Id"])
    # CONT2B1 51756057940: seek works, mid 318s after 377s (right).
    # Subtitle not selected -> DirectPlay, no transcode offset, no
    # sum bug. Report user had subtitles on: seed SubtitleMode
    # Always (user setting) so subtitle stream is selected.
    # 10.7.7: GET /Users/{id}/Configuration is 405 (51758143951);
    # config object is embedded in GET /Users/{id}.
    code, _u = c.json("GET", f"/Users/{uid}")
    cfg = _u.get("Configuration") if isinstance(_u, dict) else None
    if isinstance(cfg, dict):
        cfg["SubtitleMode"] = "Always"
        cfg["RememberSubtitleSelections"] = True
        cfg["SubtitleLanguagePreference"] = "eng"
        print("jf subtitle config", c.json(
            "POST", f"/Users/{uid}/Configuration", cfg)[0], flush=True)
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
    frac = 0.25 if seek_label == "5:00" else 0.30
    adb("shell", "input", "tap", "182", "1470"); time.sleep(3)
    r = dump(tag + "-item-open"); print("ITEM OPEN", texts(r), flush=True)
    # CONT2B1: explicitly select subtitle track (dropdown ~1585)
    if exact_nodes(r, "Subtitles"):
        adb("shell", "input", "tap", "600", "1585"); time.sleep(2)
        r = dump(tag + "-subtitle-menu")
        print("SUBTITLE MENU", texts(r), flush=True)
        if not try_tap([], ["English - Default", "English", "Eng - Default"],
                       tag + "-subtitle-pick"):
            adb("shell", "input", "tap", "600", "1700"); time.sleep(1)
            dump(tag + "-subtitle-picked")
    adb("shell", "input", "tap", "365", "1210")
    time.sleep(4)
    r = dump(tag + "-chooser"); print("JF CHOOSER", texts(r), flush=True)
    if exact_nodes(r, "Open with mpv"):
        # second chooser: Open with mpv / Just once / Always
        try_tap([], ["Always"], tag + "-chooser-always"); time.sleep(5)
    elif exact_nodes(r, "Open with"):
        adb("shell", "input", "tap", "165", "1925"); time.sleep(1)
        r = dump(tag + "-chooser2"); print("JF CHOOSER2", texts(r), flush=True)
        if not try_tap([], ["Always"], tag + "-chooser-always2"):
            adb("shell", "input", "tap", "943", "2245")
        time.sleep(5)
    r = dump(tag + "-playing")
    print("JF PLAYING", texts(r), flush=True)
    if exact_nodes(r, "Got it"):
        adb("shell", "input", "tap", "1542", "527"); time.sleep(2)
    time.sleep(3)
    # MPV OSD: tap centre shows controls; seekbar along bottom.
    # 51737604274 seek label never existed, position stayed 0.
    # CONT2B1: swipe-drag never seeked (51746981676 frame counter
    # 15->28s, resume 0; Jellyfin min-resume ~300s so 0 saved).
    # Tap OSD up, quick screencap (uiautomator dump too slow, OSD
    # fades), then tap seekbar AT target x on each plausible row;
    # same-x taps are idempotent if one row hits.
    import subprocess as _sp
    def shot(nm):
        with open(f"{os.environ.get('EVIDENCE_DIR','evidence')}/{nm}.png","wb") as f:
            f.write(_sp.run(["adb","exec-out","screencap","-p"],capture_output=True).stdout)
    adb("shell", "input", "tap", "1200", "540"); time.sleep(0.8)
    shot(tag + "-osd")
    # 51751988184 OSD shot: seekbar y~820, x 340..2220, time labels
    # 00:11 / 19:59. Earlier rows 900+ hit buttons row, no seek.
    sx = int(340 + 1880 * frac)
    # center tap toggles OSD: do NOT re-tap center (51753986145).
    adb("shell", "input", "swipe", "340", "820", str(sx), "820", "800")
    time.sleep(1.5); shot(tag + "-seek-drag")
    print("JF SEEK drag to", sx, frac, flush=True)
    adb("shell", "input", "tap", str(sx), "820"); time.sleep(1.5)
    shot(tag + "-seek-820")
    print("JF SEEK tap", sx, 820, frac, flush=True)
    dump(tag + "-seeked")
    # resume if seek paused, play a few seconds, then back/stop
    adb("shell", "input", "tap", "1200", "540"); time.sleep(6)
    dump(tag + "-before-save")
    back(); time.sleep(5); dump(tag + "-after-save")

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
    # 51734049227: set_field/hide_kb back() exited WebView to launcher.
    # Coordinate taps from signin XML: user [34,739][1047,847],
    # password [34,970][1047,1075], Sign In [34,1296][1047,1419].
    # Keyboard may resize WebView; re-dump and tap by rid when present.
    def fill_coord(rid, x, y, val, nm):
        r = dump(tag + "-" + nm + "-probe")
        hit = [n for n in nodes(r) if (n.get("resource-id") or "") == rid]
        if hit:
            tap_node(hit[0])
        else:
            adb("shell", "input", "tap", str(x), str(y))
        time.sleep(1); clear_field()
        adb("shell", "input", "text", str(val).replace(" ", "%s"))
        time.sleep(1); dump(tag + "-" + nm)
    fill_coord("txtManualName", 540, 793, USER, "jf-user")
    fill_coord("txtManualPassword", 540, 1022, PASS, "jf-pass")
    r = dump(tag + "-jf-filled")
    print("JF FILLED", texts(r), flush=True)
    if not try_tap([], ["Sign In", "Sign in"], tag + "-jf-signin-btn"):
        adb("shell", "input", "tap", "540", "1357"); time.sleep(2)
        dump(tag + "-jf-signin-coord")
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
