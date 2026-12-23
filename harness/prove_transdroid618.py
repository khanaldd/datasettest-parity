#!/usr/bin/env python3
"""transdroid-618 prove harness (explore-first, agent-driven navigation).

Bug: Transdroid v2.5.24 stripped whitespace incl. %20 from magnet links
opened from the web (AddByMagnetUrlTask), so qBittorrent stored the torrent
name with spaces removed. Fixed v2.5.25. Check (pack check.json):
GET /api/v2/torrents/info [].name.
  wrong: {"name": "ParityMagnetName618"}
  right: {"name": "Parity Magnet Name 618"}
Gate from pack: qBittorrent must retain dn as name while metadata is
missing (synthetic infohash, no peers/trackers); explore run verifies.

Seed via server API: delete all torrents, default save path /downloads/.
Account: qBittorrent 4.4.5 default admin/adminadmin (made-up test use only).

UI route ASSUMPTIONS (unverified until explore run; every step dumps UI
texts + xml/png to evidence so the route can be locked from the dump):
 1. First launch shows add-server form or Settings>Servers>Add; fields
    Name / server type (choose qBittorrent if a selector appears) / Host /
    Port / Username / Password, then Save. Server preselected afterwards.
 2. Primary route: VIEW intent with the magnet (web-click equivalent per
    pack seed.md "record exact route") -> chooser tap Transdroid (+ Just
    once if asked) -> Add dialog with preselected server -> Add/OK.
 3. Second route: local HTML page with the magnet link opened in the
    browser, tap the link, same chooser/dialog. If the browser route is
    unavailable the arm fails loudly and verdict stays honest.
Label and resource-id fallbacks are tried in order at each step.
"""
import os, sys, json, time, shlex, urllib.request, urllib.parse, urllib.error, http.cookiejar
sys.path.insert(0, os.path.dirname(__file__))
from ui import *

PORT = 12101
BASE = f"http://127.0.0.1:{PORT}"
PKG = "org.transdroid.full"
HASH = "fedcba9876543210fedcba9876543210fedcba98"
MAGNET = f"magnet:?xt=urn:btih:{HASH}&dn=Parity%20Magnet%20Name%20618"
USER, PASS = "admin", "adminadmin"  # qBittorrent <=4.6.0 factory default

_cj = http.cookiejar.CookieJar()
_op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(_cj))

# Explore-run 401 root cause (NOT missing Referer/Origin -- those were sent
# and matched the Host header -- and NOT a temporary password: 4.4.5/4.6.0
# predate it, and a wrong password returns HTTP 200 "Fails.", not 401):
# qBittorrent host-header validation (WebApplication::validateHostHeader)
# rejects with 401, before auth, any request whose Host-header port differs
# from the port the WebUI actually listens on in the container. Compose
# mapped host PORT -> container 8080 with WEBUI_PORT=8080, so
# Host: 127.0.0.1:PORT (and the app's 10.0.2.2:PORT, and the browser's)
# always 401'd; even the workflow health GET / returned 401. Compose now
# sets WEBUI_PORT=PORT and maps PORT:PORT (linuxserver's documented fix).
# Belt-and-braces for an old compose: login() also tries a container-port
# header mode (Host/Referer/Origin all :8080 while TCP goes to :PORT);
# whichever mode logs in is kept for later api() calls, and seed() then
# disables host-header validation + CSRF so app/browser at :PORT work too.
CONTAINER_PORT = 8080
_header_mode = "host-port"

def _headers(mode=None):
    mode = mode or _header_mode
    port = PORT if mode == "host-port" else CONTAINER_PORT
    origin = f"http://127.0.0.1:{port}"
    h = {"Referer": origin + "/", "Origin": origin}
    if mode != "host-port":
        h["Host"] = f"127.0.0.1:{port}"
    return h

def api(path, data=None, mode=None):
    req = urllib.request.Request(BASE + path,
        data=urllib.parse.urlencode(data).encode() if data is not None else None,
        headers=_headers(mode))
    with _op.open(req, timeout=20) as r:
        body = r.read().decode(errors="replace")
    try: return json.loads(body)
    except Exception: return body

def login():
    global _header_mode
    last = None
    for i in range(30):
        for mode in ("host-port", "container-port"):
            try:
                r = api("/api/v2/auth/login", {"username": USER, "password": PASS}, mode=mode)
            except urllib.error.HTTPError as e:
                body = e.read().decode(errors="replace")[:80]
                print(f"login try mode={mode} HTTP {e.code} {body!r}", flush=True)
                last = f"HTTP {e.code} ({mode})"
                if e.code == 403:
                    raise RuntimeError("qBittorrent login HTTP 403: IP banned after "
                                       "failed logins; restart container / wait, do not retry")
                continue  # 401 = pre-auth host/CSRF validation; try other mode
            except Exception as e:
                print("login wait", i, mode, e, flush=True)
                last = e
                break  # server not up yet; wait, then retry both modes
            print("login", mode, r, flush=True)
            if "Ok" in str(r):
                _header_mode = mode
                return
            # HTTP 200 "Fails." reached auth and credentials were rejected.
            # Fail fast: retrying only risks an IP ban (403).
            raise RuntimeError("qBittorrent login rejected ('Fails.'): default "
                               "admin/adminadmin not accepted -- check container log "
                               "for a temporary password (4.6.1+) or a non-fresh config volume")
        time.sleep(2)
    raise RuntimeError(f"qBittorrent login failed after retries; last={last} "
                       "(401 = host-header/CSRF validation: Host port must match "
                       "container WEBUI_PORT; see docker/compose.yml)")

def torrents():
    t = api("/api/v2/torrents/info")
    return t if isinstance(t, list) else []

def seed():
    login()
    api("/api/v2/app/setPreferences", {"json": json.dumps({
        "web_ui_csrf_protection_enabled": False,
        "web_ui_host_header_validation_enabled": False,
        "save_path": "/downloads/",
    })})
    for t in torrents():
        api("/api/v2/torrents/delete", {"hashes": t["hash"], "deleteFiles": "true"})
    time.sleep(1)
    return get()

def get():
    """Check field from pack check.json."""
    ts = torrents()
    print("torrents", [(t.get("name"), t.get("hash")) for t in ts], flush=True)
    for t in ts:
        if t.get("hash", "").lower() == HASH or "Parity" in (t.get("name") or ""):
            return {"name": t.get("name")}
    return {"name": None}

def wait_get(timeout=40):
    t0 = time.time()
    while time.time() - t0 < timeout:
        g = get()
        if g["name"]: return g
        time.sleep(2)
    return get()

# --- UI helpers (explore-first: dump + print texts at every step) ---
def show(tag):
    r = dump(tag); print("UI", tag, texts(r), flush=True); return r

def tap_any(labels, tag, rids=(), descs=(), timeout=8):
    t0 = time.time()
    while time.time() - t0 < timeout:
        r = show(tag)
        for rid in rids:
            f = find(r, rid=rid)
            if f: print("tap rid", rid, flush=True); return tap_node(f[0])
        for lab in labels:
            f = find(r, substr=lab)
            exact = [n for n in f if n.get("text", "").strip().lower() == lab.lower()]
            if exact or f:
                print("tap text", lab, flush=True); return tap_node((exact or f)[0])
        for d in descs:
            f = find(r, desc=d)
            if f: print("tap desc", d, flush=True); return tap_node(f[0])
        time.sleep(1)
    raise RuntimeError(f"tap_any failed {tag} labels={labels} rids={rids} descs={descs}")

def type_into(labels, value, tag, rids=()):
    r = show(tag)
    target = None
    for rid in rids:
        f = find(r, rid=rid)
        if f: target = f[0]; print("field rid", rid, flush=True); break
    if target is None:
        edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
        for lab in labels:
            ln = [n for n in nodes(r) if lab.lower() in
                  (n.get("text", "") + " " + n.get("content-desc", "") + " " +
                   n.get("resource-id", "")).lower()]
            if ln and edits:
                ly = center(ln[0])[1]
                target = min(edits, key=lambda e: abs(center(e)[1] - ly) +
                             (0 if center(e)[1] >= ly - 10 else 500))
                print("field label", lab, "->", target.get("resource-id"),
                      target.get("bounds"), flush=True); break
    if target is None:
        raise RuntimeError(f"no field {tag} labels={labels} rids={rids} ui={texts(r)}")
    tap_node(target); time.sleep(0.8)
    adb("shell", "input", "keyevent", "KEYCODE_CTRL_A"); time.sleep(0.3)
    for _ in range(20): adb("shell", "input", "keyevent", "KEYCODE_DEL")
    adb("shell", f"input text {shlex.quote(str(value))}"); time.sleep(0.8)
    show(tag + "-after")

def install(apk):
    adb("uninstall", PKG)
    r = adb("install", "-r", apk); print("install", apk, r.stdout, r.stderr, flush=True)
    if "Success" not in r.stdout: raise RuntimeError("install failed " + r.stdout + r.stderr)
    adb("shell", "pm", "clear", PKG)

def launch(tag):
    adb("shell", "monkey", "-p", PKG, "-c", "android.intent.category.LAUNCHER", "1")
    time.sleep(4); r = show(tag + "-launch")
    if find(r, rid="permission_deny_button"):
        tap_rid("permission_deny_button", tag + "-deny-notif"); time.sleep(2); show(tag + "-after-deny")

def setup_server(tag):
    r = show(tag + "-setup0")
    if not [n for n in nodes(r) if "EditText" in n.get("class", "")]:
        # Welcome / empty server list: look for add-server entry points,
        # else overflow menu -> Settings -> Servers -> Add.
        try:
            tap_any(["Add server", "Add a server", "Add", "+"], tag + "-add-server",
                    rids=["fab", "add_server", "add"], descs=["Add server", "Add", "More options"])
        except RuntimeError:
            tap_any([], tag + "-overflow", descs=["More options"])
            time.sleep(1.5); show(tag + "-menu")
            tap_any(["Settings"], tag + "-settings")
            time.sleep(2); show(tag + "-settings-screen")
            tap_any(["Servers", "Server"], tag + "-servers")
            time.sleep(2); show(tag + "-servers-screen")
            tap_any(["Add server", "Add", "+"], tag + "-add-server2",
                    rids=["fab", "add"], descs=["Add server", "Add"])
        time.sleep(2); r = show(tag + "-setup1")
    # Server-type selector if present (spinner row showing a client name).
    t = " ".join([(x[0] or "") for x in texts(r)])
    if "qBittorrent" not in t and any(s in t for s in ("Transmission", "Deluge", "rTorrent", "Server type", "Type")):
        tap_any(["Transmission", "Deluge", "rTorrent", "Server type", "Type"], tag + "-type-open")
        time.sleep(1.5); show(tag + "-type-list")
        tap_any(["qBittorrent"], tag + "-type-qbit")
        time.sleep(1.5); show(tag + "-type-picked")
    type_into(["Name"], "parity", tag + "-name", rids=["name"])
    type_into(["Host", "Address", "IP", "Server", "URL"], "10.0.2.2", tag + "-host",
              rids=["host", "address", "ip", "server", "url"])
    type_into(["Port"], str(PORT), tag + "-port", rids=["port"])
    type_into(["Username", "User"], USER, tag + "-user", rids=["username", "user"])
    type_into(["Password"], PASS, tag + "-pass", rids=["password"])
    back(); show(tag + "-setup-filled")
    tap_any(["Save", "Add", "Done", "OK"], tag + "-save-server",
            rids=["save", "done", "fab"], descs=["Save", "Done"])
    time.sleep(5); r = show(tag + "-after-setup")
    t = " ".join([(x[0] or "") for x in texts(r)])
    if any(s in t for s in ("Connection error", "Failed to connect", "Unable to connect", "Error connecting")):
        raise RuntimeError("connection error after setup: " + t)

def confirm_add(tag):
    """Chooser (if any) -> Transdroid -> Add dialog -> Add/OK."""
    time.sleep(3); r = show(tag + "-intent")
    t = " ".join([(x[0] or "") for x in texts(r)])
    if "Transdroid" in t:
        tap_any(["Transdroid"], tag + "-chooser")
        time.sleep(2); r = show(tag + "-chooser2")
        t = " ".join([(x[0] or "") for x in texts(r)])
        if "Just once" in t or "Always" in t:
            tap_any(["Just once", "Always"], tag + "-just-once")
            time.sleep(2)
    show(tag + "-add-dialog")
    tap_any(["Add", "OK", "Download"], tag + "-add-confirm",
            rids=["add", "ok", "confirm", "button1"], descs=["Add"])
    time.sleep(4); show(tag + "-after-add")

def do_task(tag, second=False):
    if not second:
        # Primary: VIEW intent, the web-click equivalent (route recorded).
        print("route: adb VIEW intent", MAGNET, flush=True)
        adb("shell", "am start -a android.intent.action.VIEW -d " + shlex.quote(MAGNET))
    else:
        # Second route: tap the magnet link on a local HTML page in browser.
        print("route: local HTML page link tap", flush=True)
        html = f'<html><body><a href="{MAGNET}">Parity Magnet 618</a></body></html>'
        with open("/tmp/parity618.html", "w") as f: f.write(html)
        adb("push", "/tmp/parity618.html", "/sdcard/Download/parity618.html")
        adb("shell", "am start -a android.intent.action.VIEW -d "
            "file:///sdcard/Download/parity618.html -t text/html")
        time.sleep(4); show(tag + "-browser")
        tap_any(["Parity Magnet 618"], tag + "-browser-link", timeout=15)
    confirm_add(tag)

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    install(apk); launch(tag); setup_server(tag); do_task(tag, second=second)
    after = wait_get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

def main():
    mode = os.environ.get("MODE", "full")
    buggy, fixed = os.environ["BUGGY_APK"], os.environ["FIXED_APK"]
    results = []
    if mode == "explore":
        results.append(arm(buggy, "explore-buggy"))
    else:
        for i in range(1, 4): results.append(arm(buggy, f"buggy-{i}"))
        for i in range(1, 4): results.append(arm(fixed, f"fixed-{i}"))
        results.append(arm(buggy, "second-route", second=True))
    json.dump(results, open(os.path.join(os.environ.get("EVIDENCE_DIR", "evidence"),
              "app-results.json"), "w"), indent=2)
    print(json.dumps(results, indent=2))

if __name__ == "__main__":
    main()
