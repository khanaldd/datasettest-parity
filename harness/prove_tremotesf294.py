#!/usr/bin/env python3
"""tremotesf-294 prove harness (LOCAL PREP ONLY, not run/pushed).

Bug: Tremotesf 2.10.2 "Start Now" sends torrent-start (reversed branches), so a
queued torrent stays queued (status 3) when the download queue is full. Fixed
2.11.0 sends torrent-start-now -> status 4. Website "Resume now" -> status 4.
Port 12111; same APK pair/server/setup UI as proven tremotesf-292 (rids known),
only seed + task differ. EXPLORE FIRST (MODE=explore buggy; explore-fixed for
fixed): every screen dumped, rid -> label fallbacks.
Full mode: buggy x3, fixed x3, second-route x1 (buggy via torrent
properties/details Start Now - the fix touched both list and properties VMs).
Seed/check per pack: queue-size=1, parity-active downloading (4) holds the slot,
parity-queued queued (3); check torrent-get status for parity-queued.
Made-up synthetic magnets only, no trackers/peers, no auth.
"""
import os, sys, json, time, hashlib, urllib.request, urllib.error
sys.path.insert(0, os.path.dirname(__file__))
from ui import *

RPC = "http://127.0.0.1:12111/transmission/rpc"
PKG = "org.equeim.tremotesf"
SID = None

def rpc(method, args=None):
    global SID
    last = None
    for _ in range(30):
        req = urllib.request.Request(RPC, data=json.dumps({"method": method, "arguments": args or {}}).encode(),
            headers={"Content-Type": "application/json", **({"X-Transmission-Session-Id": SID} if SID else {})})
        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code == 409:
                SID = e.headers.get("X-Transmission-Session-Id"); continue
            raise
        except Exception as e:
            last = e; time.sleep(2)
    raise RuntimeError(f"rpc unreachable: {last}")

def magnet(name):
    infohash = hashlib.sha1(("parity-made-up-" + name).encode()).hexdigest()
    return f"magnet:?xt=urn:btih:{infohash}&dn={name}"

def torrents():
    return rpc("torrent-get", {"fields": ["id", "name", "status"]})["arguments"]["torrents"]

def status_of(name):
    ts = [t for t in torrents() if t["name"] == name]
    return ts[0]["status"] if ts else None

def wait_status(name, want, timeout=45):
    t0 = time.time(); seen = []
    while time.time() - t0 < timeout:
        s = status_of(name); seen.append(s)
        if s == want:
            return s
        time.sleep(1)
    raise RuntimeError(f"seed gate: {name} status never {want}, seen={seen[-10:]} "
                       f"all={[(t['name'], t['status']) for t in torrents()]}")

def seed():
    rpc("session-set", {"download-queue-enabled": True, "download-queue-size": 1,
                        "dht-enabled": False, "pex-enabled": False, "lpd-enabled": False})
    ids = [t["id"] for t in torrents()]
    if ids:
        rpc("torrent-remove", {"ids": ids, "delete-local-data": True}); time.sleep(1)
    print("seed add active", rpc("torrent-add", {"filename": magnet("parity-active"), "paused": False}), flush=True)
    wait_status("parity-active", 4)  # downloading: holds the single queue slot
    print("seed add queued", rpc("torrent-add", {"filename": magnet("parity-queued"), "paused": False}), flush=True)
    wait_status("parity-queued", 3)  # queuedDL behind parity-active
    before = {"parity-active_status": status_of("parity-active"),
              "parity-queued_status": status_of("parity-queued")}
    if before != {"parity-active_status": 4, "parity-queued_status": 3}:
        raise RuntimeError(f"seed gate: queue not holding {before}")
    return before

def get():
    return {"status": status_of("parity-queued")}

# ---------- UI helpers ----------
def dump_all(name):
    r = dump(name)
    print("UI", name, texts(r), flush=True)
    return r

def tap_any(rids, labels, name):
    r = dump_all(name + "-probe")
    for rid in rids:
        if find(r, rid=rid):
            tap_rid(rid, name); return
    for lab in labels:
        try:
            tap_text(lab, name, timeout=5); return
        except Exception as e:
            print("tap_any skip", lab, e, flush=True)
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

def setup_server(tag):
    # Same setup UI/rids as proven tremotesf-292, port 12111.
    r = dump_all(tag + "-setup0")
    set_field_by_rid("id/name_edit", "parity", tag + "-name")
    set_field_by_rid("id/address_edit", "10.0.2.2", tag + "-addr")
    set_field_by_rid("id/port_edit", "12111", tag + "-port")
    back()  # hide keyboard
    dump_all(tag + "-setup-filled")
    tap_rid("id/save_button", tag + "-save")
    time.sleep(5); r = dump_all(tag + "-after-setup")
    t = " ".join((x[0] or "") for x in texts(r))
    if "Connection error" in t:
        raise RuntimeError("connection error after setup: " + t)
    if "parity-queued" not in t:
        print("WARN parity-queued not visible after setup, texts:", t, flush=True)

def tap_start_now(tag):
    r = dump_all(tag + "-menu")
    # Exact "Start Now" first; never tap plain Start/Resume (that is the other,
    # also-reversed action and would invalidate the arm).
    for lab in ["Start Now", "Start now"]:
        hit = [n for n in find(r, substr=lab) if n.get("text", "").strip() == lab]
        if hit:
            tap_node(hit[0]); time.sleep(2); dump_all(tag + "-after-start-now"); return
    raise RuntimeError(f"'Start Now' not in menu ui={texts(r)}")

def do_task(tag, second=False):
    r = dump_all(tag + "-list")
    queued = find(r, substr="parity-queued")
    if not queued:
        raise RuntimeError(f"parity-queued not in torrent list ui={texts(r)}")
    if not second:
        long_press(queued[0])
        tap_start_now(tag)
    else:
        # second route: open torrent properties/details, Start Now there
        tap_node(queued[0]); time.sleep(2); dump_all(tag + "-details")
        try:
            tap_desc("More options", tag + "-details-overflow", timeout=8); time.sleep(1)
            tap_start_now(tag + "-details")
        except Exception as e:
            print("second-route details menu failed, falling back to list long-press:", e, flush=True)
            back(); time.sleep(1)
            r = dump_all(tag + "-list2")
            queued = find(r, substr="parity-queued")
            if not queued:
                raise RuntimeError(f"parity-queued gone after details fallback ui={texts(r)}")
            long_press(queued[0]); tap_start_now(tag)

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    install(apk); launch(tag); setup_server(tag)
    # Re-verify the queue still holds right before the task (seed gate).
    held = {"parity-active_status": status_of("parity-active"),
            "parity-queued_status": status_of("parity-queued")}
    print(tag, "queue before task", held, flush=True)
    if held["parity-queued_status"] != 3:
        raise RuntimeError(f"seed gate: parity-queued not queued before task {held}")
    do_task(tag, second=second)
    # Poll: fixed should flip 3->4; buggy must stay 3. Sample for 12s either way.
    samples = []
    for _ in range(12):
        time.sleep(1); samples.append(status_of("parity-queued"))
        if samples[-1] == 4 and len(samples) >= 3:
            break
    after = get()
    print(tag, "status samples", samples, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after, "samples": samples,
            "route": "properties-start-now" if second else "list-long-press-start-now"}

def main():
    mode = os.environ.get("MODE", "full")
    buggy = os.environ["BUGGY_APK"]; fixed = os.environ["FIXED_APK"]
    results = []
    if mode == "explore":
        results.append(arm(buggy, "explore-buggy"))
    elif mode == "explore-fixed":
        results.append(arm(fixed, "explore-fixed"))
    else:
        for i in range(1, 4):
            results.append(arm(buggy, f"buggy-{i}"))
        for i in range(1, 4):
            results.append(arm(fixed, f"fixed-{i}"))
        results.append(arm(buggy, "second-route", second=True))
    json.dump(results, open(os.path.join(os.environ.get("EVIDENCE_DIR", "evidence"), "app-results.json"), "w"), indent=2)
    print(json.dumps(results, indent=2))

if __name__ == "__main__":
    main()
