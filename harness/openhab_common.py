#!/usr/bin/env python3
"""Shared openHAB prove harness (LOCAL PREP ONLY, not run/pushed/dispatched).

Explore-first: every screen is dumped (xml+png to EVIDENCE_DIR) and logged
before any tap decision, because app setup UI differs across 2.4/2.6,
2.10/2.11 and 3.8/3.9 and rids are unverified. Setup is a text/desc/rid
state machine (demo-mode off, local URL http://10.0.2.2:<port>, sitemap
'Parity'); task gestures prefer keyboard/accessibility increments on the
focused SeekBar/slider (DPAD_LEFT/RIGHT, deterministic clamp/feedback via
API poll) with tap-fraction / drag fallbacks, method logged per arm.

Server oracle is the REST API only: wait for item, attempt API item
create-or-update (OH4: admin-only, may 401 - item/sitemap are conf-file
seeded, logged not fatal), PUT state reset before each arm, GET check after.
No credentials anywhere (OH2.4 no auth; OH4.1 implicit user role seeded).
"""
import os, sys, json, time, re, urllib.request, urllib.error
sys.path.insert(0, os.path.dirname(__file__))
from ui import *  # adb, dump, find, nodes, center, tap_node, tap_text, texts, back

PKG = "org.openhab.habdroid"

# ---------- REST API oracle ----------
def http(port, method, path, body=None, ctype="text/plain"):
    req = urllib.request.Request(f"http://127.0.0.1:{port}{path}", method=method,
        data=body.encode() if isinstance(body, str) else body,
        headers={"Content-Type": ctype, "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status, r.read().decode(errors="replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode(errors="replace")

def wait_server(port, item, timeout=600):
    """openHAB first boot + BasicUI add-on install can take minutes."""
    t0 = time.time(); last = None
    while time.time() - t0 < timeout:
        try:
            code, body = http(port, "GET", f"/rest/items/{item}")
            last = (code, body[:200])
            if code == 200:
                code2, body2 = http(port, "GET", "/rest/sitemaps/parity")
                print("sitemap parity", code2, body2[:300], flush=True)
                if code2 == 200:
                    print("server ready", item, body[:300], flush=True); return
        except Exception as e:
            last = repr(e)
        time.sleep(5)
    raise RuntimeError(f"server/item/sitemap not ready in {timeout}s last={last}")

def api_seed_item(port, item, item_type, label):
    """API seed attempt per pack; conf-file seed is authoritative on OH4."""
    payload = json.dumps({"type": item_type, "name": item, "label": label})
    code, body = http(port, "PUT", f"/rest/items/{item}", payload, "application/json")
    print("api create-or-update item", item, code, body[:200], flush=True)
    return code

def get_raw(port, item):
    code, body = http(port, "GET", f"/rest/items/{item}")
    if code != 200: raise RuntimeError(f"GET item {code} {body[:300]}")
    return json.loads(body).get("state")

def reset_state(port, item, seed_state, normalize, seed_norm, timeout=120):
    t0 = time.time()
    while True:
        code, body = http(port, "PUT", f"/rest/items/{item}/state", seed_state)
        time.sleep(1)
        try:
            raw = get_raw(port, item); norm = normalize(raw)
        except Exception as e:
            raw, norm = repr(e), None
        print("reset", item, code, "raw=", raw, "norm=", norm, flush=True)
        if norm == seed_norm: return raw
        if time.time() - t0 > timeout:
            raise RuntimeError(f"seed state not reached: raw={raw} norm={norm} want={seed_norm}")
        time.sleep(3)

# ---------- app install / setup state machine ----------
def install(apk):
    adb("uninstall", PKG)
    r = adb("install", "-r", apk); print("install", apk, r.stdout, r.stderr, flush=True)
    if "Success" not in r.stdout: raise RuntimeError("install failed " + r.stdout + r.stderr)
    adb("shell", "pm", "clear", PKG)

def launch(tag):
    adb("shell", "monkey", "-p", PKG, "-c", "android.intent.category.LAUNCHER", "1")
    time.sleep(5); r = dump(tag + "-launch"); print("LAUNCH", texts(r), flush=True)
    if find(r, rid="permission_deny_button"):
        tap_rid_safe("permission_deny_button", tag + "-deny"); time.sleep(2)

def tap_rid_safe(rid, name):
    r = dump(name); f = find(r, rid=rid)
    if f: return tap_node(f[0])
    return None

def _exact(root, label):
    return [n for n in nodes(root) if n.get("text", "").strip().lower() == label.lower()]

def _contains(root, *subs):
    out = []
    for n in nodes(root):
        t = (n.get("text", "") + " " + n.get("content-desc", "")).lower()
        if any(s.lower() in t for s in subs): out.append(n)
    return out

def _edits(root):
    # 51299106414: Local server URL dialog field is AutoCompleteTextView
    return [n for n in nodes(root) if "EditText" in n.get("class", "")
            or "AutoCompleteTextView" in n.get("class", "")]

def _type_into(node, value, name):
    # clear_field() keycombination types GT/by into this AutoComplete
    # field (51314079290/51311684009). Field starts as hint only:
    # tap and type directly; verify exact, else long-press select-all.
    for attempt in range(3):
        tap_node(node); time.sleep(0.8)
        r = dump(name + f"-before-type{attempt}")
        vals = [(n.get("text") or "") for n in _edits(r)]
        print("openhab field before type", vals, flush=True)
        if any(v == value for v in vals):
            return
        if any(v and v not in ("Local server URL",) for v in vals):
            x, y = center(node)
            adb("shell", "input", "swipe", str(x), str(y), str(x), str(y), "900")
            time.sleep(1)
            r = dump(name + "-selectall")
            hit = [n for n in nodes(r) if (n.get("text") or "") == "Select all"
                   or (n.get("content-desc") or "") == "Select all"]
            if hit:
                tap_node(hit[0]); time.sleep(0.8)
            else:
                continue
        adb("shell", "input", "text", value.replace(" ", "%s")); time.sleep(0.8)
        r = dump(name + f"-typed{attempt}")
        vals = [(n.get("text") or "") for n in _edits(r)]
        print("openhab field after type", vals, flush=True)
        if any(v == value for v in vals):
            return

def setup_server(tag, port, widget_label):
    """Drive first-launch setup to the seeded sitemap. Dumps every screen."""
    url = f"http://10.0.2.2:{port}"
    url_done = demo_done = False; seen = {}
    for step in range(30):
        r = dump(f"{tag}-setup{step}"); tx = texts(r)
        print(f"SETUP {step} url_done={url_done} demo_done={demo_done}", tx, flush=True)
        flat = " | ".join([(x[0] or "") + " " + (x[1] or "") for x in tx]).lower()
        if "isn't responding" in flat:
            rid = "aerr_close" if ("system ui" in flat or "launcher" in flat) else "aerr_wait"
            hit = [n for n in nodes(r) if (n.get("resource-id") or "").endswith(rid)]
            if hit:
                print("openhab dismiss ANR via", rid, flush=True)
                tap_node(hit[0]); time.sleep(4); continue
        if find(r, rid="permission_deny_button"):
            tap_rid_safe("permission_deny_button", tag + "-deny2"); time.sleep(1); continue
        if _contains(r, "unsaved changes"):
            # 51301504067: back() from Edit server looped Unsaved dialog
            save = [n for n in nodes(r) if (n.get("text") or "") == "Save"]
            if save: tap_node(save[0]); time.sleep(3); continue
        if _exact(r, "Edit server") and url_done:
            save = [n for n in nodes(r) if (n.get("content-desc") or "") == "Save"
                    or (n.get("resource-id") or "").endswith("/save")]
            if save: tap_node(save[0]); time.sleep(3); continue
            back(); time.sleep(2); continue
        if _exact(r, "Edit server") and _exact(r, "Local") and _exact(r, "Not set") and not url_done:
            # URL was typed somewhere else / dialog cancelled; redo Local
            url_done = False
            tap_node(_exact(r, "Local")[0]); time.sleep(2); continue
        if _exact(r, "Edit server") and url_done:
            save = [n for n in nodes(r) if (n.get("content-desc") or "") == "Save"
                    or (n.get("resource-id") or "").endswith("/save")]
            if save: tap_node(save[0]); time.sleep(3); continue
        if _exact(r, "Got it"):
            # openhab-3530 51294183965: immersive fullscreen cling
            # ("Viewing full screen") ate all 30 setup steps.
            tap_node(_exact(r, "Got it")[0]); time.sleep(2); continue
        # done: seeded widget visible (unique label, not in demo sitemap)
        if url_done and _contains(r, widget_label) and not _contains(r, "local server url", "demo mode"):
            print("SETUP done: widget visible", flush=True); return
        if url_done and _exact(r, "Local") and _contains(r, "local server url") and url in flat:
            print("setup: URL set on Local screen, backing to Edit server", flush=True)
            back(); time.sleep(2); continue
        if url_done and _exact(r, "Settings") and _contains(r, "connected to", "clear default sitemap"):
            print("setup: connected, backing out of Settings to sitemap", flush=True)
            back(); time.sleep(3); continue
        # sitemap picker
        if url_done and _exact(r, "Parity"):
            tap_node(_exact(r, "Parity")[0]); time.sleep(3); continue
        # URL entry: dialog with EditText, or server-edit screen with fields
        url_rows = _contains(r, "local server url", "openhab url", "local url", "server url")
        edits = _edits(r)
        if not url_done and edits and (url_rows or _contains(r, "add server", "local")):
            # fill name first if a name field exists and is empty-ish
            for lab in ("name",):
                rows = _contains(r, lab)
                if rows and len(edits) > 1:
                    target = min(edits, key=lambda e: abs(center(e)[1] - center(rows[0])[1]))
                    if not target.get("text"): _type_into(target, "parity", tag + "-srvname")
                    break
            r = dump(tag + "-urlfields"); edits = _edits(r); url_rows = _contains(r, "local")
            if url_rows and edits:
                target = min(edits, key=lambda e: abs(center(e)[1] - center(url_rows[0])[1]))
            elif edits:
                target = edits[-1]
            else:
                target = None
            if target is not None:
                _type_into(target, url, tag + "-url")
                r = dump(tag + "-urlfilled"); print("URL FILLED", texts(r), flush=True)
                for ok in ("OK", "Save", "Add", "Done"):
                    if _exact(r, ok): tap_node(_exact(r, ok)[0]); break
                else:
                    back()  # hide keyboard / leave edit screen (old app saves on back)
                url_done = True; time.sleep(3); continue
        if not url_done and url_rows:
            tap_node(url_rows[0]); time.sleep(2); continue
        if not url_done and not edits and _exact(r, "Local"):
            # openhab-1658/1107 51294192614/51294201438: Settings
            # Connection list shows exact "Local"/"Not set" rows, no
            # EditText and no "local server url" text to match.
            tap_node(_exact(r, "Local")[0]); time.sleep(2); continue
        # demo mode off (old app): tap only if a checkable near it is checked
        if not demo_done and _contains(r, "demo mode"):
            checks = [n for n in nodes(r) if n.get("checkable") == "true"]
            demo_row = _contains(r, "demo mode")[0]
            near = [n for n in checks if abs(center(n)[1] - center(demo_row)[1]) < 120]
            if near and near[0].get("checked") == "true":
                tap_node(near[0]); time.sleep(2)
            elif _exact(r, "TURN OFF DEMO MODE"):
                tap_node(_exact(r, "TURN OFF DEMO MODE")[0]); time.sleep(2)
            # Never tap the demo row itself: 51294192614 drawer had
            # "TURN ON DEMO MODE" and the old elif turned demo ON.
            demo_done = True; continue
        if url_done and _exact(r, "Settings"):
            print("setup: URL done, backing out of Settings to sitemap", flush=True)
            back(); time.sleep(3); continue
        # navigation towards settings / add-server
        acted = False
        for label in ("Add server manually", "Add manually", "Add server", "Go to settings", "Settings"):
            if _contains(r, label):
                # avoid re-tapping Settings when already in a settings list
                if label == "Settings" and ("demo mode" in flat or "local" in flat): continue
                tap_node(_contains(r, label)[0]); time.sleep(2); acted = True; break
        if acted: continue
        if _contains(r, "more options"):
            tap_node(_contains(r, "more options")[0]); time.sleep(1.5); continue
        for label in ("Skip", "Next", "Get started", "Continue"):
            if _exact(r, label):
                tap_node(_exact(r, label)[0]); time.sleep(2); acted = True; break
        if acted: continue
        if edits and any((n.get("text") or "") == url for n in edits):
            print("setup: URL dialog already correct, tapping OK", flush=True)
            ok = _exact(r, "OK")
            if ok: tap_node(ok[0])
            url_done = True; time.sleep(3); continue
        if edits:
            # Dialog/keyboard up: swipe glide-types "by by..." (51316739561)
            cancel = _exact(r, "Cancel")
            if cancel: tap_node(cancel[0]); time.sleep(2); continue
            back(); time.sleep(1); continue
        # stuck: scroll (settings items below fold), then back
        sig = flat[:200]; seen[sig] = seen.get(sig, 0) + 1
        if seen[sig] == 1 and ("connection" in flat or "settings" in flat) \
                and "local" not in flat:
            # 51294192614: scrolled DOWN away from Connection/Local
            # and stayed in lower Settings; recover to the top first.
            adb("shell", "input", "swipe", "540", "700", "540", "1800", "300"); time.sleep(1)
        elif seen[sig] <= 2:
            adb("shell", "input", "swipe", "540", "1800", "540", "700", "300"); time.sleep(1)
        else:
            back(); time.sleep(1)
    r = dump(tag + "-setup-failed")
    raise RuntimeError(f"setup did not reach sitemap widget '{widget_label}': {texts(r)}")

# ---------- slider / setpoint gestures ----------
def find_slider(root, label):
    cands = [n for n in nodes(root) if "SeekBar" in n.get("class", "")]
    if not cands: cands = [n for n in nodes(root) if re.search(r"slider|seekbar", n.get("resource-id", ""), re.I)]
    if not cands:
        rows = _contains(root, label)
        if rows:
            ly = center(rows[0])[1]
            wide = [n for n in nodes(root) if n.get("clickable") == "true"
                    and abs(center(n)[1] - ly) < 260]
            def width(n):
                m = re.match(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", n.get("bounds", ""))
                return int(m.group(3)) - int(m.group(1)) if m else 0
            wide.sort(key=width, reverse=True); cands = wide[:1]
    return cands[0] if cands else None

def _bounds(n):
    m = re.match(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", n.get("bounds", ""))
    return tuple(map(int, m.groups()))

def slider_keys(tag, label, direction, max_keys, poll, reached):
    """Focus thumb, then DPAD increments (accessibility/keyboard route).
    poll()->raw state; reached(raw)->bool. Returns True if reached via keys."""
    r = dump(tag + "-slider0"); print("SLIDER UI", texts(r), flush=True)
    s = find_slider(r, label)
    if s is None: raise RuntimeError(f"slider not found ui={texts(r)}")
    x1, y1, x2, y2 = _bounds(s); cy = (y1 + y2) // 2
    # tap near current thumb end to focus without a big jump: left end if
    # moving right from seed-low, right-ish if moving left from seed-high
    fx = x1 + 30 if direction == "RIGHT" else x2 - 30
    adb("shell", "input", "tap", str(fx), str(cy)); time.sleep(1)
    dump(tag + "-slider-focus")
    key = "KEYCODE_DPAD_RIGHT" if direction == "RIGHT" else "KEYCODE_DPAD_LEFT"
    for i in range(1, max_keys + 1):
        adb("shell", "input", "keyevent", key); time.sleep(0.35)
        if i % 5 == 0:
            raw = poll(); print(f"keys {i} raw={raw}", flush=True)
            if reached(raw): dump(tag + "-slider-keys-done"); return True
    time.sleep(2); raw = poll(); print("keys final raw=", raw, flush=True)
    dump(tag + "-slider-keys-end")
    return reached(raw)

def slider_tap_fraction(tag, label, fraction):
    r = dump(tag + "-slider-tap0"); s = find_slider(r, label)
    if s is None: raise RuntimeError(f"slider not found for tap ui={texts(r)}")
    x1, y1, x2, y2 = _bounds(s)
    x = int(x1 + fraction * (x2 - x1)); cy = (y1 + y2) // 2
    adb("shell", "input", "tap", str(x), str(cy)); time.sleep(2)
    dump(tag + "-slider-tapped"); print(f"tap fraction {fraction} at {x},{cy}", flush=True)

def slider_drag(tag, label, from_fraction, to_fraction):
    r = dump(tag + "-slider-drag0"); s = find_slider(r, label)
    if s is None: raise RuntimeError(f"slider not found for drag ui={texts(r)}")
    x1, y1, x2, y2 = _bounds(s); cy = (y1 + y2) // 2
    xa = int(x1 + from_fraction * (x2 - x1)); xb = int(x1 + to_fraction * (x2 - x1))
    adb("shell", "input", "swipe", str(xa), str(cy), str(xb), str(cy), "900"); time.sleep(2)
    dump(tag + "-slider-dragged"); print(f"drag {xa}->{xb} y={cy}", flush=True)

def run_arms(cfg, do_task):
    """cfg: port,item,item_type,label,seed_state,normalize,seed_norm.
    do_task(tag, second)->method str. Full: buggy3+fixed3+second1."""
    mode = os.environ.get("MODE", "full")
    buggy, fixed = os.environ["BUGGY_APK"], os.environ["FIXED_APK"]
    wait_server(cfg["port"], cfg["item"])
    api_seed_item(cfg["port"], cfg["item"], cfg["item_type"], cfg["label"])
    def arm(apk, tag, second=False):
        before_raw = reset_state(cfg["port"], cfg["item"], cfg["seed_state"],
                                 cfg["normalize"], cfg["seed_norm"])
        install(apk); launch(tag); setup_server(tag, cfg["port"], cfg["label"])
        r = dump(tag + "-sitemap"); print("SITEMAP", texts(r), flush=True)
        method = do_task(tag, second)
        time.sleep(3); dump(tag + "-after-task")
        raw = get_raw(cfg["port"], cfg["item"]); after = cfg["normalize"](raw)
        print(tag, "method=", method, "before_raw=", before_raw, "after_raw=", raw, "after=", after, flush=True)
        return {"tag": tag, "method": method, "before": cfg["seed_norm"],
                "before_raw": before_raw, "after": after, "after_raw": raw}
    results = []
    if mode == "explore":
        results.append(arm(buggy, "explore-buggy"))
    else:
        for i in range(1, 4): results.append(arm(buggy, f"buggy-{i}"))
        for i in range(1, 4): results.append(arm(fixed, f"fixed-{i}"))
        results.append(arm(buggy, "second-route", second=True))
    evid = os.environ.get("EVIDENCE_DIR", "evidence"); os.makedirs(evid, exist_ok=True)
    json.dump(results, open(os.path.join(evid, "app-results.json"), "w"), indent=2)
    print(json.dumps(results, indent=2), flush=True)
    return results
