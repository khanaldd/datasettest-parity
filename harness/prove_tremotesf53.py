#!/usr/bin/env python3
"""tremotesf-53 prove harness (LOCAL PREP ONLY, not run/pushed).
Variant of harness/prove_tremotesf292.py. Differences vs 292:
- port 12001 (292 pilot: 12000), Transmission 3.00 server
- seed alt-speed-enabled=false, down=up=50 (292: true, 50/60)
- task taps the Alternative speed limits checkbox to enable fields first
- buggy expectation down=111, up=111 (292: down=222, up=60):
  2.3.2 registered the upload listener on the download field, so typing
  download 111 sends down=111 AND up=111; upload field has no listener.
- old (2021) UI resource-ids unverified: rid first, label/text fallbacks,
  every screen dumped to evidence for an explore run.
"""
import os, sys, json, time, urllib.request, urllib.error
sys.path.insert(0, os.path.dirname(__file__))
from ui import *
RPC = "http://127.0.0.1:12001/transmission/rpc"
SID = None
def rpc(method, args=None):
    global SID
    for _ in range(3):
        req = urllib.request.Request(RPC, data=json.dumps({"method": method, "arguments": args or {}}).encode(),
            headers={"Content-Type": "application/json", **({"X-Transmission-Session-Id": SID} if SID else {})})
        try:
            with urllib.request.urlopen(req, timeout=15) as r: return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code == 409: SID = e.headers.get("X-Transmission-Session-Id"); continue
            raise
    raise RuntimeError("rpc session")
def seed():
    rpc("session-set", {"alt-speed-enabled": False, "alt-speed-down": 50, "alt-speed-up": 50}); time.sleep(0.5)
    return get()
def get():
    a = rpc("session-get")["arguments"]
    return {"down": a.get("alt-speed-down"), "up": a.get("alt-speed-up"), "enabled": a.get("alt-speed-enabled")}
PKG = "org.equeim.tremotesf"
def install(apk):
    adb("uninstall", PKG); r = adb("install", "-r", apk); print("install", apk, r.stdout, r.stderr, flush=True)
    if "Success" not in r.stdout: raise RuntimeError("install failed " + r.stdout + r.stderr)
    adb("shell", "pm", "clear", PKG)
def launch():
    adb("shell", "monkey", "-p", PKG, "-c", "android.intent.category.LAUNCHER", "1"); time.sleep(4); r=dump("launch")
    if find(r,rid="permission_deny_button"): tap_rid("permission_deny_button","deny-notif"); time.sleep(2)
def set_field(rids, labels, val, name):
    r = dump(name + "-probe")
    for rid in rids:
        if find(r, rid=rid): set_field_by_rid(rid, val, name); return
    for lab in labels:
        try: set_field_by_label(lab, val, name); return
        except Exception as e: print("set_field skip", lab, e, flush=True)
    raise RuntimeError("no field " + name + " ui=" + str(texts(r)))
def tap_any(rids, labels, name):
    r = dump(name + "-probe")
    for rid in rids:
        if find(r, rid=rid): tap_rid(rid, name); return
    for lab in labels:
        try: tap_text(lab, name, timeout=5); return
        except Exception as e: print("tap_any skip", lab, e, flush=True)
    raise RuntimeError("no tap target " + name + " ui=" + str(texts(r)))
def setup_server(tag):
    r = dump(tag + "-setup0"); print("SETUP UI", texts(r), flush=True)
    set_field(["id/name_edit"], ["Name"], "parity", tag + "-name")
    set_field(["id/address_edit"], ["Address", "Host"], "10.0.2.2", tag + "-addr")
    set_field(["id/port_edit"], ["Port"], "12001", tag + "-port")
    back()  # hide keyboard
    dump(tag + "-setup-filled")
    tap_any(["id/done","id/save_button"], ["Save", "OK", "Add"], tag + "-save")
    time.sleep(5); r = dump(tag + "-after-setup"); print("AFTER SETUP", texts(r), flush=True)
    t = " ".join([(x[0] or "") for x in texts(r)])
    if "Connection error" in t: raise RuntimeError("connection error after setup (cleartext gate?): " + t)
def enable_alt_checkbox(tag):
    """Tap Alternative speed limits checkbox only if currently unchecked."""
    for i in range(4):
        r = dump(tag + f"-altcb{i}")
        cands = [n for n in nodes(r) if "alternative" in (n.get("text", "") + " " + n.get("content-desc", "") + " " + n.get("resource-id", "")).lower()
                 and "speed" in (n.get("text", "") + " " + n.get("resource-id", "")).lower()
                 and "edit" not in n.get("resource-id", "").lower()]
        checkable = [n for n in nodes(r) if n.get("checkable") == "true"]
        print("ALT CB cands", [(n.get("text"), n.get("resource-id"), n.get("class"), n.get("checked")) for n in cands],
              "checkable", [(n.get("text"), n.get("resource-id"), n.get("checked")) for n in checkable], flush=True)
        target = None
        for n in cands + checkable:
            if n.get("checked") == "true":
                print("alt already enabled, not tapping", flush=True); return
            if n.get("checkable") == "true" or "checkbox" in n.get("class", "").lower() or "switch" in n.get("class", "").lower():
                target = n; break
        if target is None and cands: target = cands[0]  # label row toggles in most pref UIs
        if target is not None:
            tap_node(target); time.sleep(1.5); dump(tag + "-altcb-after"); return
        adb("shell", "input", "swipe", "540", "1800", "540", "700", "300"); time.sleep(1)
    raise RuntimeError("alternative speed limits checkbox not found ui=" + str(texts(r)))
def do_task(tag, second=False):
    # 292 route: transmission_settings -> server_settings -> Speed.
    # 53 pack route: Server settings -> Speed. Try 292 rids, fall back to text.
    try: tap_rid("id/transmission_settings", tag + "-tsettings", timeout=8)
    except Exception:
        # old UI: overflow menu
        tap_desc("More options", tag + "-overflow", timeout=8); time.sleep(1)
        r = dump(tag + "-menu"); print("MENU", texts(r), flush=True)
        tap_text("Server settings", tag + "-tsettings-txt", timeout=8)
    time.sleep(2); r = dump(tag + "-serversettings"); print("SS", texts(r), flush=True)
    if find(r, rid="id/server_settings"):
        tap_rid("id/server_settings", tag + "-serversettings-tap"); time.sleep(2)
        r = dump(tag + "-serversettings2"); print("SS2", texts(r), flush=True)
    for i in range(4):
        r = dump(tag + f"-ss{i}"); t = [x[0] for x in texts(r)]
        if any(x and x.strip() == "Speed" for x in t): tap_text("Speed", tag + "-speed"); break
        adb("shell", "input", "swipe", "540", "1800", "540", "700", "300"); time.sleep(1)
    else: raise RuntimeError("Speed entry not found " + str(texts(r)))
    time.sleep(2); r = dump(tag + "-speedpage"); print("SPEED", texts(r), flush=True)
    enable_alt_checkbox(tag)
    dump(tag + "-before-save")
    if not second:
        set_field(["alternative_download_speed_limit_edit"], ["Download speed limit", "Download"], "111", tag + "-dl")
        set_field(["alternative_upload_speed_limit_edit"], ["Upload speed limit", "Upload"], "222", tag + "-ul")
    else:
        # second route: reversed order; buggy still ends 111/111 (upload field inert)
        set_field(["alternative_upload_speed_limit_edit"], ["Upload speed limit", "Upload"], "222", tag + "-ul2")
        set_field(["alternative_download_speed_limit_edit"], ["Download speed limit", "Download"], "111", tag + "-dl2")
    back(); dump(tag + "-after-save"); time.sleep(2); back(); time.sleep(2)
def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    install(apk); launch(); setup_server(tag); do_task(tag, second=second)
    time.sleep(2); after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}
def main():
    mode = os.environ.get("MODE", "full")
    buggy = os.environ["BUGGY_APK"]; fixed = os.environ["FIXED_APK"]
    results = []
    if mode == "explore":
        results.append(arm(buggy, "explore-buggy"))
    else:
        for i in range(1, 4): results.append(arm(buggy, f"buggy-{i}"))
        for i in range(1, 4): results.append(arm(fixed, f"fixed-{i}"))
        results.append(arm(buggy, "second-route", second=True))
    json.dump(results, open(os.path.join(os.environ.get("EVIDENCE_DIR", "evidence"), "app-results.json"), "w"), indent=2)
    print(json.dumps(results, indent=2))
if __name__ == "__main__": main()
