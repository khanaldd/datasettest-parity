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
    for _i in range(6):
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

def do_task(tag, second=False):
    for _ci in range(6):  # late account Name dialog
        r = dump(tag + "-pre-task")
        if [n for n in nodes(r) if (n.get("text") or "") == "Confirm"]:
            tap_any([], ["Confirm"], tag + "-name-confirm2")
            time.sleep(6); break
        time.sleep(4)
    # Setup ends in account settings; back out to home feed list.
    # Setup ends in settings; restart app to land on feed page.
    adb("shell", "am", "force-stop", "me.ash.reader"); time.sleep(2)
    adb("shell", "monkey", "-p", "me.ash.reader", "-c",
        "android.intent.category.LAUNCHER", "1"); time.sleep(8)
    r = dump(tag + "-nav-home")
    for _ri in range(3):
        txts = [(n.get("text") or "") for n in nodes(r)]
        if "Parity" in txts or "Parity Feed" in txts:
            break
        adb("shell", "input", "tap", "1006", "212"); time.sleep(3)
        swipe("down", tag + "-pull-refresh")
        time.sleep(7); r = dump(tag + "-nav-home2")
    r = dump(tag + "-nav-check")
    if [n for n in nodes(r) if "nexuslauncher" in (n.get("resource-id") or "")]:
        adb("shell","monkey","-p","me.ash.reader","-c","android.intent.category.LAUNCHER","1"); time.sleep(6)
        dump(tag + "-relaunched")
    if not try_tap([], ["Feeds", "Groups", "Subscriptions"], tag + "-feeds"):
        dump(tag + "-home")
    time.sleep(2); dump(tag + "-feeds-open")
    tap_any([], ["All", "Parity"] if second else ["Parity", "All"], tag + "-category"); time.sleep(3)
    dump(tag + "-category-open")
    # Category page shows Mark All as Read directly (51792150640);
    # tapping feed row opens an article instead.
    dump(tag + "-before-save")
    if not try_tap([], ["Mark All as Read", "Mark all as read"],
                   tag + "-mark-all"):
        tap_any(["more", "menu", "overflow", "mark"],
                ["More options", "Mark as read"], tag + "-mark-menu")
        time.sleep(2); dump(tag + "-mark-menu-open")
        tap_any([], ["Mark All as Read", "Mark all as read"],
                tag + "-mark-all2")  # BUG STEP
    time.sleep(3)
    # Mark All opens time-range sheet; tap its Mark All as Read.
    try_tap([], ["Mark All as Read", "Mark all as read"],
            tag + "-mark-all-sheet")
    time.sleep(4); dump(tag + "-after-save")
    # Sync back to server: pull-refresh on category page, wait.
    swipe("down", tag + "-refresh"); time.sleep(8)
    dump(tag + "-refreshed")
    back(); time.sleep(2)
    swipe("down", tag + "-refresh2"); time.sleep(8)
    dump(tag + "-refreshed2")

def compose_account_setup(tag, url, user, password):
    """ReadYou account form coord taps (51738602266 fields: server
    y~1083, username y~1297, password y~1490; set_field dumps ANR
    51742790292). Hide keyboard between fields so layout shifts
    back before next tap; verify filled dump at end."""
    r = dump(tag + "-account-form"); print("ACCOUNT FORM", texts(r), flush=True)
    lab = [n for n in nodes(r) if (n.get("text") or "") == "Username"]
    uy = center(lab[0])[1] if lab else 1297
    # Tap each label from a fresh dump: keyboard shifts layout
    # -410px (51750225323), tab inserts literal \t in compose.
    for name, lab, val in [("server", "Server URL", url),
                           ("user", "Username", user),
                           ("pass", "Password", password)]:
        r = dump(tag + "-field-" + name)
        hit = [n for n in nodes(r) if (n.get("text") or "") == lab]
        if hit:
            x, y = center(hit[0])
            adb("shell", "input", "tap", "500", str(y + 60))
        else:
            adb("shell", "input", "tap", "500", str(uy - 214))
        time.sleep(1.5)
        adb("shell", "input", "keyevent", "KEYCODE_CTRL_A"); time.sleep(0.4)
        adb("shell", "input", "keyevent", "KEYCODE_DEL"); time.sleep(0.4)
        type_value(val); time.sleep(0.8)
        print("FIELD TYPED", tag, name, len(val), flush=True)
    adb("shell", "input", "keyevent", "KEYCODE_BACK"); time.sleep(1.5)
    r = dump(tag + "-account-filled"); print("ACCOUNT FILLED", texts(r), flush=True)
    if not try_tap([], ["Add", "Save", "Log in", "Login", "Sign in", "Done"],
                   tag + "-account-add"):
        adb("shell", "input", "tap", "825", "1682")
    for _ci in range(4):  # account Name dialog may lag sync
        time.sleep(6); r = dump(tag + "-account-added")
        if [n for n in nodes(r) if (n.get("text") or "") == "Confirm"]:
            tap_any([], ["Confirm"], tag + "-name-confirm")
            time.sleep(8); dump(tag + "-account-confirmed"); break

def readyou_setup(tag, url, user, password):
    """Welcome terms Agree (51304065653) -> account type -> generic setup."""
    for step in range(18):
        r = dump(tag + f"-welcome{step}"); print("WELCOME", texts(r), flush=True)
        r = _common.dismiss_dialogs(r, tag)
        if [n for n in nodes(r) if "EditText" in n.get("class", "")]:
            break
        acted = False
        for lab in ["Don’t allow", "Don't allow", "Allow", "Agree", "Fever", "Add accounts", "Add account", "Self-Hosted", "Services", "Accounts", "Settings", "Next", "Continue", "Sign in", "Log in"]:
            hit = [n for n in nodes(r) if (n.get("text") or "") == lab
                   or (n.get("content-desc") or "") == lab]
            if hit:
                print("readyou onboarding via", lab, flush=True)
                if lab not in ("FreshRSS","Fever","Add accounts","Add account"): tap_node(hit[0])
                else:
                    _x,_y=center(hit[0]); adb("shell","input","tap","700",str(_y))
                time.sleep(2.5); acted = True; break
        if not acted:
            time.sleep(3)
    compose_account_setup(tag, url, user, password)

_arm_count = [0]
def _arm_once(apk, tag, second=False):
    _arm_count[0] += 1
    if _arm_count[0] > 1:
        # Emulator degrades after ~3 ReadYou arms (ANR/Welcome loops
        # 51839004685, 51851351272, 51857009072); reboot between arms.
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
    adb("shell","pm","grant",pkg,"android.permission.POST_NOTIFICATIONS")
    adb("shell","pm","grant",pkg,"android.permission.POST_NOTIFICATIONS")
    launch(pkg, tag)
    readyou_setup(tag, APP_URL + "/fever/", FEVER_USER, FEVER_PASS)
    time.sleep(6); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

def arm(apk, tag, second=False):
    # Retry only on harness exception (ANR/Welcome launch flake); a
    # completed arm result is never re-rolled. Seed resets server
    # state and install is fresh each attempt.
    last = None
    for attempt in range(1, 6):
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
