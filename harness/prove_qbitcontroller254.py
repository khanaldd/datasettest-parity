#!/usr/bin/env python3
"""qbitcontroller-254 prove harness (LOCAL PREP ONLY, not run).
Bug: qBitController 2.1.0 RSS rule "Don't create subfolder" sends
torrentContentLayout=null; fixed 2.2.0 + WebUI send "NoSubfolder".
Check: GET /api/v2/rss/rules -> parity-rule layout (torrentContentLayout or
torrentParams.content_layout mirror, both printed at seed).
  wrong {"layout": null, "present": true}  right {"layout": "NoSubfolder", ...}
Seed via API: RSS processing+auto-download on, category parity-cat, feed
ParityFeed (unroutable local fixture URL; rule save needs no fetch), delete
prior parity-rule. qBittorrent 4.6.7 auth: env QBIT_USER/QBIT_PASS, else
admin/adminadmin, else temp password from `docker logs parity-qbit254`,
then setPreferences to made-up parity pass so app login is deterministic.
Explore-first: every screen dumped; label/rid/desc fallbacks per step."""
import os, sys, json, time, re, subprocess, urllib.request, urllib.parse, http.cookiejar
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403  (install/launch/tap_any/set_field/USER/PASS)

PORT = 12200
BASE = f"http://127.0.0.1:{PORT}"
PKG = "dev.bartuzen.qbitcontroller"
CONTAINER = "parity-qbit254"
QUSER = os.environ.get("QBIT_USER", "admin")
QPASS = os.environ.get("QBIT_PASS", PASS)  # made-up; set on server at seed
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

def _try_login(user, pw):
    try:
        r = api("/api/v2/auth/login", {"username": user, "password": pw})
        print("login try", user, r, flush=True)
        return "Ok" in str(r)
    except Exception as e:
        print("login try fail", user, e, flush=True); return False

def login():
    for i in range(30):
        if _try_login(QUSER, QPASS) or _try_login("admin", "adminadmin"):
            # Normalize to made-up credentials for the app arm.
            try:
                api("/api/v2/app/setPreferences", {"json": json.dumps({
                    "web_ui_username": QUSER, "web_ui_password": QPASS,
                    "web_ui_csrf_protection_enabled": False,
                    "web_ui_host_header_validation_enabled": False})})
            except Exception as e:
                print("setPreferences creds fail (explore: check key)", e, flush=True)
            return
        # 4.6.1+ temp password is printed in container log.
        try:
            logs = subprocess.run(["docker", "logs", CONTAINER],
                                  capture_output=True, text=True, timeout=15)
            m = re.findall(r"temporary password[^\w]*(\w+)", logs.stdout + logs.stderr, re.I)
            print("temp-password candidates in log:", len(m), flush=True)
            if m and _try_login("admin", m[-1]):
                api("/api/v2/app/setPreferences", {"json": json.dumps({
                    "web_ui_username": QUSER, "web_ui_password": QPASS,
                    "web_ui_csrf_protection_enabled": False,
                    "web_ui_host_header_validation_enabled": False})})
                return
        except Exception as e:
            print("docker logs fail", e, flush=True)
        time.sleep(2)
    raise RuntimeError("qBittorrent login failed (env/default/temp-password all failed)")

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
    r = dump(tag + "-setup0"); print("SETUP UI", texts(r), flush=True)
    if not [n for n in nodes(r) if "EditText" in n.get("class", "")]:
        tap_any(["fab", "add_server", "add"], ["Add server", "Add", "+"], tag + "-add-server")
        time.sleep(2)
    set_field(["name"], ["Name"], "parity", tag + "-name")
    set_field(["host", "address", "ip", "url"], ["Host", "Address", "IP", "URL", "Server"],
              "10.0.2.2", tag + "-host")
    set_field(["port"], ["Port"], str(PORT), tag + "-port")
    set_field(["username", "user"], ["Username", "User"], QUSER, tag + "-user")
    set_field(["password"], ["Password"], QPASS, tag + "-pass")
    back()
    tap_any(["save", "fab", "done"], ["Save", "Add", "Connect", "Done", "OK"], tag + "-save-server")
    time.sleep(5)
    r = dump(tag + "-after-setup"); print("AFTER SETUP", texts(r), flush=True)

def pick_dropdown(field_labels, option_labels, tag):
    tap_any([], field_labels, tag + "-open")
    time.sleep(1.5); r = dump(tag + "-options"); print("OPTIONS", texts(r), flush=True)
    tap_any([], option_labels, tag + "-pick")
    time.sleep(1.2); dump(tag + "-picked")

def do_task(tag, second=False):
    tap_any([], ["RSS"], tag + "-rss-tab")
    time.sleep(2); dump(tag + "-rss")
    # Rules icon: desc/label fallbacks; explore dump shows actual desc.
    if not try_tap(["rules", "rss_rules"], ["Rules", "RSS rules", "Download rules"], tag + "-rules"):
        tap_any([], ["More options"], tag + "-overflow")
        tap_any([], ["Rules", "RSS rules", "Download rules"], tag + "-rules-menu")
    time.sleep(2); dump(tag + "-rules-list")
    tap_any(["fab", "add_rule", "add"], ["Add rule", "New rule", "Add", "+"], tag + "-add-rule")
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
        pick_dropdown(["Torrent content layout", "Content layout", "Layout"],
                      ["Don't create subfolder", "Don’t create subfolder",
                       "No subfolder", "Don't create a subfolder"], tag + "-layout")
    if second:  # alt route: selects before text fields
        selects(); fields()
    else:
        fields(); selects()
    # Apply to seeded feed checkbox.
    r = scroll_to("ParityFeed", tag + "-feed-scroll")
    print("FEED UI", texts(r), flush=True)
    try:
        toggle_near("ParityFeed", True, tag + "-feed")
    except Exception as e:
        print("feed toggle miss, tapping feed row", e, flush=True)
        tap_any([], ["ParityFeed"], tag + "-feed-row")
    back(); dump(tag + "-before-save")
    tap_any(["save", "fab", "done"], ["Save", "OK", "Done"], tag + "-save")
    time.sleep(4); dump(tag + "-after-save")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    install(PKG, apk); launch(PKG, tag); setup_server(tag); do_task(tag, second=second)
    after = wait_get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
