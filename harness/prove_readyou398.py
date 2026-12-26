#!/usr/bin/env python3
"""readyou-398 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B 7.
Bug: Fever Mark All as Read leaves A/B/C unread on Miniflux server.
Right: all read. Seed category Parity + feed-fixture feed, reset unread.
Fever creds env FEVER_USER/FEVER_PASS (made-up defaults, never printed).
Gate: Fever integration enable route + feed-fixture fetch at explore."""
import os, sys, time, base64
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403

# TeamD: ANR dialog ("X isn't responding", aerr_wait) ate qbit108 full
# 51299026755 / opentasks829 51299088243. Patch common.dismiss_dialogs
# (used by launch/tap_any/set_field/setup) to tap Wait first.
import common as _common
_orig_dismiss_dialogs = _common.dismiss_dialogs
def _dismiss_anr(r, tag, rounds=5):
    for _i in range(2):
        title = " ".join((n.get("text") or "") for n in nodes(r)
                         if (n.get("resource-id") or "").endswith("alertTitle"))
        if "isn't responding" not in title and "keeps stopping" not in title:
            break
        # Launcher/SystemUI ANR: Close app is safe and unblocks the app.
        # App ANR: Wait (never Close, that kills the arm).
        rid = "aerr_close" if ("Launcher" in title or "System UI" in title
                               or "keeps stopping" in title) else "aerr_wait"
        hit = [n for n in nodes(r) if (n.get("resource-id") or "").endswith(rid)]
        if not hit:
            break
        print("dismissing ANR dialog", title, "via", rid, "at", tag, flush=True)
        tap_node(hit[0]); time.sleep(4); r = dump(tag + "-anr-wait")
    try:
        return _orig_dismiss_dialogs(r, tag, rounds=rounds)
    except Exception as e:
        print("dismiss race ignored", e, flush=True)
        return r
_common.dismiss_dialogs = _dismiss_anr
from api import Client, wait_health

PORT, PKG = 12507, "me.ash.reader"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
FEVER_USER = os.environ.get("FEVER_USER", USER)
FEVER_PASS = os.environ.get("FEVER_PASS", PASS)
_client, _feed, _cat = None, None, None

def client():
    global _client
    if _client:
        return _client
    c = Client(BASE); wait_health(c, "/", want=(200, 302))
    c.headers["Authorization"] = "Basic " + base64.b64encode(
        f"{USER}:{PASS}".encode()).decode()  # memory only
    _client = c
    return c

def seed():
    global _feed, _cat
    c = client()
    code, me = c.json("GET", "/v1/me")
    print("me", code, {k: me.get(k) for k in ("id", "username")}
          if isinstance(me, dict) else me, flush=True)
    if code != 200:
        raise RuntimeError(f"miniflux auth gate {code}")
    # Fever integration: try user update shapes; explore gate if rejected
    uid = me.get("id")
    for body in ({"fever_username": FEVER_USER,
                  "fever_password": FEVER_PASS},
                 {"integrations": {"fever_enabled": True,
                                   "fever_username": FEVER_USER,
                                   "fever_password": FEVER_PASS}}):
        print("fever enable try", list(body),
              c.json("PUT", f"/v1/users/{uid}", body)[0], flush=True)
    # API user-update ignores fever_* (51757209376: No user found
    # with this API key); set integrations row directly in postgres.
    import subprocess, hashlib
    token = hashlib.md5(f"{FEVER_USER}:{FEVER_PASS}".encode()).hexdigest()
    ps = subprocess.run(["docker", "ps", "--filter",
                         "ancestor=postgres:15.3-alpine",
                         "--format", "{{.Names}}"],
                        capture_output=True, text=True)
    for name in ps.stdout.split():
        sql = ("INSERT INTO integrations (user_id, fever_enabled, "
               "fever_username, fever_token) VALUES "
               f"({uid}, true, '{FEVER_USER}', '{token}') "
               "ON CONFLICT (user_id) DO UPDATE SET "
               "fever_enabled=true, "
               f"fever_username='{FEVER_USER}', fever_token='{token}'")
        r = subprocess.run(["docker", "exec", name, "psql", "-U",
                            "miniflux", "-d", "miniflux", "-c", sql],
                           capture_output=True, text=True)
        print("fever db", name, r.returncode, r.stdout.strip()[-80:],
              r.stderr.strip()[-160:], flush=True)
    code, me2 = c.json("GET", "/v1/me")
    integ = (me2.get("integrations") or {}) if isinstance(me2, dict) else {}
    print("fever integ", {k: (bool(v) if "pass" in k or "token" in k else v)
          for k, v in integ.items() if "fever" in k}, flush=True)
    code, cats = c.json("GET", "/v1/categories")
    cat = [x for x in cats if x.get("title") == "Parity"] \
        if isinstance(cats, list) else []
    if not cat:
        code, cat1 = c.json("POST", "/v1/categories", {"title": "Parity"})
        cat = [cat1] if isinstance(cat1, dict) else []
    _cat = cat[0].get("id") if cat else None
    code, feeds = c.json("GET", "/v1/feeds")
    feed = [f for f in feeds if "parity" in (f.get("feed_url") or "")]
    if not feed:
        code, out = c.json("POST", "/v1/feeds",
                           {"feed_url": "http://feed-fixture/parity.xml",
                            "category_id": _cat})
        print("create feed", code, str(out)[:300], flush=True)
        code, feeds = c.json("GET", "/v1/feeds")
        feed = [f for f in feeds if "parity" in (f.get("feed_url") or "")]
    _feed = feed[0].get("id") if feed else None
    print("cat/feed", _cat, _feed, flush=True)
    if not _feed:
        raise RuntimeError("seed gate: feed not created (fixture fetch?)")
    print("refresh", c.req("PUT", f"/v1/feeds/{_feed}/refresh")[0],
          flush=True)
    time.sleep(3)
    state = _entries()
    ids = [e["id"] for e in state]
    if len(ids) < 3:
        raise RuntimeError(f"seed gate: entries {state}")
    print("reset unread", c.json("PUT", "/v1/entries",
          {"entry_ids": ids, "status": "unread"})[0], flush=True)
    return get()

def _entries():
    c = client()
    code, out = c.json(
        "GET", f"/v1/entries?feed_id={_feed}&limit=50") if _feed else (0, {})
    rows = out.get("entries", []) if isinstance(out, dict) else []
    entries = [{"id": e.get("id"), "title": e.get("title"),
                "status": e.get("status")} for e in rows
               if (e.get("title") or "").startswith("Parity")]
    return sorted(entries, key=lambda e: e["title"] or "")

def get():
    entries = _entries(); print("readyou398 entries", entries, flush=True)
    st = [e["status"] for e in entries if e["title"] in
          ("Parity A", "Parity B", "Parity C")]
    if len(st) == 3 and all(s == "read" for s in st):
        return {"entries": "Parity A/B/C read"}
    if len(st) == 3 and all(s == "unread" for s in st):
        return {"entries": "Parity A/B/C unread"}
    return {"entries": f"Parity statuses {st}"}


# --- Launch/onboarding robustness (CONTINUE-2D-RETRY) ---
# Failure mode in ~15 full attempts (best 51863594643 buggy3/3 wrong
# fixed3/3 right, second-route died): ReadYou Welcome/Agree loop and
# ANR during account-add. Agree is a checkbox toggle: blind retaps
# every 2.5s uncheck it. ANR "Wait" tapped 6x in a row blocked Add,
# setup never persisted, do_task then wandered on Welcome until the
# category tap failed. Fix: tap once, poll for the transition,
# verify account-add persisted, fast-fail/recover on Welcome.
# All of this is harness setup/recovery, not counted journey steps;
# the locked journey is unchanged (12 steps incl login).

def _labels(r):
    out = []
    for n in nodes(r):
        for v in (n.get("text") or "", n.get("content-desc") or ""):
            if v:
                out.append(v)
    return out

def _has(r, *labs):
    s = set(_labels(r))
    return any(l in s for l in labs)

def _is_welcome(r):
    return _has(r, "Welcome") and _has(r, "Agree")

def _is_anr(r):
    t = " ".join(_labels(r))
    return "isn't responding" in t or "keeps stopping" in t

def _is_form(r):
    return _has(r, "Username") and _has(r, "Password") and \
        any("EditText" in n.get("class", "") for n in nodes(r))

def _is_home(r):
    # Feed home after login: category/feed rows or All/Archived header.
    return _has(r, "Parity", "Parity Feed") or \
        (_has(r, "Feeds") and _has(r, "All"))

def _clear_anr(r, tag):
    """Tap Wait (app) / Close (launcher) once; return True if ANR seen."""
    if not _is_anr(r):
        return False
    title = " ".join(_labels(r))
    rid = "aerr_close" if ("Launcher" in title or "System UI" in title
                           or "keeps stopping" in title) else "aerr_wait"
    hit = [n for n in nodes(r)
           if (n.get("resource-id") or "").endswith(rid)]
    if hit:
        print("ANR clear via", rid, "at", tag, flush=True)
        tap_node(hit[0]); time.sleep(6)
    return True

def _poll(tag, pred, timeout=30, interval=3):
    """Dump/poll until pred(r); clears ANR once per poll. Returns
    (root, ok). Prints only compact label sets, not full UI dumps."""
    deadline = time.time() + timeout
    r = dump(tag)
    while True:
        if pred(r):
            return r, True
        if time.time() >= deadline:
            print("poll timeout", tag, sorted(set(_labels(r)))[:14],
                  flush=True)
            return r, False
        if _clear_anr(r, tag):
            r = dump(tag + "-poll")
            continue
        time.sleep(interval)
        r = dump(tag + "-poll")

def _tap_label(r, lab, x=None):
    hit = [n for n in nodes(r) if (n.get("text") or "") == lab
           or (n.get("content-desc") or "") == lab]
    if not hit:
        return False
    # Prefer clickable / larger row node over a small label.
    def area(n):
        try:
            a, b = n.get("bounds", "").strip("[]").split("][")
            x1, y1 = map(int, a.split(",")); x2, y2 = map(int, b.split(","))
            return (x2 - x1) * (y2 - y1)
        except Exception:
            return 0
    hit.sort(key=lambda n: (n.get("clickable") != "true", -area(n)))
    if x is None:
        tap_node(hit[0])
    else:
        adb("shell", "input", "tap", str(x), str(center(hit[0])[1]))
        time.sleep(1.2)
    return True

def _harden(pkg):
    """Harness device setup (not journey steps): hide ANR/crash
    dialogs so a slow main thread cannot eat taps, pre-grant every
    requested runtime permission, keep CPU awake/active."""
    for args in (("settings", "put", "secure", "anr_show_background", "0"),
                 ("settings", "put", "global", "window_animation_scale", "0"),
                 ("settings", "put", "global", "transition_animation_scale", "0"),
                 ("settings", "put", "global", "animator_duration_scale", "0"),
                 ("svc", "power", "stayon", "true"),
                 ("wm", "dismiss-keyguard"),
                 ("cmd", "deviceidle", "whitelist", "+" + pkg),
                 ("am", "set-standby-bucket", pkg, "active")):
        adb("shell", *args)
    out = adb("shell", "dumpsys", "package", pkg).stdout
    import re as _re
    perms = sorted(set(_re.findall(r"android\.permission\.[A-Z_]+", out)))
    for p in perms:
        adb("shell", "pm", "grant", pkg, p)
    print("hardened", pkg, "perms granted tried", len(perms), flush=True)

def _relaunch(tag):
    adb("shell", "am", "force-stop", PKG); time.sleep(2)
    adb("shell", "monkey", "-p", PKG, "-c",
        "android.intent.category.LAUNCHER", "1"); time.sleep(5)
    return dump(tag + "-relaunched")

def do_task(tag, second=False, recovered=False):
    # Late account Name dialog may still appear after setup.
    r, ok = _poll(tag + "-pre-task",
                  lambda r: _has(r, "Confirm") or _is_home(r)
                  or _is_welcome(r), timeout=15)
    if _has(r, "Confirm"):
        _tap_label(r, "Confirm"); time.sleep(5)
    # Restart app to land on feed page; poll, don't assume.
    _relaunch(tag)
    r, ok = _poll(tag + "-nav-home",
                  lambda r: _has(r, "Parity", "Parity Feed")
                  or _is_welcome(r) or _has(r, "Confirm"), timeout=45)
    if _has(r, "Confirm"):
        _tap_label(r, "Confirm"); time.sleep(5)
        r, ok = _poll(tag + "-nav-home2",
                      lambda r: _has(r, "Parity", "Parity Feed")
                      or _is_welcome(r), timeout=30)
    if _is_welcome(r):
        # Account setup did not persist (ANR kill). Recover once by
        # redoing login setup in-arm; else fast-fail for arm retry
        # instead of wandering Welcome for minutes.
        if recovered:
            raise RuntimeError(f"{tag} Welcome after recovery; "
                               "setup did not persist")
        print(tag, "Welcome in do_task; redoing setup once", flush=True)
        readyou_setup(tag + "-recover", APP_URL + "/fever/",
                      FEVER_USER, FEVER_PASS)
        return do_task(tag, second=second, recovered=True)
    for _si in range(4):
        if _has(r, "Parity", "Parity Feed") or _is_welcome(r):
            break
        print(tag, "sync refresh try", _si + 1, flush=True)
        if not _tap_label(r, "Refresh"):
            adb("shell", "input", "tap", "1006", "212")
        time.sleep(3)
        swipe("down", tag + "-pull-refresh"); time.sleep(6)
        r, ok = _poll(tag + "-nav-home3",
                      lambda r: _has(r, "Parity", "Parity Feed")
                      or _is_welcome(r), timeout=25)
    if not _has(r, "Parity", "Parity Feed"):
        if not _has(r, "Parity", "Parity Feed") and not recovered:
            print(tag, "no Parity home; redoing setup once", flush=True)
            readyou_setup(tag + "-recover", APP_URL + "/fever/",
                          FEVER_USER, FEVER_PASS)
            return do_task(tag, second=second, recovered=True)
        if not _has(r, "Parity", "Parity Feed"):
            raise RuntimeError(f"{tag} no feed home after restart "
                               f"ui={sorted(set(_labels(r)))[:14]}")
    # Feeds header tap only if category rows are collapsed; when
    # Parity/All is already visible it is not a journey step
    # (locked journey = 12 incl login, no padding taps).
    if not _has(r, "Parity", "All"):
        try_tap([], ["Feeds", "Groups", "Subscriptions"], tag + "-feeds")
        time.sleep(2)
    dump(tag + "-feeds-open")
    # Category: Parity (primary) / All (second route). Poll first.
    want = "All" if second else "Parity"
    r, ok = _poll(tag + "-category-probe",
                  lambda r: _has(r, want), timeout=30)
    if not ok:
        swipe("down", tag + "-category-refresh"); time.sleep(6)
        r, ok = _poll(tag + "-category-probe2",
                      lambda r: _has(r, want), timeout=30)
    if not ok:
        raise RuntimeError(f"{tag} category {want} absent "
                           f"ui={sorted(set(_labels(r)))[:14]}")
    tap_any([], [want], tag + "-category"); time.sleep(3)
    dump(tag + "-category-open")
    # Category page shows Mark All as Read directly; tapping the
    # feed row opens an article instead.
    dump(tag + "-before-save")
    r, ok = _poll(tag + "-mark-probe",
                  lambda r: _has(r, "Mark All as Read",
                                 "Mark all as read"), timeout=20)
    if not try_tap([], ["Mark All as Read", "Mark all as read"],
                   tag + "-mark-all"):
        tap_any(["more", "menu", "overflow", "mark"],
                ["More options", "Mark as read"], tag + "-mark-menu")
        time.sleep(2); dump(tag + "-mark-menu-open")
        tap_any([], ["Mark All as Read", "Mark all as read"],
                tag + "-mark-all2")  # BUG STEP
    time.sleep(3)
    # Mark All opens time-range sheet; tap its Mark All as Read.
    r, ok = _poll(tag + "-sheet-probe",
                  lambda r: _has(r, "7d", "Mark All as Read"),
                  timeout=15)
    try_tap([], ["Mark All as Read", "Mark all as read"],
            tag + "-mark-all-sheet")
    time.sleep(4); dump(tag + "-after-save")
    # Sync back to server: pull-refresh, wait, back, refresh again.
    swipe("down", tag + "-refresh"); time.sleep(8)
    dump(tag + "-refreshed")
    back(); time.sleep(2)
    swipe("down", tag + "-refresh2"); time.sleep(8)
    dump(tag + "-refreshed2")

def compose_account_setup(tag, url, user, password):
    """ReadYou Fever form: tap each label from a fresh dump (keyboard
    shifts layout), verify filled values survive any ANR, tap Add
    once, then poll until login demonstrably persisted (Confirm
    dialog or feed home). Raise fast if back on Welcome/form."""
    r, ok = _poll(tag + "-account-form", _is_form, timeout=40)
    print("ACCOUNT FORM", sorted(set(_labels(r)))[:14], flush=True)
    if not ok:
        raise RuntimeError(f"{tag} account form never appeared "
                           f"ui={sorted(set(_labels(r)))[:14]}")
    for name, lab, val in [("server", "Server URL", url),
                           ("user", "Username", user),
                           ("pass", "Password", password)]:
        r = dump(tag + "-field-" + name)
        _clear_anr(r, tag)
        hit = [n for n in nodes(r) if (n.get("text") or "") == lab]
        if hit:
            adb("shell", "input", "tap", "500",
                str(center(hit[0])[1] + 60))
        else:
            # Server field has no label until filled; geometry is
            # Username-label y minus one field pitch (51738602266).
            ulab = [n for n in nodes(r)
                    if (n.get("text") or "") == "Username"]
            uy = center(ulab[0])[1] if ulab else 1297
            adb("shell", "input", "tap", "500", str(uy - 214))
        time.sleep(1.5)
        adb("shell", "input", "keycombination", "113", "29")
        time.sleep(0.4)
        adb("shell", "input", "keyevent", "KEYCODE_DEL"); time.sleep(0.4)
        type_value(val); time.sleep(0.8)
        print("FIELD TYPED", tag, name, len(val), flush=True)
    adb("shell", "input", "keyevent", "KEYCODE_BACK"); time.sleep(1.5)
    # Wait out any ANR and verify the server URL is still in the form
    # before tapping Add (previously Add taps hit the ANR dialog).
    r, ok = _poll(tag + "-account-filled",
                  lambda r: _has(r, "Add") and
                  any("10.0.2.2" in l for l in _labels(r)), timeout=60)
    print("ACCOUNT FILLED", sorted(set(_labels(r)))[:14], flush=True)
    if _is_welcome(r) or not ok:
        raise RuntimeError(f"{tag} account form lost before Add "
                           f"ui={sorted(set(_labels(r)))[:14]}")
    if not _tap_label(r, "Add"):
        adb("shell", "input", "tap", "825", "1682")
    print(tag, "account Add tapped; polling for persist", flush=True)
    # Poll for Confirm / feed home; clear ANR Wait as needed. A
    # return to Welcome or the empty form means login did not stick.
    deadline = time.time() + 100
    while time.time() < deadline:
        time.sleep(4)
        r = dump(tag + "-account-added")
        if _clear_anr(r, tag):
            continue
        if _has(r, "Confirm"):
            _tap_label(r, "Confirm"); time.sleep(6)
            r, ok = _poll(tag + "-account-confirmed",
                          lambda r: _is_home(r) or _has(r, "Settings"),
                          timeout=45)
            print(tag, "account confirmed home=", _is_home(r),
                  flush=True)
            return
        if _is_home(r):
            print(tag, "account added; feed home visible", flush=True)
            return
        if _is_welcome(r):
            raise RuntimeError(f"{tag} Welcome after account Add; "
                               "login did not persist")
    # No Confirm/home but also no Welcome/form: sync may still be
    # running; do_task restart+poll is the arbiter.
    print(tag, "account Add poll inconclusive ui=",
          sorted(set(_labels(r)))[:14], flush=True)
    if _has(r, "Sync") and _has(r, "Back"):
        _tap_label(r, "Back"); time.sleep(4)
    if _is_form(r):
        raise RuntimeError(f"{tag} still on account form after Add")

def readyou_setup(tag, url, user, password):
    """Welcome Agree -> Settings -> Accounts -> Add accounts ->
    Fever -> form. Tap each screen once and poll for the transition
    (Agree is a checkbox: retapping toggles it back off). If feed
    home with Parity is already showing, login already persisted."""
    # (screen predicate, label to tap, tap x or None)
    steps = [
        (_is_welcome, "Agree", None),
        (lambda r: _has(r, "Fever") and _has(r, "Self-Hosted", "Services"),
         "Fever", 700),
        (lambda r: _has(r, "Add accounts") and _has(r, "Accounts")
         and not _has(r, "Self-Hosted"), "Add accounts", 700),
        (lambda r: _has(r, "Accounts") and _has(r, "Color & style"),
         "Accounts", None),
        (lambda r: _has(r, "Settings") and _has(r, "Feeds", "All")
         and not _has(r, "Accounts"), "Settings", None),
    ]
    deadline = time.time() + 300
    taps = {}
    while time.time() < deadline:
        r = dump(tag + "-setup")
        if _clear_anr(r, tag):
            continue
        if _is_form(r):
            compose_account_setup(tag, url, user, password)
            return
        if _is_home(r) and _has(r, "Parity", "Parity Feed"):
            print(tag, "setup: already logged in (Parity home)",
                  flush=True)
            return
        acted = False
        for pred, lab, x in steps:
            if pred(r) and _has(r, lab):
                if taps.get(lab, 0) >= 4:
                    raise RuntimeError(
                        f"{tag} onboarding stuck at {lab} "
                        f"ui={sorted(set(_labels(r)))[:14]}")
                print("readyou onboarding via", lab,
                      "tap", taps.get(lab, 0) + 1, flush=True)
                _tap_label(r, lab, x=x)
                taps[lab] = taps.get(lab, 0) + 1
                acted = True
                # Poll for transition; do NOT retap while waiting.
                sig = set(_labels(r))
                _poll(tag + "-after-" + lab.replace(" ", "-"),
                      lambda r2: set(_labels(r2)) != sig
                      or _is_form(r2) or _is_home(r2), timeout=25)
                break
        if acted:
            continue
        # Permission prompt / unknown / launcher: deny, relaunch, wait.
        if _has(r, "Don't allow", "Don’t allow"):
            _tap_label(r, "Don't allow") or \
                _tap_label(r, "Don’t allow")
            time.sleep(2); continue
        if not _labels(r) or any("nexuslauncher" in
                                 (n.get("resource-id") or "")
                                 for n in nodes(r)):
            print(tag, "setup: empty/launcher; relaunch", flush=True)
            _relaunch(tag); continue
        print(tag, "setup: unknown screen, waiting",
              sorted(set(_labels(r)))[:14], flush=True)
        time.sleep(4)
    raise RuntimeError(f"{tag} onboarding deadline exceeded")

_arm_count = [0]
def _arm_once(apk, tag, second=False):
    _arm_count[0] += 1
    if _arm_count[0] > 1:
        # Emulator degrades after ~3 ReadYou arms; reboot between arms.
        print("rebooting emulator before", tag, flush=True)
        adb("reboot")
        adb("wait-for-device")
        for _i in range(60):
            time.sleep(5)
            if "1" in adb("shell", "getprop",
                          "sys.boot_completed").stdout:
                break
        time.sleep(10)
        adb("shell", "wm", "dismiss-keyguard"); time.sleep(3)
    before = seed(); print(tag, "before", before, flush=True)
    pkg = install_discover(apk, tag, PKG)
    _harden(pkg)
    for _li in range(4):
        adb("shell", "monkey", "-p", pkg, "-c",
            "android.intent.category.LAUNCHER", "1"); time.sleep(6)
        r, ok = _poll(tag + "-launch",
                      lambda r: bool(_labels(r)), timeout=40)
        print(tag, "launch try", _li + 1, "ui=",
              sorted(set(_labels(r)))[:10], flush=True)
        if ok and not _is_anr(r):
            break
        _clear_anr(r, tag)
        adb("shell", "am", "force-stop", pkg); time.sleep(2)
        if _li == 2:
            adb("shell", "pm", "clear", pkg); _harden(pkg)
    else:
        raise RuntimeError(f"{tag} launch empty UI after 4 tries")
    try:
        readyou_setup(tag, APP_URL + "/fever/", FEVER_USER, FEVER_PASS)
    except Exception as e:
        # Arm-level restart once before burning a whole arm retry
        # (reboot+reinstall+reseed): fresh process, same install.
        print(tag, "setup failed, restart app and redo setup:", e,
              flush=True)
        _harden(pkg)
        _relaunch(tag)
        readyou_setup(tag + "-setup2", APP_URL + "/fever/",
                      FEVER_USER, FEVER_PASS)
    time.sleep(4); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

def arm(apk, tag, second=False):
    # Retry only on harness exception (ANR/Welcome launch flake); a
    # completed arm result is never re-rolled. Seed resets server
    # state and install is fresh each attempt.
    last = None
    for attempt in range(1, 7):
        try:
            return _arm_once(apk, tag, second=second)
        except Exception as e:
            last = e
            print(f"ARM RETRY {tag} attempt {attempt} failed: {e}",
                  flush=True)
            time.sleep(5)
    raise last

if __name__ == "__main__":
    run_main(arm)
