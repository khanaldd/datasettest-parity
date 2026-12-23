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
import os, sys, json, time, hashlib, base64, urllib.request, urllib.error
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

def _benc(x):
    if isinstance(x, int):
        return b"i" + str(x).encode() + b"e"
    if isinstance(x, (bytes, str)):
        b = x if isinstance(x, bytes) else x.encode()
        return str(len(b)).encode() + b":" + b
    if isinstance(x, list):
        return b"l" + b"".join(_benc(i) for i in x) + b"e"
    if isinstance(x, dict):
        return b"d" + b"".join(_benc(k) + _benc(x[k]) for k in sorted(x)) + b"e"
    raise TypeError(x)

def metainfo(name):
    """Synthetic private trackerless .torrent (1 MiB, no peers possible).
    Real metainfo matters: metadata-less magnets bypassed the download
    queue in the explore run (both status=4, queued never 3)."""
    piece_len, total = 16384, 1048576
    pieces = b"".join(hashlib.sha1(f"parity-made-up-{name}-{i}".encode()).digest()
                       for i in range(total // piece_len))
    info = {b"name": name.encode(), b"piece length": piece_len,
            b"pieces": pieces, b"length": total, b"private": 1}
    return base64.b64encode(_benc({b"info": info,
                                   b"created by": b"parity-made-up"})).decode()



def torrents():
    return rpc("torrent-get", {"fields": ["id", "name", "status", "queuePosition",
               "isStalled", "metadataPercentComplete", "percentDone",
               "errorString"]})["arguments"]["torrents"]


def status_of(name):
    ts = [t for t in torrents() if t["name"] == name]
    return ts[0]["status"] if ts else None


def wait_status(name, want, timeout=45, raise_on_timeout=True):
    t0 = time.time(); seen = []
    while time.time() - t0 < timeout:
        s = status_of(name); seen.append(s)
        if s == want:
            return s
        time.sleep(1)
    print(f"wait_status {name} want={want} seen={seen[-10:]} "
          f"all={[(t['name'], t['status'], t.get('isStalled'), t.get('metadataPercentComplete')) for t in torrents()]}",
          flush=True)
    if raise_on_timeout:
        raise RuntimeError(f"seed gate: {name} status never {want}, seen={seen[-10:]} "
                           f"all={[(t['name'], t['status']) for t in torrents()]}")
    return None



def seed():
    ids = [t["id"] for t in torrents()]
    if ids:
        rpc("torrent-remove", {"ids": ids, "delete-local-data": True}); time.sleep(1)
    # queue-stalled off: a peerless torrent must still count against the
    # single download slot, else the queued torrent is promoted to 4.
    rpc("session-set", {"download-queue-enabled": True, "download-queue-size": 1,
                        "queue-stalled-enabled": False,
                        "dht-enabled": False, "pex-enabled": False, "lpd-enabled": False})
    sess = rpc("session-get")["arguments"]
    print("seed session queue", {k: sess.get(k) for k in
          ("download-queue-enabled", "download-queue-size", "queue-stalled-enabled")},
          flush=True)
    if not sess.get("download-queue-enabled") or sess.get("download-queue-size") != 1:
        raise RuntimeError(f"seed gate: queue session-set did not stick {sess.get('download-queue-size')}")
    print("seed add active", rpc("torrent-add",
          {"metainfo": metainfo("parity-active"), "paused": False}), flush=True)
    wait_status("parity-active", 4)  # downloading: holds the single queue slot
    print("seed add queued (paused)", rpc("torrent-add",
          {"metainfo": metainfo("parity-queued"), "paused": True}), flush=True)
    qid = [t["id"] for t in torrents() if t["name"] == "parity-queued"][0]
    print("seed start queued (torrent-start, not start-now)",
          rpc("torrent-start", {"ids": [qid]}), flush=True)
    if wait_status("parity-queued", 3, timeout=20, raise_on_timeout=False) is None:
        # Fallback once: stop, re-assert queue, start again; dumps above show why.
        print("seed fallback: stop + re-assert queue + torrent-start", flush=True)
        rpc("torrent-stop", {"ids": [qid]}); time.sleep(1)
        rpc("session-set", {"download-queue-enabled": True, "download-queue-size": 1,
                            "queue-stalled-enabled": False})
        rpc("torrent-start", {"ids": [qid]})
        wait_status("parity-queued", 3, timeout=30)
    before = {"parity-active_status": status_of("parity-active"),
              "parity-queued_status": status_of("parity-queued")}
    print("seed torrents", [(t["name"], t["status"], t.get("queuePosition"),
          t.get("isStalled"), t.get("metadataPercentComplete")) for t in torrents()], flush=True)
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

def _start_now_node(r):
    for lab in ["Start Now", "Start now"]:
        hit = [n for n in find(r, substr=lab) if n.get("text", "").strip() == lab]
        if hit:
            return hit[0]
    return None

def tap_start_now(tag, allow_overflow=True):
    r = dump_all(tag + "-menu")
    # Exact "Start Now" first; never tap plain Start/Resume (that is the other,
    # also-reversed action and would invalidate the arm).
    hit = _start_now_node(r)
    if hit is not None:
        tap_node(hit); time.sleep(2); dump_all(tag + "-after-start-now"); return
    if not allow_overflow:
        raise RuntimeError(f"'Start Now' not in menu ui={texts(r)}")
    # Explore 51275863481: long-press opens a contextual action bar
    # (Done / "1 torrent selected" / Start / Pause / More options) with
    # the queued torrent selected; "Start Now" is not on the bar, so it
    # must be in the action bar's "More options" overflow. Two
    # "More options" nodes exist (underlying toolbar + action bar);
    # the action bar's is the upper one (smaller centre-y).
    over = [n for n in nodes(r)
            if (n.get("content-desc") or "").strip() == "More options"]
    if not over:
        raise RuntimeError(f"'Start Now' not in menu and no More options ui={texts(r)}")
    over.sort(key=lambda n: (center(n)[1], -center(n)[0]))
    print("tap action-bar More options", over[0].get("bounds"),
          "candidates", [n.get("bounds") for n in over], flush=True)
    tap_node(over[0])
    for i in range(6):
        time.sleep(1.2)
        r = dump_all(f"{tag}-overflow-menu-{i}")
        hit = _start_now_node(r)
        if hit is not None:
            # 51301055076: tap on title centre left menu OPEN (no request
            # sent, fixed stayed queued; RPC probe forced 4). Tap row at
            # several x offsets until the menu actually closes.
            for xoff in (700, 812, 620, 950):
                print("tap Start Now from overflow", hit.get("bounds"), "x", xoff, flush=True)
                adb("shell", "input", "swipe", str(xoff), str(center(hit)[1]), str(xoff), str(center(hit)[1]), "120"); time.sleep(2)
                r2 = dump_all(tag + "-after-start-now")
                if _start_now_node(r2) is None:
                    return
                hit = _start_now_node(r2)
            for keys in (["19","19","66"],["20","66"],["66"]):
                for k in keys: adb("shell", "input", "keyevent", k); time.sleep(0.5)
                time.sleep(2); r2 = dump_all(tag + "-after-start-now-keys")
                if _start_now_node(r2) is None: return
            raise RuntimeError("Start Now menu item tap never closed menu")
    raise RuntimeError(f"'Start Now' not in overflow menu ui={texts(r)}")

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
            # Overflow already open here; don't tap More options again
            # (that would just close it) -- fail to the list fallback.
            tap_start_now(tag + "-details", allow_overflow=False)
        except Exception as e:
            print("second-route details menu failed, falling back to list long-press:", e, flush=True)
            back(); time.sleep(1); back(); time.sleep(1)  # close overflow, then leave details (51285346300)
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
    if after.get("status") != 4:
        qid = [t["id"] for t in torrents() if t["name"] == "parity-queued"][0]
        print(tag, "RPC probe torrent-start-now", rpc("torrent-start-now", {"ids": [qid]}), flush=True)
        time.sleep(3); print(tag, "RPC probe status", get(), flush=True)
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
