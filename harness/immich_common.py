"""Immich login for TeamA (26280/4691/8670).
51301741728 screenshot: Flutter semantics expose only the focused
EditText, so generic set_field overwrote Email with the password.
Locked flow: server field -> Next -> tap Email field by coordinates
relative to Login button -> type email -> Tab -> type password ->
hide kb -> Login. ANR dialog ('isn't responding', 51301719478)
dismissed via Wait. Made-up account only."""
import time
from common import *  # noqa: F401,F403


def _anr_wait(r, tag):
    if exact_nodes(r, "Wait") and find(r, substr="isn't responding"):
        tap_any([], ["Wait"], tag + "-anr-wait"); time.sleep(5)
        return dump(tag + "-anr-after")
    return r


def setup_immich(tag, app_url, email):
    r = dump(tag + "-immich-setup0"); print("IMMICH SETUP", texts(r), flush=True)
    r = dismiss_dialogs(r, tag); r = _anr_wait(r, tag)
    # server screen: single EditText + Next (may need a tap first)
    for step in range(6):
        r = dump(f"{tag}-immich-server{step}")
        r = dismiss_dialogs(r, tag); r = _anr_wait(r, tag)
        edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
        print("IMMICH SERVER", step, texts(r), flush=True)
        if edits and (edits[0].get("text") or "") == app_url:
            break
        if edits:
            try:
                set_field(["server", "url"], ["Server URL", "Server", "URL"],
                          app_url, tag + "-immich-server-field")
            except Exception as e:
                print("immich server set_field miss", e, flush=True)
                tap_node(edits[0]); time.sleep(1)
                clear_field(); type_value(app_url)
            break
        # no field yet: tap centre of screen / Next area to reveal
        if exact_nodes(r, "Next"):
            adb("shell", "input", "tap", "540", "980"); time.sleep(2)
        else:
            time.sleep(3)
    hide_kb()
    r = dump(tag + "-immich-server-filled")
    print("IMMICH SERVER FILLED", texts(r), flush=True)
    nxt = exact_nodes(r, "Next")
    if nxt:
        x, y = center(nxt[0])
        adb("shell", "input", "tap", str(x), str(y))
    else:
        tap_any([], ["Next"], tag + "-immich-next")
    time.sleep(5)
    r = dump(tag + "-immich-creds"); r = _anr_wait(r, tag)
    print("IMMICH CREDS", texts(r), flush=True)
    login = exact_nodes(r, "Login")
    if not login:
        raise RuntimeError(f"immich creds gate: no Login ui={texts(r)}")
    ly = center(login[0])[1]
    # Email field centre ~347px above Login centre (51301741728:
    # Login centre 1369, Email [949,1096] centre 1022).
    adb("shell", "input", "tap", "540", str(ly - 347)); time.sleep(1.5)
    dump(tag + "-immich-email-focus")
    type_value(email); time.sleep(1)
    r = dump(tag + "-immich-email-typed")
    print("IMMICH EMAIL TYPED", texts(r), flush=True)
    adb("shell", "input", "keyevent", "KEYCODE_TAB"); time.sleep(1)
    dump(tag + "-immich-pass-focus")
    type_value(PASS); time.sleep(1)
    dump(tag + "-immich-pass-typed")  # value not printed by us
    hide_kb(); time.sleep(1)
    r = dump(tag + "-immich-creds-filled"); r = _anr_wait(r, tag)
    print("IMMICH CREDS FILLED", texts(r), flush=True)
    tap_any([], ["Login"], tag + "-immich-login")
    for i in range(16):
        time.sleep(4)
        r = dump(f"{tag}-immich-after{i}"); r = dismiss_dialogs(r, tag)
        r = _anr_wait(r, tag)
        print("IMMICH AFTER", i, texts(r), flush=True)
        t = " ".join((x[0] or "") + " " + (x[1] or "") for x in texts(r))
        if "Invalid Email" in t or "Incorrect" in t:
            raise RuntimeError(f"immich login rejected ui={texts(r)}")
        if find(r, substr="isn't responding"):
            r = _anr_wait(r, tag); continue
        if exact_nodes(r, "Login") and i in (5, 10):
            tap_any([], ["Login"], tag + "-immich-login-retry")
            continue
        if not exact_nodes(r, "Login"):
            return r
    raise RuntimeError(f"immich login gate: still on login ui={texts(r)}")
