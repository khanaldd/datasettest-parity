#!/usr/bin/env python3
"""qbitcontroller-254 prove harness (LOCAL PREP ONLY, not run).
Bug: qBitController 2.1.0 RSS rule "Don't create subfolder" sends
torrentContentLayout=null; fixed 2.2.0 + WebUI send "NoSubfolder".
Check: GET /api/v2/rss/rules -> parity-rule layout (torrentContentLayout or
torrentParams.content_layout mirror, both printed at seed).
  wrong {"layout": null, "present": true}  right {"layout": "NoSubfolder", ...}
Seed via API: RSS processing+auto-download on, category parity-cat, feed
ParityFeed (unroutable local fixture URL; rule save needs no fetch), delete
prior parity-rule. qBittorrent 4.6.7 auth (4.6.1+ dropped admin/adminadmin):
compose bind-mounts docker/config/qBittorrent.conf seeding admin/<made-up
default> PBKDF2 hash; fallback parses the random temporary password from
`docker logs parity-qbit254` ("...temporary password is provided for this
session: <pw>"), then setPreferences normalizes to QBIT_USER/QBIT_PASS.
Failed-login ban (default 5) => each candidate tried at most once, temp
password first; never loop-hammer (explore-51275926036 burned 90 tries
because the old regex captured the word "is").
Explore-first: every screen dumped; label/rid/desc fallbacks per step."""
import os, sys, json, time, re, subprocess, urllib.request, urllib.parse, urllib.error, http.cookiejar
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403  (install/launch/tap_any/set_field/USER/PASS)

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

PORT = 12200
BASE = f"http://127.0.0.1:{PORT}"
PKG = "dev.bartuzen.qbitcontroller"
CONTAINER = "parity-qbit254"
QUSER = os.environ.get("QBIT_USER", "admin")
QPASS = os.environ.get("QBIT_PASS", PASS)  # made-up; set on server at seed
CONFIG_PASS = "parity-madeup-pass-123"  # made-up; hash seeded in docker/config/qBittorrent.conf (= common.py default)
_cj = http.cookiejar.CookieJar()
_op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(_cj))

def api(path, data=None):
    req = urllib.request.Request(BASE + path,
        data=urllib.parse.urlencode(data).encode() if data is not None else None,
        headers={"Referer": BASE + "/", "Origin": BASE})
    with _op.open(req, timeout=20) as r:
        body = r.read().decode(errors="replace")
    try: return json.loads(body)
    except Exception: return body

def _try_login(user, pw, label):
    """True=ok, False=definitive auth failure, None=server not reachable yet.
    Password itself is never printed."""
    try:
        r = api("/api/v2/auth/login", {"username": user, "password": pw})
        print("login try", label, user, r, flush=True)
        return "Ok" in str(r)
    except urllib.error.HTTPError as e:
        print("login try fail", label, user, e, flush=True); return False
    except Exception as e:
        print("login try conn-fail", label, user, e, flush=True); return None

def _temp_passwords():
    """Random temp passwords from container log, newest last. Exact 4.6.7
    line: 'A temporary password is provided for this session: <pw>'.
    (Old regex r"temporary password[^\\w]*(\\w+)" captured 'is'.)"""
    try:
        logs = subprocess.run(["docker", "logs", CONTAINER],
                              capture_output=True, text=True, timeout=15)
        text = logs.stdout + logs.stderr
    except Exception as e:
        print("docker logs fail", e, flush=True); return []
    m = re.findall(r"temporary password is provided for this session:\s*(\S+)", text)
    if not m:
        m = re.findall(r"temporary password[^:\n]*:\s*(\S+)", text, re.I)
    print("temp-password candidates in log:", len(m), flush=True)
    return m

def _normalize():
    """Set made-up QUSER/QPASS + relax CSRF/host checks, then verify."""
    api("/api/v2/app/setPreferences", {"json": json.dumps({
        "web_ui_username": QUSER, "web_ui_password": QPASS,
        "web_ui_csrf_protection_enabled": False,
        "web_ui_host_header_validation_enabled": False})})
    if _try_login(QUSER, QPASS, "verify-normalized") is not True:
        raise RuntimeError("qBittorrent login worked but setPreferences "
                           "normalization to made-up QBIT_USER/QBIT_PASS "
                           "did not verify (see login tries)")

def login():
    tried = set()  # definitive failures; do not retry (auth-fail ban)
    for _round in range(30):  # wait for server/log, not for auth retries
        temps = _temp_passwords()
        cands = [("admin", pw, "temp-password") for pw in temps[-1:]]
        cands += [("admin", CONFIG_PASS, "config-seeded"),
                  (QUSER, QPASS, "env-or-normalized"),
                  ("admin", QPASS, "admin-env-pass"),
                  ("admin", "adminadmin", "pre-4.6.1-default")]
        seen, pending = set(), False
        for user, pw, label in cands:
            if (user, pw) in seen or (user, pw) in tried:
                continue
            seen.add((user, pw))
            r = _try_login(user, pw, label)
            if r is True:
                _normalize(); return
            if r is False:
                tried.add((user, pw))
            else:
                pending = True  # conn fail: retry next round
        if not pending and temps:
            break  # temp pw existed and every candidate definitively failed
        if not pending and _round >= 2:
            break  # server up, no temp pw (config seeded), all failed
        time.sleep(2)
    raise RuntimeError("qBittorrent login failed (config-seeded/temp-password/"
                       "env/default all failed; see login tries)")

def seed():
    login()
    api("/api/v2/app/setPreferences", {"json": json.dumps({
        "rss_processing_enabled": True, "rss_auto_downloading_enabled": True,
        "web_ui_csrf_protection_enabled": False,
        "web_ui_host_header_validation_enabled": False})})
    print("removeRule", api("/api/v2/rss/removeRule", {"ruleName": "parity-rule"}), flush=True)
    cats = api("/api/v2/torrents/categories") or {}
    if "parity-cat" not in cats:
        print("createCategory", api("/api/v2/torrents/createCategory",
              {"category": "parity-cat", "savePath": "/downloads/parity-cat"}), flush=True)
    feeds = api("/api/v2/rss/items", {"withData": "false"}) or {}
    print("feeds before", list(feeds) if isinstance(feeds, dict) else feeds, flush=True)
    if not (isinstance(feeds, dict) and "ParityFeed" in feeds):
        print("addFeed", api("/api/v2/rss/addFeed",
              {"url": "http://127.0.0.1:9/parity-feed.xml", "path": "ParityFeed"}), flush=True)
    time.sleep(1)
    print("seed rules", api("/api/v2/rss/rules"), flush=True)
    return get()

def get():
    rules = api("/api/v2/rss/rules") or {}
    rule = rules.get("parity-rule") if isinstance(rules, dict) else None
    print("rule raw", json.dumps(rule)[:2000], flush=True)
    if not rule:
        return {"layout": None, "present": False}
    layout = rule.get("torrentContentLayout")
    if layout is None:
        layout = (rule.get("torrentParams") or {}).get("content_layout")
    print("rule fields", {k: rule.get(k) for k in
          ("enabled", "mustContain", "mustNotContain", "affectedFeeds")},
          "category", (rule.get("torrentParams") or {}).get("category", rule.get("assignedCategory")),
          flush=True)
    return {"layout": layout, "present": True}

def wait_get(timeout=40):
    t0 = time.time()
    while time.time() - t0 < timeout:
        g = get()
        if g["present"]: return g
        time.sleep(2)
    return get()

def setup_server(tag):
    # Explore 51278326512: the 2.1.0 Add Server form is Compose with
    # ONE URL field (Name / URL / Username / Password; examples
    # '192.168.1.20:8080', 'https://example.com') and desc-only
    # Advanced Settings / Save icons. There is no Host or Port
    # field: the old Host/Port set_fields missed their labels and
    # the edits[0] fallback overwrote Name with 10.0.2.2 then 12200,
    # URL stayed empty ('This field is required.'), the save tap
    # substring-matched the 'Add Server' title instead of desc Save,
    # and do_task then hunted for an RSS overflow on the form.
    r = dump(tag + "-setup0"); print("SETUP UI", texts(r), flush=True)
    if dismiss_permission_dialog(r, tag):
        r = dump(tag + "-setup0b")
    if not [n for n in nodes(r) if "EditText" in n.get("class", "")]:
        tap_any([], ["Add Server", "Add server"], tag + "-add-server")
        time.sleep(2)
    set_field([], ["Name"], "parity", tag + "-name")
    set_field([], ["URL"], f"http://10.0.2.2:{PORT}", tag + "-url")
    set_field([], ["Username"], QUSER, tag + "-user")
    set_field([], ["Password"], QPASS, tag + "-pass")
    hide_kb()
    r = dump(tag + "-setup-filled"); print("SETUP FILLED", texts(r), flush=True)
    vals = [(n.get("text") or "") for n in nodes(r) if "EditText" in n.get("class", "")]
    if "parity" not in vals or not any("10.0.2.2" in v and str(PORT) in v for v in vals):
        raise RuntimeError(f"qbit254 setup fields wrong before Save: {vals} ui={texts(r)}")
    tap_any([], ["Save"], tag + "-save-server")  # desc-only icon, exact-desc phase
    for i in range(8):
        time.sleep(3)
        r = dump(tag + f"-after-setup{i}"); print("AFTER SETUP", texts(r), flush=True)
        if dismiss_permission_dialog(r, tag):
            continue
        t = " ".join((x[0] or "") for x in texts(r))
        if "Add Server" in t and ("This field is required" in t or "Server Information" in t):
            raise RuntimeError("qbit254 still on Add Server form after Save "
                               f"(URL rejected?): {t[:400]} ui={texts(r)}")
        if "Server Information" not in t:
            return
    raise RuntimeError(f"qbit254 setup never left the server form ui={texts(r)}")

def pick_dropdown(field_labels, option_labels, tag):
    tap_any([], field_labels, tag + "-open")
    time.sleep(1.5); r = dump(tag + "-options"); print("OPTIONS", texts(r), flush=True)
    tap_any([], option_labels, tag + "-pick")
    time.sleep(1.2); dump(tag + "-picked")

def do_task(tag, second=False):
    # Fail at setup, not here: never hunt for RSS/overflow on the
    # Add Server form (explore 51278326512 died exactly there).
    r = dump(tag + "-task0"); print("TASK0 UI", texts(r), flush=True)
    if dismiss_permission_dialog(r, tag):
        r = dump(tag + "-task0b")
    t = " ".join((x[0] or "") for x in texts(r))
    if "Server Information" in t:
        raise RuntimeError(f"qbit254 do_task reached on server form ui={texts(r)}")
    tap_any([], ["RSS"], tag + "-rss-tab")
    time.sleep(2); dump(tag + "-rss")
    # Rules entry: round4 51280922353 RSS screen top icons are desc
    # Add / Refresh All / 'RSS Downloader' -- that last icon IS the
    # rules entry (no Rules label, no More-options overflow exists).
    if not try_tap([], ["RSS Downloader", "Rules", "RSS rules",
                        "Download rules", "RSS Rules"], tag + "-rules"):
        if not try_tap([], ["More options"], tag + "-overflow"):
            r = dump(tag + "-rss-norules")
            raise RuntimeError(f"qbit254 no RSS Downloader/Rules entry on RSS screen ui={texts(r)}")
        time.sleep(1.2); dump(tag + "-rss-menu")
        tap_any([], ["Rules", "RSS rules", "Download rules"], tag + "-rules-menu")
    time.sleep(2); dump(tag + "-rules-list")
    tap_any(["fab", "add_rule", "add"], ["Create Rule", "Add rule", "New rule", "Add", "+"], tag + "-add-rule")
    time.sleep(1.5)
    set_field(["name", "rule_name"], ["Rule name", "Name"], "parity-rule", tag + "-rule-name")
    tap_any([], ["Create", "OK", "Add", "Save"], tag + "-create")
    time.sleep(2); dump(tag + "-editor")
    try:
        toggle_near("Enabled", True, tag + "-enabled")
    except Exception as e:
        print("enabled toggle miss (may default on)", e, flush=True)
    def fields():
        set_field(["must_contain"], ["Must contain"], "parity-release", tag + "-must")
        set_field(["must_not_contain"], ["Must not contain"], "sample", tag + "-mustnot")
    def selects():
        pick_dropdown(["Category"], ["parity-cat"], tag + "-cat")
        try: scroll_to("Content Layout", tag + "-layout-scroll")
        except Exception as e: print("layout scroll miss", e, flush=True)
        pick_dropdown(["Torrent Content Layout", "Torrent content layout", "Content Layout", "Content layout", "Layout"],
                      ["Don't create subfolder", "Don’t create subfolder",
                       "No subfolder", "Don't create a subfolder"], tag + "-layout")
    if second:  # alt route: selects before text fields
        selects(); fields()
    else:
        fields(); selects()
    # Apply to seeded feed checkbox.
    hide_kb(); r = scroll_to("ParityFeed", tag + "-feed-scroll", tries=12)
    print("FEED UI", texts(r), flush=True)
    try:
        toggle_near("ParityFeed", True, tag + "-feed")
    except Exception as e:
        print("feed toggle miss, tapping feed row", e, flush=True)
        tap_any([], ["ParityFeed"], tag + "-feed-row")
    dump(tag + "-before-save")
    # back() discards edits; Save Rule icon top-right (51325252912)
    if not try_tap(["save", "fab", "done"], ["Save Rule", "Save", "OK", "Done"], tag + "-save"):
        print("save not present; rule may already be in list", flush=True)
    time.sleep(4); dump(tag + "-after-save")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    install(PKG, apk); launch(PKG, tag); setup_server(tag); do_task(tag, second=second)
    after = wait_get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
