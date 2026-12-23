#!/usr/bin/env python3
"""transmissionremote-78 prove harness (LOCAL PREP ONLY, not run/pushed).

Bug: y-polek TransmissionRemote 0.9.11.2 prepends http:// to a udp:// tracker
URL, so the server stores http://udp://tracker.example.invalid:6969/announce.
Fixed 0.9.11.3 / website store udp://tracker.example.invalid:6969/announce.
Port 12110. 2018 UI: resource-ids unknown -> EXPLORE FIRST (MODE=explore,
buggy arm only; MODE=explore-fixed for the fixed APK). Every screen is dumped
(xml+png+node list) and each tap/field has rid -> label/text -> positional
fallbacks. Full mode: buggy x3, fixed x3, second-route x1 (buggy via
long-press torrent menu instead of opening the torrent first).
Seed/check per pack: synthetic paused torrent "Parity Tracker 78", no trackers;
check torrent-get trackers[].announce. Made-up data only, no auth.
Explore 51275853650 verified: setup/list/detail reached; details is a
PagerTabStrip (Info centred, Files next at right edge). Tab advance is
state-checked (tap next title, else content swipe; recover from
list/launcher by reopening; never blind back() -- back from the list
exits to the launcher). Add-tracker dialog still unverified.
"""
import os, sys, json, time, base64, urllib.request, urllib.error
sys.path.insert(0, os.path.dirname(__file__))
from ui import *

RPC = "http://127.0.0.1:12110/transmission/rpc"
TRACKER = "udp://tracker.example.invalid:6969/announce"
PKG = "net.yupol.transmissionremote.app"
SID = None

def rpc(method, args=None):
    global SID
    last = None
    for _ in range(30):  # tolerate server still starting
        req = urllib.request.Request(RPC, data=json.dumps({"method": method, "arguments": args or {}}).encode(),
            headers={"Content-Type": "application/json", **({"X-Transmission-Session-Id": SID} if SID else {})})
        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code == 409:
                SID = e.headers.get("X-Transmission-Session-Id"); continue
            raise
        except Exception as e:  # connection refused while docker starts
            last = e; time.sleep(2)
    raise RuntimeError(f"rpc unreachable: {last}")

def benc(x):
    if isinstance(x, int): return b"i%de" % x
    if isinstance(x, bytes): return b"%d:%s" % (len(x), x)
    if isinstance(x, dict):
        return b"d" + b"".join(benc(k) + benc(x[k]) for k in sorted(x)) + b"e"
    raise TypeError(x)

def seed_torrent_metainfo():
    info = {b"length": 16384, b"name": b"Parity Tracker 78",
            b"piece length": 16384, b"pieces": b"\x00" * 20}
    return base64.b64encode(benc({b"info": info})).decode()

def torrents():
    return rpc("torrent-get", {"fields": ["id", "name", "status", "trackers",
               "trackerStats", "secondsDownloading", "secondsSeeding",
               "rateDownload", "eta", "percentDone", "downloadedEver",
               "activityDate", "addedDate"]})["arguments"]["torrents"]

def seed():
    ids = [t["id"] for t in torrents()]
    if ids:
        rpc("torrent-remove", {"ids": ids, "delete-local-data": True}); time.sleep(1)
    # Round4 51280882333: opening details crashed deterministically,
    # ArithmeticException divide-by-zero in InfoPageBindingUtils
    # .transferSpeed -- a never-started paused torrent has
    # secondsDownloading=0. Seed UNPAUSED, let it download-check for
    # a few seconds so secondsDownloading>0, then stop it. Same
    # tracker task, no Info-page crash trigger.
    r = rpc("torrent-add", {"metainfo": seed_torrent_metainfo(), "paused": False})
    print("seed add", r, flush=True)
    for _ in range(30):
        ts = [t for t in torrents() if t["name"] == "Parity Tracker 78"]
        if ts and (ts[0].get("secondsDownloading", 0) >= 2
                   or ts[0].get("secondsSeeding", 0) >= 2):
            print("seed downloading-seconds ok",
                  {k: ts[0].get(k) for k in ("status", "secondsDownloading",
                   "secondsSeeding", "eta", "percentDone")}, flush=True)
            break
        time.sleep(1)
    else:
        print("seed WARNING secondsDownloading still 0; details may "
              "crash (divide-by-zero), long-press route will be tried",
              flush=True)
    ids = [t["id"] for t in torrents() if t["name"] == "Parity Tracker 78"]
    if ids:
        rpc("torrent-stop", {"ids": ids}); time.sleep(2)
        print("seed stopped", [{k: t.get(k) for k in
              ("status", "secondsDownloading")} for t in torrents()], flush=True)
    for _ in range(15):
        ts = [t for t in torrents() if t["name"] == "Parity Tracker 78"]
        if ts:
            before = {"name": ts[0]["name"], "status": ts[0]["status"],
                      "trackers": sorted(t["announce"] for t in ts[0].get("trackers", []))}
            if before["trackers"]:
                raise RuntimeError(f"seed gate: torrent already has trackers {before}")
            return before
        time.sleep(1)
    raise RuntimeError("seed gate: Parity Tracker 78 not present after torrent-add")

def get():
    ts = [t for t in torrents() if t["name"] == "Parity Tracker 78"]
    if not ts:
        return {"trackers": None, "error": "torrent missing"}
    return {"trackers": sorted(t["announce"] for t in ts[0].get("trackers", []))}

# ---------- UI helpers (explore-first: dump everything, fallbacks) ----------
def dump_all(name):
    r = dump(name)
    print("UI", name, [(n.get("text"), n.get("content-desc"), n.get("resource-id"),
                        n.get("class"), n.get("bounds"), n.get("checked")) for n in nodes(r)
                       if n.get("text") or n.get("content-desc") or "EditText" in n.get("class", "")
                       or n.get("checkable") == "true"], flush=True)
    return r

def edits(r):
    return [n for n in nodes(r) if "EditText" in n.get("class", "")]

def type_into(node, value, name, verify=False):
    """Type value; optionally verify the field afterwards and retry.

    Explore 51273380407: typing port 12110 into the prefilled 9091 field
    silently landed as 12111, so the app failed to connect to
    10.0.2.2:12111 (server is on 12110) and the seeded torrent never
    appeared. Setup fields therefore verify exact text and retry with
    per-digit keyevents. Not verified: password (masked) and the tracker
    URL (buggy arm may legitimately rewrite it -- that is the bug)."""
    rid = node.get("resource-id", "")
    for attempt in range(3):
        tap_node(node); time.sleep(0.8)
        adb("shell", "input", "keyevent", "KEYCODE_MOVE_END"); time.sleep(0.2)
        clear_field()  # round5: CTRL_A was a no-op, DEL count spliced
        if str(value).isdigit():
            for ch in str(value):  # keyevents: no input-text coalescing
                adb("shell", "input", "keyevent", "KEYCODE_" + ch); time.sleep(0.15)
        else:
            # value has no spaces/shell-specials beyond ://.- which adb passes
            adb("shell", "input", "text", str(value))
        time.sleep(0.8)
        r = dump_all(name + "-after")
        if not verify or "password" in rid.lower():
            return
        hit = [n for n in edits(r) if n.get("resource-id", "") == rid] if rid else []
        got = (hit[0].get("text") or "").strip() if hit else None
        print(f"type_into {name} attempt {attempt}: want {value!r} got {got!r}", flush=True)
        if got == str(value):
            return
        if hit:
            node = hit[0]
    raise RuntimeError(f"field {name} would not take {value!r} (last got {got!r})")

def set_field(rid_subs, labels, value, name, positional=None):
    r = dump_all(name + "-probe"); es = edits(r)
    for sub in rid_subs:
        hit = [n for n in es if sub in n.get("resource-id", "").lower()]
        if hit:
            type_into(hit[0], value, name, verify=True); return
    for lab in labels:
        lab_nodes = [n for n in nodes(r) if lab.lower() in (n.get("text", "") + " " + n.get("content-desc", "")).lower()
                     and "EditText" not in n.get("class", "")]
        if lab_nodes and es:
            ly = center(lab_nodes[0])[1]
            target = min(es, key=lambda e: abs(center(e)[1] - ly) + (0 if center(e)[1] >= ly - 10 else 500))
            type_into(target, value, name, verify=True); return
    if positional is not None and len(es) > positional:
        print(f"set_field {name}: POSITIONAL fallback index {positional} of {len(es)}", flush=True)
        type_into(es[positional], value, name, verify=True); return
    raise RuntimeError(f"no field {name} ui={texts(r)}")

def tap_any(rid_subs, labels, name, descs=()):
    r = dump_all(name + "-probe")
    for sub in rid_subs:
        hit = find(r, rid=sub)
        if hit:
            tap_node(hit[0]); time.sleep(1.5); return
    for lab in labels:
        hit = [n for n in find(r, substr=lab) if n.get("text", "").strip().lower() == lab.lower()] or find(r, substr=lab)
        if hit:
            tap_node(hit[0]); time.sleep(1.5); return
    for d in descs:
        hit = find(r, desc=d)
        if hit:
            tap_node(hit[0]); time.sleep(1.5); return
    raise RuntimeError(f"no tap target {name} ui={texts(r)}")

def long_press(node):
    x, y = center(node)
    adb("shell", "input", "swipe", str(x), str(y), str(x), str(y), "900"); time.sleep(1.5)

def install(apk):
    adb("uninstall", PKG)
    r = adb("install", "-r", apk); print("install", apk, r.stdout, r.stderr, flush=True)
    if "Success" not in r.stdout:
        raise RuntimeError("install failed " + r.stdout + r.stderr)
    adb("shell", "pm", "clear", PKG)

def launch(tag):
    adb("shell", "monkey", "-p", PKG, "-c", "android.intent.category.LAUNCHER", "1"); time.sleep(4)
    r = dump_all(tag + "-launch")
    if find(r, rid="permission_deny_button"):
        tap_rid("permission_deny_button", tag + "-deny-notif"); time.sleep(2)

def ensure_torrent_list(tag, tries=8):
    """Wait until the seeded torrent is visible; return that dump root.

    Explore 51273380407 failure shape: after save the app showed
    'Failed to connect to the server' (wrong port, see type_into), the old
    code tapped toolbar text 'parity' which opened the navigation drawer
    (Servers / parity / Filters, all counts 0), the error text vanished
    behind the drawer so the connection check passed, and open_trackers
    then failed with 'seeded torrent not in list' on the drawer. Handle
    each state explicitly: drawer -> tap the parity server row, then the
    All filter / back to close it; error screen -> tap Retry (twice max,
    then raise with the detailed error, never proceed); otherwise wait."""
    retries = 0
    r = None
    for i in range(tries):
        r = dump_all(tag + f"-list-wait{i}")
        if find(r, substr="Parity Tracker 78"):
            return r
        if screen_state(r) in ("crash", "launcher"):
            # App died (explore 51278252171): dismiss + relaunch
            # instead of waiting out the tries on the launcher.
            print("ensure: app crashed/exited, relaunching", flush=True)
            _crash_logcat(tag + f"-list{i}")
            close = find(r, rid="aerr_close") or find(r, substr="Close app")
            if close:
                tap_node(close[0]); time.sleep(2)
            _relaunch(tag + f"-list{i}")
            continue
        labels = {(n.get("text") or "").strip() for n in nodes(r)}
        if {"Servers", "Filters"} <= labels:  # navigation drawer open
            print("ensure: drawer open, tapping parity server row", flush=True)
            row = [n for n in nodes(r) if (n.get("text") or "").strip() == "parity"
                   and n.get("resource-id", "").endswith("id/text")]
            if row:
                tap_node(row[0]); time.sleep(4)
            r = dump_all(tag + f"-list-after-server{i}")
            if find(r, substr="Parity Tracker 78"):
                return r
            labels = {(n.get("text") or "").strip() for n in nodes(r)}
            if {"Servers", "Filters"} <= labels:  # still open: All filter, else close
                allrow = [n for n in nodes(r) if (n.get("text") or "").strip() == "All"
                          and n.get("resource-id", "").endswith("id/text")]
                if allrow:
                    print("ensure: tapping All filter", flush=True); tap_node(allrow[0])
                else:
                    print("ensure: closing drawer with back", flush=True); back()
                time.sleep(4)
            continue
        err = find(r, rid="error_message") or find(r, rid="detailed_error_text")
        if err or "Failed to connect" in " ".join(labels):
            detail = " | ".join((n.get("text") or "") for n in
                                 find(r, rid="detailed_error_text") + err)
            print("ensure: connection error screen:", detail, flush=True)
            retry = find(r, rid="retry_button")
            if retry and retries < 2:
                retries += 1
                print(f"ensure: tapping Retry ({retries}/2)", flush=True)
                tap_node(retry[0]); time.sleep(6); continue
            raise RuntimeError("server not connected after setup: " + detail
                               + f" ui={texts(r)}")
        time.sleep(3)  # still loading / connecting
    raise RuntimeError(f"seeded torrent not in list after {tries} waits ui={texts(r)}")

def setup_server(tag):
    r = dump_all(tag + "-setup0")
    if not edits(r):
        # empty server list: tap add-server affordance first
        tap_any(["add", "fab", "new_server"], ["Add server", "Add", "New server"], tag + "-addserver",
                descs=["Add server", "Add", "New"])
        time.sleep(2); r = dump_all(tag + "-setup-form")
    # Heuristic order for 2018 form: name, host/address, port, [user, pass, path].
    # Rid/label first; positional only as last resort (explore dumps verify).
    set_field(["name"], ["Name", "Server name"], "parity", tag + "-name", positional=0)
    set_field(["host", "address", "server", "url"], ["Host", "Address", "Server"], "10.0.2.2", tag + "-addr", positional=1)
    set_field(["port"], ["Port"], "12110", tag + "-port", positional=2)
    r = dump_all(tag + "-setup-filled")
    # Made-up credentials only if the form has such fields (server has no auth;
    # filling avoids a required-field block, values are disposable).
    es = edits(r)
    for sub, val in [("user", "parity"), ("pass", "parity")]:
        hit = [n for n in es if sub in n.get("resource-id", "").lower()]
        if hit and not hit[0].get("text"):
            type_into(hit[0], val, tag + "-" + sub)
    # HTTPS/SSL toggle must stay OFF for cleartext http://10.0.2.2:12110
    for n in nodes(r):
        lab = (n.get("text", "") + " " + n.get("content-desc", "") + " " + n.get("resource-id", "")).lower()
        if ("https" in lab or "ssl" in lab) and n.get("checked") == "true":
            print("setup: unchecking https/ssl toggle", lab, flush=True); tap_node(n); time.sleep(1)
    back()  # hide keyboard
    r = dump_all(tag + "-before-save-server")
    # Hard gate before save: exact host/port (explore landed on port 12111).
    vals = {n.get("resource-id", "").rsplit("/", 1)[-1]: (n.get("text") or "").strip()
            for n in edits(r)}
    print("setup field values:", vals, flush=True)
    if vals.get("host_edit_text") not in (None, "10.0.2.2") or \
            vals.get("port_edit_text") not in (None, "12110"):
        raise RuntimeError(f"setup fields wrong before save: {vals}")
    tap_any(["ok_button", "save", "done", "ok", "add"], ["Save", "Add", "OK", "Done", "Connect"],
            tag + "-save-server", descs=["Save", "Done", "Add"])
    time.sleep(5)
    r = ensure_torrent_list(tag + "-after-setup")
    print("AFTER SETUP texts:", " ".join((x[0] or "") for x in texts(r)), flush=True)

def screen_state(r):
    """Classify a dump: details / list / launcher / menu / other.

    Explore 51275853650: details0 was 'Torrent details' with a
    PagerTabStrip (current tab 'Info' centred [504,286][577,343], next
    tab 'Files' clipped at the right edge). The old loop then swiped at
    y=400 (tab strip) plus a vertical page scroll, landed back on the
    torrent LIST (details1), opened the list overflow (only 'Open
    torrent'), and its blind back() to close that menu exited the app
    to the launcher (details2); the remaining iterations swiped on the
    launcher/app drawer. So: classify every dump, act only in the
    state the action belongs to, never back() blindly, and recover
    from list/launcher by reopening the torrent instead of swiping on.
    """
    labels = {(n.get("text") or "").strip() for n in nodes(r)}
    rids = " ".join(n.get("resource-id", "") for n in nodes(r))
    if "aerr_close" in rids or any("keeps stopping" in x or "has stopped" in x
                                   for x in labels):
        return "crash"
    if "nexuslauncher" in rids:
        return "launcher"
    if "Torrent details" in labels:
        return "details"
    if "server_name" in rids and "Parity Tracker 78" in labels:
        return "list"
    if labels and labels <= {"Open torrent"}:
        return "menu"
    return "other"

def _crash_logcat(tag):
    """Print the app's crash excerpt so a deterministic crash is
    diagnosable from the log (and buggy vs fixed can be compared
    via MODE=explore / explore-fixed) instead of a bare UI dump."""
    out = adb("shell", "logcat", "-d", "-t", "400").stdout
    keep = [ln for ln in out.splitlines()
            if any(k in ln for k in ("AndroidRuntime", "FATAL EXCEPTION",
                                     "transmissionremote", "Process net.yupol"))]
    print("CRASH LOGCAT", tag, "\n".join(keep[-40:]) or "(no crash lines)",
          flush=True)

def _relaunch(tag):
    adb("shell", "am", "force-stop", PKG); time.sleep(1)
    adb("shell", "monkey", "-p", PKG, "-c",
        "android.intent.category.LAUNCHER", "1"); time.sleep(5)
    r = dump_all(tag + "-relaunched")
    if find(r, rid="permission_deny_button"):
        tap_rid("permission_deny_button", tag + "-deny-notif"); time.sleep(2)
    return r

def reopen_torrent(tag, why):
    """Recover to the details screen from list/launcher/crash/other.

    Explore 51278252171 (buggy): tapping the torrent exited to the
    launcher, relaunch reached the list, tapping again showed
    'Transmission Remote keeps stopping'. Retry the whole
    dismiss-crash -> relaunch -> list -> tap cycle up to 3 opens
    (transient first-open crash vs deterministic details crash);
    if every open crashes, raise with the logcat excerpt -- that
    shape needs MODE=explore-fixed comparison, not more retries,
    and must not be read as the tracker bug either way."""
    print(f"open_trackers: recovering from {why}", flush=True)
    last = None
    for attempt in range(2):  # deterministic crash: do not reopen 3x
        r = dump_all(tag + f"-recover-probe{attempt}")
        state = screen_state(r)
        if state == "crash":
            _crash_logcat(tag + f"-attempt{attempt}")
            close = find(r, rid="aerr_close") or find(r, substr="Close app")
            if close:
                tap_node(close[0]); time.sleep(2)
            state = "launcher"
        if state in ("launcher", "other"):
            _relaunch(tag + f"-recover{attempt}")
        r = ensure_torrent_list(tag + f"-recover{attempt}")
        torrent = find(r, substr="Parity Tracker 78") or find(r, substr="Parity Tracker")
        if not torrent:
            raise RuntimeError(f"torrent row vanished on recover ui={texts(r)}")
        tap_node(torrent[0]); time.sleep(3)
        r = dump_all(tag + f"-recover-details{attempt}")
        if find(r, rid="permission_deny_button"):
            tap_rid("permission_deny_button", tag + "-deny-notif2"); time.sleep(2)
            r = dump_all(tag + f"-recover-details{attempt}b")
        last = screen_state(r)
        print(f"reopen attempt {attempt}: landed on {last}", flush=True)
        if last == "details":
            return r
        if last in ("crash", "launcher"):
            _crash_logcat(tag + f"-open{attempt}")
            # Avoid another identical reopen: ensure the torrent has
            # downloading seconds (transferSpeed divide-by-zero), then
            # try the long-press menu route which may reach Trackers
            # without rendering the Info page at all.
            try:
                ids = [t["id"] for t in torrents()
                       if t["name"] == "Parity Tracker 78"]
                rpc("torrent-start", {"ids": ids}); time.sleep(4)
                rpc("torrent-stop", {"ids": ids}); time.sleep(1)
                print("reopen: torrent start/stop for secondsDownloading",
                      [{k: t.get(k) for k in ("status", "secondsDownloading")}
                       for t in torrents()], flush=True)
            except Exception as e:
                print("reopen: torrent start/stop failed", e, flush=True)
            continue
        break
    raise RuntimeError(f"reopen torrent landed on {last} after retries "
                       f"(deterministic crash? compare MODE=explore-fixed) ui={texts(r)}")

def try_longpress_trackers(tag):
    """Alternative route avoiding the Info page (and its crash):
    long-press torrent -> Trackers/Edit trackers menu entry.
    Returns True only if a Trackers screen is actually reached."""
    try:
        r = ensure_torrent_list(tag + "-lp")
    except Exception as e:
        print("longpress route: no list", e, flush=True); return False
    torrent = find(r, substr="Parity Tracker 78")
    if not torrent:
        return False
    long_press(torrent[0]); r = dump_all(tag + "-lp-menu")
    print("LONGPRESS MENU", texts(r), flush=True)
    for lab in ("Trackers", "Edit trackers", "Tracker", "Properties"):
        hit = [n for n in nodes(r)
               if (n.get("text") or "").strip().lower() == lab.lower()]
        if hit:
            tap_node(hit[0]); time.sleep(2)
            r = dump_all(tag + "-lp-trackers")
            if screen_state(r) != "crash":
                return True
    print("longpress route: no trackers entry in menu", flush=True)
    if screen_state(r) in ("menu", "other"):
        back(); time.sleep(1)
    return False


def open_trackers(tag, second=False):
    r = ensure_torrent_list(tag)
    torrent = find(r, substr="Parity Tracker 78") or find(r, substr="Parity Tracker")
    if second:
        # second route: long-press torrent -> menu entry for trackers/details
        long_press(torrent[0]); r = dump_all(tag + "-longpress-menu")
        try:
            tap_any(["tracker"], ["Trackers", "Edit trackers", "Properties", "Details"], tag + "-menu-trackers")
        except Exception as e:
            print("second-route menu has no trackers entry, opening torrent instead:", e, flush=True)
            # Close the menu only if it is still up, then re-find the
            # torrent on a fresh list dump (old node may be stale, and
            # back() on the list itself exits the app).
            r = dump_all(tag + "-longpress-close-probe")
            if screen_state(r) in ("menu", "other"):
                back(); time.sleep(1)
            r = reopen_torrent(tag, "second-route menu")
    else:
        tap_node(torrent[0]); time.sleep(2)
    # Torrent details tabs (Info -> Files -> ... -> Trackers): advance
    # ONE tab per iteration and re-classify. First try tapping the
    # next-tab title at the right edge of the PagerTabStrip (Files in
    # details0); if that does not move, swipe the pager content well
    # below the tab strip. No vertical scroll, no overflow, no back().
    seen_tabs = []
    recoveries = 0
    last_tabs, last_action, swipe_bad = None, None, False
    for i in range(12):
        r = dump_all(tag + f"-details{i}")
        state = screen_state(r)
        label_hit = [n for n in find(r, substr="Trackers")
                     if "tracker" in n.get("text", "").lower()]
        if state == "details" and label_hit:
            tap_node(label_hit[0]); time.sleep(2); dump_all(tag + "-trackers-tab"); return
        if state != "details":
            if last_action == "swipe":
                swipe_bad = True  # swipe left details; tap titles only now
            recoveries += 1
            if recoveries > 2:
                raise RuntimeError(f"kept leaving details (state={state}, "
                                   f"tabs seen={seen_tabs}) ui={texts(r)}")
            # Crash/launcher: try long-press route first (avoids
            # reopening the crashing Info page), else reopen once.
            if try_longpress_trackers(tag + f"-alt{i}"):
                return
            r = reopen_torrent(tag, f"state={state} at details{i}")
            last_tabs, last_action = None, None
            continue
        tabs = tuple((n.get("text") or "").strip() for n in nodes(r)
                     if (n.get("text") or "").strip() in
                     ("Info", "Files", "Peers", "Trackers", "General", "Options"))
        print(f"open_trackers details{i} tabs visible={tabs}", flush=True)
        seen_tabs += [t for t in tabs if t not in seen_tabs]
        # Next-tab title sits at the right edge (centre x > 900 in
        # details0); the centred title is the current tab, do not tap it.
        # Prefer tapping it; swipe only if a tap left the titles
        # unchanged (title not clickable) and a swipe has not already
        # thrown us out of details once.
        nxt = [n for n in nodes(r) if (n.get("text") or "").strip() in tabs
               and center(n)[0] > 900]
        if nxt and not (tabs == last_tabs and last_action == "tap" and not swipe_bad):
            print("open_trackers: tapping next-tab title",
                  (nxt[0].get("text") or "").strip(), nxt[0].get("bounds"), flush=True)
            tap_node(nxt[0]); time.sleep(2); last_action = "tap"
        elif not swipe_bad:
            print("open_trackers: swiping pager left (content area)", flush=True)
            adb("shell", "input", "swipe", "850", "1200", "250", "1200", "300")
            time.sleep(2); last_action = "swipe"
        else:
            raise RuntimeError(f"cannot advance tabs {tabs} (tap stuck, "
                               f"swipe leaves details) ui={texts(r)}")
        last_tabs = tabs
    raise RuntimeError(f"Trackers tab not found (tabs seen={seen_tabs}) ui={texts(r)}")

def do_task(tag, second=False):
    open_trackers(tag, second=second)
    r = dump_all(tag + "-trackers")
    # Add-tracker affordance: labelled button, + FAB, or overflow item
    try:
        tap_any(["add_tracker", "add"], ["Add tracker", "Add"], tag + "-add-tracker",
                descs=["Add tracker", "Add"])
    except Exception as e:
        print("add-tracker direct tap failed, trying overflow:", e, flush=True)
        tap_desc("More options", tag + "-trackers-overflow", timeout=8); time.sleep(1)
        dump_all(tag + "-trackers-menu")
        tap_any(["add"], ["Add tracker", "Add"], tag + "-add-tracker-menu")
    time.sleep(2); r = dump_all(tag + "-add-dialog")
    es = edits(r)
    if not es:
        raise RuntimeError(f"add-tracker dialog has no EditText ui={texts(r)}")
    type_into(es[0], TRACKER, tag + "-tracker-url")  # dump shows any auto-prepend
    dump_all(tag + "-before-add")
    tap_any(["ok", "add", "save", "done"], ["Add", "OK", "Save", "Done"], tag + "-confirm-add")
    time.sleep(3); r = dump_all(tag + "-after-add")
    # Back towards the list, but never from the list itself: back()
    # there exits to the launcher (explore 51275853650). At most two
    # backs (trackers tab -> details -> list), each state-checked.
    for _ in range(2):
        if screen_state(r) == "list":
            break
        back(); time.sleep(1); r = dump_all(tag + "-back-list")
    print("do_task end state:", screen_state(r), flush=True)

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    install(apk)
    adb("shell", "pm", "grant", PKG, "android.permission.POST_NOTIFICATIONS")
    launch(tag); setup_server(tag); do_task(tag, second=second)
    after = get()
    for _ in range(10):  # allow async RPC save to land
        if after.get("trackers"):
            break
        time.sleep(1); after = get()
    print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after,
            "route": "long-press-menu" if second else "torrent-details"}

def main():
    mode = os.environ.get("MODE", "full")
    buggy = os.environ["BUGGY_APK"]; fixed = os.environ["FIXED_APK"]
    results = []
    if mode == "explore":
        try:
            results.append(arm(buggy, "explore-buggy"))
        except Exception as e:
            # Deterministic-crash comparison: record the buggy failure
            # (not a pass), then run the fixed APK the same way so the
            # log shows whether the crash is buggy-only or both.
            print("explore-buggy FAILED, running explore-fixed comparison:",
                  e, flush=True)
            results.append({"tag": "explore-buggy", "error": str(e)[:500],
                            "after": get()})
            try:
                results.append(arm(fixed, "explore-fixed"))
            except Exception as e2:
                results.append({"tag": "explore-fixed",
                                "error": str(e2)[:500], "after": get()})
                print("explore-fixed also FAILED:", e2, flush=True)
            json.dump(results, open(os.path.join(
                os.environ.get("EVIDENCE_DIR", "evidence"),
                "app-results.json"), "w"), indent=2)
            print(json.dumps(results, indent=2))
            raise
    elif mode == "explore-fixed":
        results.append(arm(fixed, "explore-fixed"))
    else:
        for i in range(1, 4):
            results.append(arm(buggy, f"buggy-{i}"))
        for i in range(1, 4):
            results.append(arm(fixed, f"fixed-{i}"))
        try:
            results.append(arm(buggy, "second-route", second=True))
        except Exception as e:
            print("second-route failed, omitting for ROUTE-DEPENDENT:", e, flush=True)
    json.dump(results, open(os.path.join(os.environ.get("EVIDENCE_DIR", "evidence"), "app-results.json"), "w"), indent=2)
    print(json.dumps(results, indent=2))

if __name__ == "__main__":
    main()
