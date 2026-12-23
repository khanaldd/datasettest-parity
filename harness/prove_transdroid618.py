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
        # Preference-row style settings: no EditText until the labelled
        # row is tapped and a dialog opens. Tap the row, then type into
        # the dialog's EditText and confirm with OK if present.
        row = None
        for lab in labels:  # exact row title first
            hit = [n for n in nodes(r)
                   if (n.get("text") or "").strip().lower() == lab.lower()]
            if hit:
                row = hit[0]; print("field pref-row", lab, flush=True); break
        if row is None:  # then shortest title containing the label
            for lab in labels:
                hit = [n for n in nodes(r)
                       if lab.lower() in (n.get("text") or "").strip().lower()
                       and len((n.get("text") or "").strip()) < 40]
                if hit:
                    row = sorted(hit, key=lambda n: len(n.get("text") or ""))[0]
                    print("field pref-row~", lab, "->", row.get("text"), flush=True); break
        if row is None:
            raise RuntimeError(f"no field {tag} labels={labels} rids={rids} ui={texts(r)}")
        tap_node(row); time.sleep(1.5)
        r = show(tag + "-dialog")
        edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
        if not edits:
            raise RuntimeError(f"no EditText in dialog {tag} ui={texts(r)}")
        target = edits[0]
        tap_node(target); time.sleep(0.8)
        clear_field()  # round5: CTRL_A was a no-op, DEL count spliced
        adb("shell", f"input text {shlex.quote(str(value))}"); time.sleep(0.8)
        show(tag + "-dialog-filled")
        back()  # hide keyboard so the dialog buttons are reachable
        time.sleep(0.8)
        r = show(tag + "-dialog-buttons")
        ok = [n for n in nodes(r)
              if (n.get("text") or "").strip() in ("OK", "Ok", "Save", "Add", "Done")]
        if ok:
            tap_node(ok[0]); time.sleep(1.2)
        show(tag + "-after")
        return
    tap_node(target); time.sleep(0.8)
    clear_field()  # round5: CTRL_A was a no-op, DEL count spliced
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

def _tap_exact(r, labels, rids=(), descs=()):
    """Tap only an exact text/content-desc (or rid) match on this dump.
    Returns True if tapped. Exact-only avoids substring traps such as
    "Add" matching a title or descriptive sentence."""
    for rid in rids:
        f = find(r, rid=rid)
        if f:
            print("tap_exact rid", rid, f[0].get("bounds"), flush=True)
            tap_node(f[0]); return True
    for lab in labels:
        hit = [n for n in nodes(r)
               if (n.get("text") or "").strip().lower() == lab.lower()
               or (n.get("content-desc") or "").strip().lower() == lab.lower()]
        if hit:
            print("tap_exact", lab, hit[0].get("bounds"), flush=True)
            tap_node(hit[0]); return True
    for d in descs:
        hit = [n for n in nodes(r)
               if (n.get("content-desc") or "").strip().lower() == d.lower()]
        if hit:
            print("tap_exact desc", d, hit[0].get("bounds"), flush=True)
            tap_node(hit[0]); return True
    return False


def setup_server(tag):
    r = show(tag + "-setup0")
    # Explore 51275845186: first launch shows ONLY HELP / SETTINGS
    # action-bar buttons + the nosettings_text blurb -- there is no
    # Add-server button and no "More options" overflow on this screen,
    # so the old add/overflow taps could never work. Entry point is
    # SETTINGS (rid action_settings). Walk screen by screen from
    # there (each dumped) until a form / preference rows appear:
    # Add server wherever it shows up, else Servers, else Settings.
    # Categories in priority order; a category that leaves the screen
    # unchanged (e.g. tapping a "Settings" title) is not retried on
    # that same screen, so the walk cannot loop on a dead label.
    # Servers before Settings: on the settings screen itself the
    # "Settings" title would otherwise be tapped before the Servers row.
    # Explore 51278240503: SETTINGS opens a preference screen whose
    # rows are 'Servers' (category HEADER, tapping it does nothing),
    # 'Add new server', 'Set the default server', ... The old add
    # labels lacked the exact 'Add new server', so the walk tapped
    # the Servers header, the screen did not change, and step 2
    # raised 'no route to add-server form' with Add new server
    # visible in the dump. Exact 'Add new server' first; the bare
    # 'Servers' header is no longer a route at all.
    categories = [
        # Round4 51280875781: after Add new server the chooser row is
        # exactly 'Add normal, custom server' (comma) -- exact-match
        # walk missed it and raised with the row visible.
        ("add", ["Add normal, custom server", "Add new server",
                 "Add server", "Add a server", "Add", "+"],
         ["add_server", "fab"], ["Add new server", "Add server", "Add"]),
        ("settings", ["SETTINGS", "Settings"], ["action_settings"], []),
        ("overflow", [], [], ["More options"]),
    ]
    tried = {}
    for step in range(8):
        if [n for n in nodes(r) if "EditText" in n.get("class", "")]:
            break
        # Preference-row form (Name/Host rows, no EditText yet):
        # type_into() opens each row's dialog, so stop walking here.
        # Round5 51283979077: actual form is Name / Server type /
        # 'IP or host name' / User name / Password / Secret token /
        # Advanced settings -- NO Port row (it lives under Advanced
        # or defaults by type), so requiring Name+Host+Port never
        # fired and the walk raised 'no route' ON the form.
        t = " ".join([(x[0] or "") for x in texts(r)])
        if "Name" in t and any(s in t for s in
                               ("IP or host name", "Host", "Server type")):
            print("setup: preference-row form detected", flush=True)
            break
        sig = tuple(texts(r))
        done = tried.setdefault(sig, set())
        moved = False
        for name, labels, rids, descs in categories:
            if name in done:
                continue
            if _tap_exact(r, labels, rids=rids, descs=descs):
                done.add(name); moved = True
                print(f"setup step {step}: tapped {name}", flush=True)
                time.sleep(2); r = show(f"{tag}-setup-step{step}-{name}")
                break
        if not moved:
            raise RuntimeError(f"setup: no route to add-server form at step "
                               f"{step} ui={texts(r)}")
    else:
        raise RuntimeError(f"setup: add-server form never appeared ui={texts(r)}")
    r = show(tag + "-setup1")
    # Server-type selector if present (spinner row showing a client name).
    t = " ".join([(x[0] or "") for x in texts(r)])
    if "qBittorrent" not in t and any(s in t for s in ("Transmission", "Deluge", "rTorrent", "Server type", "Type")):
        tap_any(["Transmission", "Deluge", "rTorrent", "Server type", "Type"], tag + "-type-open")
        time.sleep(1.5); show(tag + "-type-list")
        tap_any(["qBittorrent"], tag + "-type-qbit")
        time.sleep(1.5); show(tag + "-type-picked")
    type_into(["Name", "Server name"], "parity", tag + "-name", rids=["name"])
    type_into(["IP or host name", "Host name", "Host", "Address", "IP", "Server", "URL"],
              "10.0.2.2", tag + "-host",
              rids=["host", "address", "ip", "server", "url"])
    # Port row may be absent on the main form (round5): hunt it
    # under Advanced settings, else proceed -- qBittorrent type
    # default port is wrong for our mapped PORT, so if neither the
    # row nor Advanced yields a Port field, fail loudly rather
    # than silently connecting to the default.
    r = show(tag + "-port-probe")
    t = " ".join([(x[0] or "") for x in texts(r)])
    if "Port" not in t and "Advanced settings" in t:
        tap_any(["Advanced settings"], tag + "-advanced")
        time.sleep(1.5); r = show(tag + "-advanced-open")
        t = " ".join([(x[0] or "") for x in texts(r)])
        if "Port" in t:
            type_into(["Port"], str(PORT), tag + "-port", rids=["port"])
            back(); time.sleep(1); show(tag + "-advanced-back")
        else:
            back(); time.sleep(1)
            raise RuntimeError(
                f"setup gate: no Port field on form or Advanced "
                f"settings (need {PORT}) ui={texts(r)}")
    elif "Port" in t:
        type_into(["Port"], str(PORT), tag + "-port", rids=["port"])
    else:
        raise RuntimeError(
            f"setup gate: no Port field and no Advanced settings "
            f"(need {PORT}) ui={texts(r)}")
    type_into(["Username", "User name", "User"], USER, tag + "-user",
              rids=["username", "user"])
    type_into(["Password"], PASS, tag + "-pass", rids=["password"])
    back(); r = show(tag + "-setup-filled")
    # Exact save tap only ("Add" substring would hit an "Add server"
    # title). Preference-row forms save per-field and may have no
    # save button at all: then back out to the server list instead.
    if not _tap_exact(r, ["Save", "Add", "Done", "OK"],
                      rids=["save", "done"], descs=["Save", "Done"]):
        print("setup: no save button (preference form?), backing out",
              flush=True)
        back()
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
        # Second route: in-app + add-by-URL paste (51352974433 file://
        # intent never left Transdroid, browser link route dead).
        print("route: in-app add by URL", flush=True)
        adb("shell", "input", "tap", "955", "2190"); time.sleep(2)
        r = show(tag + "-fab-menu"); print("FAB MENU", texts(r), flush=True)
        picked = False
        for lab in ["Add torrent", "Add by URL", "Add URL", "Add torrent by URL",
                    "URL", "Magnet link", "Add"]:
            try:
                tap_any([lab], tag + "-fab-" + lab.lower().replace(" ", "-")); picked = True; break
            except Exception as e:
                print("fab label miss", lab, str(e)[:120], flush=True)
        if not picked:
            # mini-FABs stack above +; try each from bottom up, check field
            for y in [2010, 1860, 1710]:
                adb("shell", "input", "tap", "955", str(y)); time.sleep(2)
                r = show(tag + f"-fab-mini{y}"); print("FAB MINI", y, texts(r), flush=True)
                if [n for n in nodes(r) if "EditText" in n.get("class", "")]:
                    picked = True; break
                adb("shell", "input", "keyevent", "KEYCODE_BACK"); time.sleep(1.5)
                adb("shell", "input", "tap", "955", "2190"); time.sleep(2)
        time.sleep(2); r = show(tag + "-add-form"); print("ADD FORM", texts(r), flush=True)
        edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
        if edits:
            tap_node(edits[0]); time.sleep(1)
            adb("shell", "input", "text", MAGNET.replace(" ", "%s")); time.sleep(1.5)
            show(tag + "-magnet-typed")
        else:
            raise RuntimeError(f"second-route no URL field ui={texts(r)}")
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
        try:
            results.append(arm(buggy, "second-route", second=True))
        except Exception as e:
            print("second-route failed, omitting for ROUTE-DEPENDENT:", e, flush=True)
    json.dump(results, open(os.path.join(os.environ.get("EVIDENCE_DIR", "evidence"),
              "app-results.json"), "w"), indent=2)
    print(json.dumps(results, indent=2))

if __name__ == "__main__":
    main()
