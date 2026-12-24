"""Shared helpers for batch4 prove harnesses (LOCAL PREP ONLY, not run).
Pattern: ../harness/prove_tremotesf53.py. Explore-first: every screen is
dumped (png+xml) to EVIDENCE_DIR and UI texts printed, so an explore run
reveals actual labels/resource-ids before a full run is attempted.
Made-up accounts only; credentials come from env with made-up defaults for
the disposable local server, never real credentials."""
import os, time
from ui import *  # noqa: F401,F403  (adb, dump, find, texts, tap_*, nodes, center)

USER = os.environ.get("PARITY_USER", "parity")
PASS = os.environ.get("PARITY_PASS", "parity-madeup-pass-123")

def _exact_nodes(r, label):
    return [n for n in nodes(r)
            if (n.get("text") or "").strip().lower() == label.lower()
            or (n.get("content-desc") or "").strip().lower() == label.lower()]

exact_nodes = _exact_nodes  # public alias (import * skips _names)

def _tap_exact_label(r, labels, tag, what):
    for lab in labels:
        hit = _exact_nodes(r, lab)
        if hit:
            # Prefer a clickable node; Compose labels often sit inside one.
            hit.sort(key=lambda n: 0 if n.get("clickable") == "true" else 1)
            print(f"dismissing {what} dialog via {lab} at {tag}", flush=True)
            tap_node(hit[0]); time.sleep(2); return True
    return False

def dismiss_permission_dialog(r, tag):
    """Deny any system permission prompt (notification/camera/...).

    Round4 grocy-731: camera prompt after 'Own server' blocked every
    field for the whole setup; tempus/qbit notification prompt likewise.
    Deny (never Allow) so no extra capability is granted."""
    if find(r, rid="permission_deny_button"):
        print("dismissing permission dialog at", tag, flush=True)
        try:
            tap_rid("permission_deny_button", tag + "-deny-perm")
        except Exception:
            if not _tap_exact_label(r, ["Don't allow", "Don\u2019t allow"], tag, "permission"):
                return False
        time.sleep(2)
        return True
    return _tap_exact_label(r, ["Don't allow", "Don\u2019t allow"], tag, "permission") \
        if find(r, rid="permission_message") else False

def dismiss_battery_dialog(r, tag):
    """Tempus 'Battery Optimizations' dialog (round4 51280930198/37566):
    stacked after notification+update dialogs, blocked server field.
    Tap Don't ask again (button3) else Ignore (button2); NEVER Disable
    (that leaves the app for system settings)."""
    t = " ".join((n.get("text") or "") for n in nodes(r))
    if "Battery Optimizations" not in t and not find(r, rid="battery_optimization"):
        return False
    if _tap_exact_label(r, ["Don't ask again", "Don\u2019t ask again", "Ignore"],
                        tag, "battery"):
        return True
    for rid in ("button3", "button2"):
        hit = [n for n in find(r, rid=rid)
               if (n.get("text") or "").strip().lower() != "disable"]
        if hit:
            print("dismissing battery dialog via", rid, "at", tag, flush=True)
            tap_node(hit[0]); time.sleep(2); return True
    return False

def dismiss_update_dialog(r, tag):
    """App update/support dialog: Remind me later / Not now / Later.
    Never Download now / Support me. Battery dialog checked first by
    callers via dismiss_dialogs (its button2 is Ignore, not update)."""
    if dismiss_battery_dialog(r, tag):
        return True
    # Talk SSO opens Chrome first-run (51297402448): Accept & continue,
    # then No thanks on sync prompt. Never sign in to Chrome.
    if _exact_nodes(r, "Wait") and "isn't responding" in " ".join((n.get("text") or "") for n in nodes(r)):
        return _tap_exact_label(r, ["Wait"], tag, "anr")
    if _exact_nodes(r, "Use without an account"):
        return _tap_exact_label(r, ["Use without an account"], tag, "chrome")
    if _exact_nodes(r, "Accept & continue"):
        return _tap_exact_label(r, ["Accept & continue"], tag, "chrome")
    if _exact_nodes(r, "Welcome to Chrome") or find(r, rid="terms_accept"):
        return _tap_exact_label(r, ["Accept & continue", "No thanks"], tag, "chrome")
    # Talk reminder picker title is "Remind me later" (51449202517):
    # never dismiss the journey's own picker/dialog.
    if any(("mtrl_picker" in (n.get("resource-id") or "")
            or "date_time_picker" in (n.get("resource-id") or ""))
           for n in nodes(r)):
        return False
    return _tap_exact_label(
        r, ["Remind me later", "Not now", "Later", "Skip", "No thanks"], tag, "update")

def dismiss_dialogs(r, tag, rounds=5):
    """Dismiss a stacked permission/update/battery dialog chain.
    Returns the fresh dump root after the chain clears (or last dump)."""
    for i in range(rounds):
        if (dismiss_permission_dialog(r, tag)
                or dismiss_battery_dialog(r, tag)
                or dismiss_update_dialog(r, tag)):
            r = dump(f"{tag}-dialog{i}")
            print("DIALOG UI", tag, texts(r), flush=True)
            continue
        break
    return r

def hide_kb():
    """Back only if the keyboard is actually shown; a blind back() on a
    form with no keyboard can leave the form / hide its Save action
    (round4 pinkt-335: Save vanished after toggle+back)."""
    out = adb("shell", "dumpsys", "input_method").stdout
    if "mInputShown=true" in out or "mShowRequested=true" in out:
        adb("shell", "input", "keyevent", "KEYCODE_BACK"); time.sleep(0.8)
    else:
        print("hide_kb: keyboard not shown, skipping back()", flush=True)



def install(pkg, apk):
    adb("uninstall", pkg)
    r = adb("install", "-r", apk)
    print("install", apk, r.stdout, r.stderr, flush=True)
    if "Success" not in r.stdout:
        raise RuntimeError("install failed " + r.stdout + r.stderr)
    adb("shell", "pm", "clear", pkg)


def _is_launcher(r):
    """True if the dump is the Android home/launcher, not the app
    (owncloud-4222 full 51284949288: monkey returned but the app
    never foregrounded; setup then hunted fields on the home
    screen). Nexus/Pixel launcher rids or a bare 'Home' root."""
    for n in nodes(r):
        rid = n.get("resource-id") or ""
        if "nexuslauncher" in rid or rid.startswith("com.android.launcher"):
            return True
    import re as _re
    for n in nodes(r):
        if (n.get("content-desc") or "") != "Home":
            continue
        m = _re.match(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", n.get("bounds") or "")
        # Launcher workspace root is near-full-screen; an in-app
        # 'Home' tab/button is a small bottom-nav item.
        if m and int(m.group(3)) - int(m.group(1)) > 800 \
                and int(m.group(4)) - int(m.group(2)) > 1200:
            return True
    return False

def launch(pkg, tag):
    adb("shell", "monkey", "-p", pkg, "-c", "android.intent.category.LAUNCHER", "1")
    time.sleep(4)
    r = dump(tag + "-launch")
    print("LAUNCH UI", texts(r), flush=True)
    # Launcher relaunch retry: wake/dismiss keyguard, then alternate
    # explicit MAIN/LAUNCHER intent and monkey, re-dumping each time.
    for i in range(3):
        if not _is_launcher(r):
            break
        print(f"launch: still on launcher for {pkg}, relaunch retry {i+1}",
              flush=True)
        adb("shell", "input", "keyevent", "KEYCODE_WAKEUP")
        adb("shell", "wm", "dismiss-keyguard")
        if i % 2 == 0:
            adb("shell", "am", "start", "-a", "android.intent.action.MAIN",
                "-c", "android.intent.category.LAUNCHER", "-p", pkg)
        else:
            adb("shell", "monkey", "-p", pkg, "-c",
                "android.intent.category.LAUNCHER", "1")
        time.sleep(4)
        r = dump(f"{tag}-launch-retry{i+1}")
        print("LAUNCH RETRY UI", texts(r), flush=True)
    if _is_launcher(r):
        raise RuntimeError(f"launch gate: {pkg} never foregrounded "
                           f"(still launcher) ui={texts(r)}")
    # Empty UI (readyou-562 explore 51286836405: ui=[] at launch/setup/
    # every field probe): splash still rendering, app crashed, or dump
    # raced. Wait + relaunch explicitly, print foreground + logcat tail
    # so the next failure names crash vs slow start instead of ui=[].
    for i in range(3):
        if texts(r):
            break
        print(f"launch: empty UI for {pkg}, wait/relaunch {i+1}", flush=True)
        print("pidof", adb("shell", "pidof", pkg).stdout.strip(), flush=True)
        print("foreground", adb("shell", "dumpsys", "window", "windows").stdout
              .split("mCurrentFocus")[-1][:200], flush=True)
        time.sleep(5)
        adb("shell", "am", "start", "-a", "android.intent.action.MAIN",
            "-c", "android.intent.category.LAUNCHER", "-p", pkg)
        time.sleep(5)
        r = dump(f"{tag}-launch-empty{i+1}")
        print("LAUNCH EMPTY-RETRY UI", texts(r), flush=True)
    if not texts(r):
        log = adb("logcat", "-d", "-t", "300").stdout
        tail = [ln for ln in log.splitlines()
                if pkg in ln or "FATAL" in ln or "AndroidRuntime" in ln][-20:]
        print("logcat tail", "\n".join(tail), flush=True)
        raise RuntimeError(f"launch gate: {pkg} empty UI after relaunch "
                           f"(crash/splash; see logcat tail above)")
    # Stacked first-run dialogs (permission -> update -> battery, tempus
    # round4): dismiss the whole chain, not just the first prompt.
    r = dismiss_dialogs(r, tag)
    print("LAUNCH2 UI", texts(r), flush=True)
    return r


def _area(n):
    import re as _re
    m = _re.match(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", n.get("bounds") or "")
    if not m:
        return 10 ** 12
    x1, y1, x2, y2 = map(int, m.groups())
    return max(0, x2 - x1) * max(0, y2 - y1)

def _full_screen(n):
    """Root/container node covering (nearly) the whole 1080x2400 screen.
    lissen-296 explore 51286810982: rid 'login' matched the root, so the
    submit tap hit screen centre and Connect was never pressed."""
    return _area(n) >= 1000 * 2200

def tap_any(rids, labels, name, timeout=6):
    """Tap rid, else exact text/desc (clickable first), else substring.

    Exact+clickable first prevents title traps: grocy 'Login' title vs
    button, pinkt 'Save bookmark' title vs exact 'Save', qbit 'Add
    Server' title vs desc-only Save icon. Permission/battery/update
    dialogs are dismissed first so they cannot eat the tap."""
    r = dump(name + "-probe")
    print("UI", name, texts(r), flush=True)
    r2 = dismiss_dialogs(r, name)
    if r2 is not r:
        r = dump(name + "-probe2"); print("UI", name, texts(r), flush=True)
    # Exact rid only first (resource-id == rid or .../rid): substring rid
    # matching is a trap -- lissen-296 51291896217 submit rid "login"
    # substring-matched the Settings-gear container [825,1455][972,1581],
    # so Connect was never tapped and the arm died in Settings. Exact
    # labels therefore outrank substring-rid hits below.
    for rid in rids:
        hit = [n for n in find(r, rid=rid) if not _full_screen(n)
               and ((n.get("resource-id") or "").lower() == rid.lower()
                    or (n.get("resource-id") or "").lower().endswith("/" + rid.lower()))]
        if hit:
            hit.sort(key=lambda n: _area(n))
            print("tap_any", name, "via exact-rid", rid,
                  hit[0].get("resource-id"), hit[0].get("bounds"), flush=True)
            tap_node(hit[0]); time.sleep(1.2); return
    for phase in ("exact-click", "exact-text", "exact-desc"):
        for lab in labels:
            if phase.startswith("exact"):
                cand = _exact_nodes(r, lab)
                if phase == "exact-text":
                    cand = [n for n in cand
                            if (n.get("text") or "").strip().lower() == lab.lower()]
                elif phase == "exact-desc":
                    cand = [n for n in cand
                            if (n.get("content-desc") or "").strip().lower() == lab.lower()]
            else:
                cand = find(r, substr=lab)
                if phase == "substr-text":
                    cand = [n for n in cand if lab.lower() in (n.get("text") or "").lower()]
                elif phase == "substr-desc":
                    cand = [n for n in cand
                            if lab.lower() in (n.get("content-desc") or "").lower()]
            if phase.endswith("-click"):
                cand = [n for n in cand if n.get("clickable") == "true"]
            if cand:
                print("tap_any", name, "via", phase, lab,
                      cand[0].get("bounds"), flush=True)
                tap_node(cand[0]); time.sleep(1.2); return
    for rid in rids:  # substring rid only after exact labels (see above)
        hit = [n for n in find(r, rid=rid) if not _full_screen(n)]
        if hit:
            hit.sort(key=lambda n: _area(n))
            print("tap_any", name, "via substr-rid", rid,
                  hit[0].get("resource-id"), hit[0].get("bounds"), flush=True)
            tap_node(hit[0]); time.sleep(1.2); return
    for phase in ("substr-click", "substr-text", "substr-desc"):
        for lab in labels:
            cand = find(r, substr=lab)
            if phase == "substr-text":
                cand = [n for n in cand if lab.lower() in (n.get("text") or "").lower()]
            elif phase == "substr-desc":
                cand = [n for n in cand if lab.lower() in (n.get("content-desc") or "").lower()]
            if phase.endswith("-click"):
                cand = [n for n in cand if n.get("clickable") == "true"]
            if cand:
                print("tap_any", name, "via", phase, lab,
                      cand[0].get("bounds"), flush=True)
                tap_node(cand[0]); time.sleep(1.2); return
    raise RuntimeError("no tap target " + name + " ui=" + str(texts(r)))


def try_tap(rids, labels, name):
    try:
        tap_any(rids, labels, name, timeout=4); return True
    except Exception as e:
        print("try_tap miss", name, e, flush=True); return False


def set_field(rids, labels, val, name):
    r = dump(name + "-probe")
    print("UI", name, texts(r), flush=True)
    r2 = dismiss_dialogs(r, name)
    if r2 is not r:
        r = dump(name + "-probe2"); print("UI", name, texts(r), flush=True)
    for attempt in range(3):
        done = False
        for rid in rids:
            if find(r, rid=rid):
                set_field_by_rid(rid, val, name); done = True; break
        if not done:
            for lab in labels:
                try:
                    set_field_by_label(lab, val, name); done = True; break
                except Exception as e:
                    print("set_field skip", lab, e, flush=True)
        if not done:
            raise RuntimeError("no field " + name + " ui=" + str(texts(r)))
        # Verify: some Compose fields silently drop adb text (lissen/qbit).
        r = dump(name + "-check")
        vals = [(n.get("text") or "") for n in nodes(r)
                if "EditText" in n.get("class", "")]
        got = next((v for v in vals if v == str(val)), vals[-1] if vals else "")
        secret = any(k in name.lower() for k in ("pass", "token", "key"))
        print("FIELD CHECK", name, "want",
              f"<{len(str(val))} chars>" if secret else repr(str(val)),
              "got", f"<{len(got)} chars>" if secret else repr(got), flush=True)
        # Accept exact, masked bullets, case-folded (email/user), and
        # URL scheme/trailing-slash normalization. Anything else is a
        # splice or a dropped/transformed value: retry the clear+type,
        # then RAISE. Round5 immich/talk: the old code returned
        # silently on mismatch, so the password was typed into the
        # server-URL field and submitted.
        v = str(val)
        variants = {v, v.lower(), v.rstrip("/") + "/", v.rstrip("/")}
        if v.startswith("http://"):
            variants.add("https://" + v[len("http://"):])
        if any(x in variants or x.lower() in variants for x in vals) \
                or (got and set(got) <= {"\u2022", "*"}):
            return
        print("FIELD CHECK mismatch, retry", name, "attempt", attempt,
              flush=True)
        r = dump(name + "-retry-probe")
    raise RuntimeError(
        f"field check failed {name}: want "
        f"{'<secret>' if secret else repr(str(val))} got "
        f"{f'<{len(got)} chars>' if secret else repr(got)} "
        f"(splice/transform; refusing to submit)")


def scroll_to(substr, name, tries=5):
    for i in range(tries):
        r = dump(f"{name}-scroll{i}")
        if find(r, substr=substr):
            return r
        adb("shell", "input", "swipe", "540", "1800", "540", "700", "300"); time.sleep(1)
    raise RuntimeError(f"scroll_to not found {substr} ui={texts(r)}")


def long_press_text(substr, name):
    r = dump(name + "-probe")
    f = find(r, substr=substr)
    if not f:
        raise RuntimeError(f"long-press target not found {substr} ui={texts(r)}")
    x, y = center(f[0])
    adb("shell", "input", "swipe", str(x), str(y), str(x), str(y), "900"); time.sleep(1.5)
    r = dump(name + "-menu"); print("LONGPRESS MENU", texts(r), flush=True)
    return r


def toggle_near(label, want_checked, name):
    """Tap a checkable/switch near label only if its state != want_checked.
    If no checkable node is exposed, tap the label row (most pref UIs toggle)."""
    r = scroll_to(label, name)
    # Exact label first: pinkt description "Read later removal check"
    # contains the "Read later" label and must not be the toggle row.
    cands = _exact_nodes(r, label) or [n for n in nodes(r)
             if label.lower() in (n.get("text", "") + " " + n.get("content-desc", "")).lower()]
    checkable = [n for n in nodes(r) if n.get("checkable") == "true"]
    print("TOGGLE", label, "cands", [(n.get("text"), n.get("resource-id"), n.get("checked")) for n in cands],
          "checkable", [(n.get("text"), n.get("resource-id"), n.get("checked")) for n in checkable], flush=True)
    target = None
    if cands:
        lx, ly = center(cands[0])
        near = [n for n in checkable if abs(center(n)[1] - ly) < 160]
        if near:
            target = min(near, key=lambda n: abs(center(n)[1] - ly))
        elif cands[0].get("checkable") == "true":
            target = cands[0]
    if target is not None:
        if (target.get("checked") == "true") == want_checked:
            print("toggle already", want_checked, label, flush=True); return
        tap_node(target)
    elif cands:
        tap_node(cands[0])  # state unknown; explore dump shows result
    else:
        raise RuntimeError(f"toggle label not found {label} ui={texts(r)}")
    time.sleep(1.2); dump(name + "-after")


def run_main(arm):
    """Full arms: buggy x3, fixed x3, second-route (buggy, alt route).
    MODE=explore: one buggy arm, dumps only purpose is label discovery."""
    import json
    mode = os.environ.get("MODE", "full")
    buggy, fixed = os.environ["BUGGY_APK"], os.environ["FIXED_APK"]
    results = []
    if mode == "explore":
        results.append(arm(buggy, "explore-buggy"))
    elif mode == "explore-fixed":
        results.append(arm(fixed, "explore-fixed"))
    else:
        for i in range(1, 4): results.append(arm(buggy, f"buggy-{i}"))
        for i in range(1, 4): results.append(arm(fixed, f"fixed-{i}"))
        results.append(arm(buggy, "second-route", second=True))
    json.dump(results, open(os.path.join(os.environ.get("EVIDENCE_DIR", "evidence"),
              "app-results.json"), "w"), indent=2)
    print(json.dumps(results, indent=2))


def install_discover(apk, tag, known_pkg=""):
    """Install fresh; discover package by pm-list diff if not known (vicu)."""
    before=set(adb("shell","pm","list","packages").stdout.split())
    if known_pkg: adb("uninstall", known_pkg)
    r=adb("install","-r",apk); print("install",apk,r.stdout,r.stderr,flush=True)
    if "Success" not in r.stdout: raise RuntimeError("install failed "+r.stdout+r.stderr)
    after=set(adb("shell","pm","list","packages").stdout.split())
    new=sorted(x[8:] for x in after-before)
    pkg=os.environ.get("APP_PKG") or known_pkg or (new[0] if new else "")
    print(tag,"package",pkg,"new",new,flush=True)
    if not pkg: raise RuntimeError("package discovery failed; set APP_PKG from aapt badging")
    adb("shell","pm","clear",pkg)
    return pkg

def swipe(direction, name):
    coords={"left":(900,1200,200,1200),"right":(200,1200,900,1200),
            "up":(540,1800,540,700),"down":(540,700,540,1800)}[direction]
    adb("shell","input","swipe",*[str(c) for c in coords],"300"); time.sleep(1.5)
    r=dump(name); print("SWIPE",direction,name,texts(r),flush=True); return r

def type_text(val, name):
    type_value(val); dump(name+"-typed")

def setup_server_login(tag, app_url, user=None, password=None, extra_fields=()):
    """Generic server+user+pass setup with label/rid fallbacks, dumps each step.
    extra_fields: [(rids,labels,value,name)] filled before submit (e.g. PAT)."""
    user=user or USER; password=password or PASS
    r=dump(tag+"-setup0"); print("SETUP UI",texts(r),flush=True)
    r=dismiss_dialogs(r,tag)
    # Onboarding walk, EXACT labels only, while no EditText exists:
    # kitshn-352 welcome (Next desc; old substring entry matched 'log in'
    # inside the welcome sentence and tapped prose), koharia-100
    # Welcome/theme picker (Next text). Stop as soon as a form appears
    # so a field label 'Login' on a real form is never tapped.
    for step in range(8):
        if [n for n in nodes(r) if "EditText" in n.get("class", "")]:
            break
        acted = False
        for lab in ["Add account", "Add server", "Get started", "Next",
                    "Continue", "Sign in with password",
                    "Username and password", "Log in", "Login",
                    "Sign in", "Connect"]:  # vicu-98 51294159129: card, not title
            if _exact_nodes(r, lab):
                print("setup onboarding", step, "via", lab, flush=True)
                try_tap([], [lab], tag + f"-entry{step}")
                time.sleep(2); acted = True; break
        if not acted:
            break
        r = dump(tag + f"-setup-entry{step}"); r = dismiss_dialogs(r, tag)
        print("SETUP ENTRY UI", step, texts(r), flush=True)
    r=dump(tag+"-setup1"); r=dismiss_dialogs(r,tag)
    # account-type pickers (Reader API / CalDAV / self-hosted) if present
    for lab in ["Reader API","Google Reader","CalDAV","Self-hosted","Self hosted","Own server","Custom server"]:
        rr=dump(tag+"-type-probe")
        if find(rr,substr=lab): try_tap([],[lab],tag+"-type"); time.sleep(1.5); break
    # Grocy round4: Own server -> camera permission -> QR login screen
    # with only 'Enter data manually' (enter_manually); no fields exist
    # until that is tapped. Dismiss permission, then tap it if present.
    r=dump(tag+"-manual-probe"); r=dismiss_dialogs(r,tag)
    if find(r,rid="enter_manually") or _exact_nodes(r,"Enter data manually"):
        try_tap(["enter_manually"],["Enter data manually"],tag+"-manual")
        time.sleep(2); r=dump(tag+"-manual"); print("MANUAL UI",texts(r),flush=True)
        r=dismiss_dialogs(r,tag)
    filled = {}
    try:
        set_field(["server","url","host","address"],["Server address","Server URL","Server","URL","Host","Address"],app_url,tag+"-server")
        filled["server"] = True
    except Exception as e: print("server field miss",e,flush=True)
    for rids,labels,val,name in extra_fields:
        try:
            set_field(rids,labels,val,tag+"-"+name); filled[name] = True
        except Exception as e: print("extra field miss",name,e,flush=True)
    # Stepwise login (round5 immich-26280 / talk-2280/4248): the
    # first screen has ONLY the server field + Next (immich) or
    # 'Test server connection' (talk). The old code typed user/pass
    # into that same field (splice) and submitted. Advance until
    # credential fields actually exist: >=2 EditTexts, or a
    # Username/Email/Password label/rid. Talk/Files SSO then opens
    # a browser login (Log in -> user/pass -> Grant access).
    def _creds_present(rr):
        edits = [n for n in nodes(rr) if "EditText" in n.get("class", "")]
        if len(edits) >= 2:
            return True
        if any(_exact_nodes(rr, lab) for lab in
               ("Username", "User name", "Password", "Email",
                "E-mail", "Email address")):
            return True
        return any(k in (n.get("resource-id") or "").lower()
                   for n in nodes(rr)
                   for k in ("username", "password", "email"))
    sso_connected = False
    if filled.get("server"):
        for step in range(10):
            r = dump(f"{tag}-creds-probe{step}")
            r = dismiss_dialogs(r, tag)
            print("CREDS PROBE", step, texts(r), flush=True)
            if _exact_nodes(r, "Account connected"):
                print("setup: SSO already connected", flush=True)
                sso_connected = True; break
            if _creds_present(r):
                break
            if not texts(r):
                # nc5416 51294268007: WebView SSO page still loading,
                # probe UI was [] and the loop broke to the cred gate.
                print("setup: empty probe UI (WebView loading), waiting",
                      flush=True)
                time.sleep(5); continue
            hide_kb()
            advanced = False
            for lab in ["Grant access", "Sign in with password", "Username and password",
                        "Next", "Test server connection", "Continue",
                        "Connect", "Log in", "Login", "Sign in",
                        "Log in with Nextcloud", "Use another account"]:  # vicu-98 card before title
                if _exact_nodes(r, lab):
                    print("setup: advancing via", lab, flush=True)
                    try_tap([], [lab], tag + "-advance")
                    time.sleep(5); advanced = True; break
            if not advanced:
                # Chrome/WebView SSO still loading (deck-1887 51301630930:
                # probe was Chrome url_bar only, loop broke to gate).
                flat = " ".join((n.get("resource-id") or "") + (n.get("class") or "")
                                for n in nodes(r))
                if "chrome" in flat or "WebView" in flat or "url_bar" in flat:
                    print("setup: browser SSO loading, waiting", flush=True)
                    time.sleep(5); continue
                print("setup: no advance button, credential fields absent",
                      flush=True)
                break
    for rids,labels,val,name in ([] if sso_connected else [(["username","user","email","login"],["Username","User name","Email","User","Login"],user,"user"),
                                 (["password"],["Password"],password,"pass")]):
        # Never type credentials into a lone server field: if the
        # advance loop left a single EditText holding the URL and no
        # credential label, set_field's label fallback would splice.
        r = dump(tag + f"-{name}-gate")
        if filled.get("server") and not _creds_present(r) \
                and name == "user":
            print("setup: credential gate, no user/pass fields ui=",
                  texts(r), flush=True)
            break
        try:
            set_field(rids,labels,val,tag+"-"+name); filled[name] = True
        except Exception as e: print(name,"field miss",e,flush=True)
    # KashCal-340 round5: no fields at all on the calendar home, yet
    # the old code still tapped 'submit' and died with 'no tap
    # target submit'. Fail with the real reason + UI instead.
    if not filled:
        r = dump(tag + "-no-route")
        raise RuntimeError(f"setup gate: no server/user/pass field found "
                           f"(no route to account form) ui={texts(r)}")
    if filled.get("server") and not filled.get("user") and not sso_connected \
            and not any(k not in ("server",) for k in filled):
        r = dump(tag + "-no-creds")
        raise RuntimeError(f"setup gate: server filled but credential "
                           f"fields never appeared ui={texts(r)}")
    hide_kb(); dump(tag+"-setup-filled")
    if not sso_connected:
        tap_any(["login","connect","save","done","next"],["Log in","Login","Sign in","Connect","Save","Done","Next","Continue"],tag+"-submit")
    time.sleep(6); r=dump(tag+"-after-setup"); print("AFTER SETUP",texts(r),flush=True)
    r=dismiss_dialogs(r,tag); print("AFTER SETUP2",texts(r),flush=True)
    # SSO grant chain may stack (Grant access -> Allow -> Continue).
    for _round in range(3):
        acted = False
        for lab in ["Grant access","Allow","Continue","OK","Skip","Not now"]:
            rr=dump(tag+"-post-probe")
            if _exact_nodes(rr, lab):
                try_tap([],[lab],tag+"-post"); time.sleep(2); acted = True
                break
        if not acted:
            break
    # Talk SSO: Chrome "Account connected" page must be closed back to app
    for _i in range(4):
        r = dump(tag+"-connected-probe")
        flat = " ".join((n.get("resource-id") or "") for n in nodes(r))
        if _exact_nodes(r, "Account connected") or "chrome" in flat:
            print("setup: closing Chrome SSO tab, back", _i, flush=True)
            back(); time.sleep(3); dump(tag+"-back-from-chrome"); continue
        break
    dump(tag+"-ready")
