#!/usr/bin/env python3
"""qbitcontroller-108 prove harness (explore-first, agent-driven navigation).

Bug: qBitController v0.8.2 always sent savePath when adding a torrent, so
qBittorrent 4.6.0 forced manual torrent-management mode even though the
global default is automatic. Fixed v0.8.3 sends savePath=null when the
management mode is Default. Check (pack check.json): GET /api/v2/torrents/info
[].auto_tmm + [].save_path.
  wrong: {"auto_tmm": false, "save_path": "/downloads"}        (default path)
  right: {"auto_tmm": true,  "save_path": "/downloads/parity-cat"}

Seed via server API: default_auto_tmm_enabled=true, save_path=/downloads/,
category parity-cat -> /downloads/parity-cat, delete all torrents.
Account: qBittorrent 4.6.0 default admin/adminadmin (made-up test use only;
temp-password arrived in 4.6.1). No real credentials anywhere.

UI route: step 1 VERIFIED by explore 51275835923 (login host-port Ok,
seed ok): first launch = 'No servers have been found. Click here to add
one.' (id/text_click_to_add_server) -> Add Server form (edit_name,
HTTP spinner, edit_host, edit_port, edit_path, edit_username,
edit_password, menu_save; filled parity/10.0.2.2/12100/admin) ->
saving triggers the notification-permission dialog (NOT at launch;
deny it after setup / inside tap_any) -> main screen.
Step 2 still ASSUMED (explore died on the permission dialog before
add-open): main screen + FAB opening an add-torrent screen/dialog
with a magnet/link field, a category selector listing seeded
category "parity-cat", a management-mode selector left at "Default",
and an "Add" button. Every step dumps UI so the route can be locked.
Label and resource-id fallbacks are tried in order at each step.
"""
import os, sys, json, time, shlex, urllib.request, urllib.parse, urllib.error, http.cookiejar
sys.path.insert(0, os.path.dirname(__file__))
from ui import *

PORT = 12100
BASE = f"http://127.0.0.1:{PORT}"
PKG = "dev.bartuzen.qbitcontroller"
HASH = "0123456789abcdef0123456789abcdef01234567"
MAGNET = f"magnet:?xt=urn:btih:{HASH}&dn=Parity%20Auto%20TMM%20108"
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
    """Reset server state; return pre-task check value (expect missing)."""
    login()
    # Allow app (Host: 10.0.2.2:12100) + API clients past CSRF/host checks.
    api("/api/v2/app/setPreferences", {"json": json.dumps({
        "web_ui_csrf_protection_enabled": False,
        "web_ui_host_header_validation_enabled": False,
        "default_auto_tmm_enabled": True,
        "save_path": "/downloads/",
        "auto_tmm_enabled": True,
        "torrent_changed_tmm_enabled": True,
    })})
    for t in torrents():
        try: api("/api/v2/torrents/delete", {"hashes": t["hash"], "deleteFiles": "true"})
        except Exception as e: print("delete ignore",e)
    cats = api("/api/v2/torrents/categories") or {}
    if "parity-cat" not in cats:
        print("createCategory", api("/api/v2/torrents/createCategory",
              {"category": "parity-cat", "savePath": "/downloads/parity-cat"}), flush=True)
    else:
        try: print("editCategory", api("/api/v2/torrents/editCategory",
              {"category": "parity-cat", "savePath": "/downloads/parity-cat"}), flush=True)
        except Exception as e: print("editCategory ignore",e)
    time.sleep(1)
    print("seed prefs", {k: (api("/api/v2/app/preferences") or {}).get(k) for k in
          ("default_auto_tmm_enabled", "save_path")}, "cats", api("/api/v2/torrents/categories"), flush=True)
    return get()

def get():
    """Check field from pack check.json, normalized for verdict equality."""
    ts = torrents()
    print("torrents", [(t.get("name"), t.get("hash"), t.get("auto_tmm"),
          t.get("save_path"), t.get("category")) for t in ts], flush=True)
    for t in ts:
        if t.get("hash", "").lower() == HASH or "Parity" in (t.get("name") or ""):
            return {"auto_tmm": bool(t.get("auto_tmm")),
                    "save_path": (t.get("save_path") or "").rstrip("/") or "/"}
    return {"auto_tmm": None, "save_path": None}

def wait_get(timeout=40):
    t0 = time.time()
    while time.time() - t0 < timeout:
        g = get()
        if g["auto_tmm"] is not None: return g
        time.sleep(2)
    return get()

# --- UI helpers (explore-first: dump + print texts at every step) ---
def show(tag):
    r = dump(tag); print("UI", tag, texts(r), flush=True); return r

def dismiss_permission(r, tag):
    """Deny the notification-permission dialog if it is up; return True if so.

    Explore 51275835923: the dialog did NOT appear at launch -- it
    appeared only after the first server was saved (after-setup dump
    was permission_message/allow/deny), so add-open retried against
    the dialog for its whole timeout and failed. Check for it after
    setup and inside tap_any, not just in launch()."""
    title = " ".join((n.get("text") or "") for n in nodes(r)
                     if (n.get("resource-id") or "").endswith("alertTitle"))
    if "isn't responding" in title:  # 51299026755 Pixel Launcher ANR
        rid = "aerr_close" if ("Launcher" in title or "System UI" in title) else "aerr_wait"
        anr = [n for n in nodes(r) if (n.get("resource-id") or "").endswith(rid)]
        if anr:
            print("dismissing ANR", title, "via", rid, "at", tag, flush=True)
            tap_node(anr[0]); time.sleep(4); return True
    if find(r, rid="permission_deny_button"):
        print("dismissing notification permission dialog at", tag, flush=True)
        tap_rid("permission_deny_button", tag + "-deny-notif"); time.sleep(2)
        return True
    return False

def hide_keyboard(tag):
    """back() only if an EditText is focused (keyboard up).

    A blind back() with no keyboard closes the add-torrent dialog /
    screen instead of hiding the keyboard."""
    r = show(tag)
    if any(n.get("focused") == "true" for n in nodes(r)
           if "EditText" in n.get("class", "")):
        back(); time.sleep(1)
    else:
        print("hide_keyboard: no focused EditText, skipping back()", flush=True)
    return r

def tap_any(labels, tag, rids=(), descs=(), timeout=8):
    """Try resource-ids, then exact/substring text, then content-desc."""
    t0 = time.time()
    while time.time() - t0 < timeout:
        r = show(tag)
        if dismiss_permission(r, tag):
            t0 = time.time()  # dialog ate the wait; restart the clock
            continue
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
    """Set an EditText by rid, else nearest to label; type shell-safely."""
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
    clear_field()  # round5: CTRL_A was a no-op, DEL count spliced
    # Single quoted shell arg: magnet & ? = % must not be shell-split.
    adb("shell", f"input text {shlex.quote(str(value))}"); time.sleep(0.8)
    show(tag + "-after")

def install(apk):
    adb("uninstall", PKG)
    r = adb("install", "-r", apk); print("install", apk, r.stdout, r.stderr, flush=True)
    if "Success" not in r.stdout: raise RuntimeError("install failed " + r.stdout + r.stderr)
    adb("shell", "pm", "clear", PKG)

def launch(tag):
    # 51322981195: monkey returned but app never foregrounded (launcher
    # dump, add-server hunt failed). Retry wake/keyguard + explicit
    # MAIN/LAUNCHER intent alternating with monkey, like common.launch.
    for i in range(4):
        if i % 2 == 0:
            adb("shell", "monkey", "-p", PKG, "-c",
                "android.intent.category.LAUNCHER", "1")
        else:
            adb("shell", "input", "keyevent", "KEYCODE_WAKEUP")
            adb("shell", "wm", "dismiss-keyguard")
            adb("shell", "am", "start", "-a", "android.intent.action.MAIN",
                "-c", "android.intent.category.LAUNCHER", "-p", PKG)
        time.sleep(4); r = show(tag + f"-launch{i}")
        if dismiss_permission(r, tag + "-launch"):
            r = show(tag + "-after-deny")
        rids = " ".join((n.get("resource-id") or "") for n in nodes(r))
        if "nexuslauncher" not in rids and "com.android.launcher" not in rids:
            return
        print(f"launch: still on launcher retry {i+1}", flush=True)
    raise RuntimeError(f"launch gate: {PKG} never foregrounded ui={texts(r)}")

def setup_server(tag):
    r = show(tag + "-setup0")
    # If a server list / welcome screen precedes the form, open add-server.
    if not [n for n in nodes(r) if "EditText" in n.get("class", "")]:
        tap_any(["Add server", "Add", "+"], tag + "-add-server",
                rids=["text_click_to_add_server", "fab", "add_server", "add"], descs=["Add server", "Add"])
        time.sleep(2); r = show(tag + "-setup1")
    type_into(["Name"], "parity", tag + "-name", rids=["name"])
    type_into(["Host", "Address", "IP", "URL", "Server"], "10.0.2.2", tag + "-host",
              rids=["host", "address", "ip", "url"])
    type_into(["Port"], str(PORT), tag + "-port", rids=["port"])
    type_into(["Username", "User"], USER, tag + "-user", rids=["username", "user"])
    type_into(["Password"], PASS, tag + "-pass", rids=["password"])
    hide_keyboard(tag + "-setup-filled")  # HTTPS assumed off (HTTP spinner)
    tap_any(["Save", "Add", "Connect", "Done", "OK"], tag + "-save-server",
            rids=["save", "fab", "done"], descs=["Save", "Done"])
    # Explore 51275835923: saving the first server triggers the
    # notification-permission dialog (not shown at launch). Deny it,
    # then wait for the main screen before judging connection state --
    # the old code read the dialog as 'no connection error' and
    # add-open then failed against the dialog.
    for i in range(12):
        time.sleep(2); r = show(tag + f"-after-setup{i}")
        if dismiss_permission(r, tag + "-after-setup"):
            continue
        t = " ".join([(x[0] or "") for x in texts(r)])
        if any(s in t for s in ("Connection error", "Failed to connect",
                                "Unable to connect")):
            raise RuntimeError("connection error after setup: " + t)
        # Explore 51278230504: saving lands on SETTINGS (Servers /
        # parity 10.0.2.2:12100 / Add new server / Other / ...), not
        # the torrent list. The old 'Add Server not in t' check read
        # Settings as the main screen and add-open then hunted for a
        # FAB on Settings. Back out of Settings to the main screen.
        if "Add new server" in t and "Servers" in t:
            print("after setup: on Settings, backing to main", flush=True)
            back(); time.sleep(2); continue
        if "Add Server" not in t and "Settings" not in t.split()[:3]:
            print("after setup main screen texts:", t[:300], flush=True)
            return
    raise RuntimeError(f"still on add-server/Settings after save ui={texts(r)}")

def ensure_main(tag):
    """Add-open must start from the torrent list, not Settings."""
    for i in range(4):
        r = show(tag + f"-ensure-main{i}")
        if dismiss_permission(r, tag):
            continue
        t = " ".join([(x[0] or "") for x in texts(r)])
        if "Add new server" in t and "Servers" in t:
            print("ensure_main: on Settings, backing out", flush=True)
            back(); time.sleep(2); continue
        return r
    raise RuntimeError(f"could not reach main screen ui={texts(r)}")

def pick_category(tag):
    tap_any(["Category", "None", "Uncategorized"], tag + "-cat-open",
            rids=["category"], descs=["Category"])
    time.sleep(1.5); show(tag + "-cat-list")
    tap_any(["parity-cat"], tag + "-cat-pick")
    time.sleep(1.5); show(tag + "-cat-picked")

def do_task(tag, second=False):
    ensure_main(tag)
    # Open add-torrent (FAB + on main screen). Longer timeout: the
    # main screen may still be connecting after setup, and tap_any
    # dismisses a late permission dialog instead of failing on it.
    tap_any(["Add torrent", "+"], tag + "-add-open",
            rids=["fab", "add_torrent", "add"], descs=["Add torrent", "Add"],
            timeout=20)
    time.sleep(2); show(tag + "-add-screen")
    # Some builds offer Magnet link / Torrent file choice first.
    r = dump(tag + "-add-probe")
    if find(r, substr="Magnet") and not [n for n in nodes(r) if "EditText" in n.get("class", "")]:
        tap_any(["Magnet link", "Magnet", "Link", "URL"], tag + "-magnet-choice")
        time.sleep(2); show(tag + "-magnet-screen")
    if second:
        # Second route: category first, then magnet (field order reversed).
        pick_category(tag)
        type_into(["Magnet", "Link", "URL", "Torrent"], MAGNET, tag + "-magnet",
                  rids=["magnet", "link", "url", "torrent"])
    else:
        type_into(["Magnet", "Link", "URL", "Torrent"], MAGNET, tag + "-magnet",
                  rids=["magnet", "link", "url", "torrent"])
        pick_category(tag)
    # Management mode: leave at Default (dump proves what UI shows).
    # Hide keyboard only if a field is focused: a blind back() here
    # would close the add dialog/screen instead.
    hide_keyboard(tag + "-before-add")
    show(tag + "-before-add2")
    tap_any(["Add", "Download", "OK"], tag + "-add-confirm",
            rids=["add", "confirm", "ok"], descs=["Add"])
    time.sleep(4); show(tag + "-after-add")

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
