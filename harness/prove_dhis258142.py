#!/usr/bin/env python3
"""dhis2-58142 prove (LOCAL PREP, NOT RUN, NOT PROVEN).

Buggy Capture 2.9.1: AOC (Implementing partner) selected for a tracker
event is not stored on completion (ANDROAPP-6160), sync is rejected
('Valid attribute option combo must be specified...'), server gets no
event (or an event with null AOC). Fixed 2.9.1.1 + web Capture store
the event with Parity Partner A. Server dhis2/core:2.40.3, cleartext
to http://10.0.2.2:12942 (usesCleartextTraffic=true at both tags,
screening-verified; re-verify signer/hash at download -- APK sizes
are identical, hashes MUST differ or the pair is void).

Journey (full actions incl. login, Samarg 2026-12-24 counting):
type server URL, username, password, tap Log in, tap program,
search first name, tap search, tap register, select org unit,
accept, accept enrollment date, type last name, age, village
(first name may carry from search), select Implementing partner ->
Parity Partner A (registration and/or event form, wherever the app
presents it; recorded), save enrollment, add event, accept date,
fill 4 data elements, Complete, sync. ~20 actions; verified count
comes from the locked run's recorded steps, never this estimate.
Second route: same, but AOC selected AFTER filling data elements
(order swap; bug is 'not stored after event completion').
Explore-first: every screen dumped; a missing selector/field is a
harness gate (raise), never a verdict.
"""
import importlib.util
import os
import shlex
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403

_spec = importlib.util.spec_from_file_location(
    "dhis2_seed",
    os.path.join(os.path.dirname(__file__), "..",
                 "cases", "dhis2-58142", "docker", "seed.py"))
seed_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(seed_mod)

PKG = "com.dhis2"
STEPS = []


def step(name):
    STEPS.append(name)
    print("STEP", len(STEPS), name, flush=True)


def ui_text(r):
    return " ".join((t[0] or "") + " " + (t[1] or "") for t in texts(r))


def wait_for(substrs, tag, timeout=180):
    t0 = time.time()
    while time.time() - t0 < timeout:
        r = dump(tag)
        r = dismiss_dialogs(r, tag)
        flat = ui_text(r)
        if any(s.lower() in flat.lower() for s in substrs):
            print("WAIT OK", tag, substrs, flush=True)
            return r
        print("WAIT", tag, "ui=", texts(r)[:20], flush=True)
        time.sleep(5)
    raise RuntimeError(f"wait_for {substrs} timed out at {tag} "
                       f"ui={texts(dump(tag + '-timeout'))}")


# Login fields are addressed by EXACT resource-id only (CI
# 51730441711). Root cause of that failure: server_url_edit and
# user_name_edit are AutoCompleteTextView, not EditText, so
# common.set_field's verify (EditText-class nodes only) saw just the
# password field's "Password" hint and reported it as the server
# field's value on every retry -- the check, not necessarily the
# typing, was spliced. common.clear_field is also unsafe here: its
# Ctrl+A keycombination types stray characters into AutoComplete
# fields (openhab_common, 51314079290). So login does its own
# tap-exact-rid / clear-without-Ctrl+A / type-slowly / verify-by-rid
# per field and never submits on a mismatch. The server field is
# prefilled with a real "https://" prefix (not a hint); username /
# password expose their hints ("Username"/"Password") as text.
LOGIN_FIELDS = (("server_url_edit", "server"),
                ("user_name_edit", "user"),
                ("user_pass_edit", "pass"))


def _exact_rid_node(r, rid):
    hits = [n for n in nodes(r)
            if (n.get("resource-id") or "").endswith("/" + rid)]
    return hits[0] if hits else None


def _field_text(r, rid):
    n = _exact_rid_node(r, rid)
    return (n.get("text") or "").strip() if n is not None else None


def _field_matches(got, want, secret=False):
    if got is None:
        return False
    if got == want or ("://" in want and got == want.rstrip("/") + "/"):
        return True  # URL trailing-slash normalization only, never https
    # Masked password: bullets of the right length ("Password" hint
    # is letters, so it can never pass this even at equal length).
    return bool(secret and len(got) == len(want)
                and set(got) <= {"\u2022", "\u25cf", "*"})


def _ensure_kb_hidden():
    """Back only while the IME is actually shown, rechecked after
    each press: one back may merely close the AutoComplete dropdown
    and leave the keyboard covering LOG IN (bounds y~2169), while a
    blind extra back would leave the login form. common.hide_kb
    also keys off mShowRequested, which can outlive the keyboard."""
    for _ in range(3):
        out = adb("shell", "dumpsys", "input_method").stdout
        if "mInputShown=true" not in out:
            return
        adb("shell", "input", "keyevent", "KEYCODE_BACK")
        time.sleep(0.8)


def _type_slow(value):
    """One adb input-text per character (ui.type_value escaping)."""
    for ch in str(value):
        esc = "%%" if ch == "%" else "%s" if ch == " " else ch
        adb("shell", f"input text {shlex.quote(esc)}")
        time.sleep(0.12)
    time.sleep(0.6)


def _clear_focused(cur, want, hint, node, tag, attempt):
    """Clear without Ctrl+A: MOVE_END + DELs, then MOVE_HOME +
    FWD_DELs, so cursor position cannot matter. On a retry with
    real content still present, long-press select-all first
    (openhab_common pattern) in case keyevents are being eaten."""
    if attempt >= 1 and cur not in ("", hint) and node is not None:
        x, y = center(node)
        adb("shell", "input", "swipe", str(x), str(y), str(x), str(y),
            "900")
        time.sleep(1)
        r = dump(tag + "-selectall")
        hit = [n for n in nodes(r)
               if (n.get("text") or "") == "Select all"
               or (n.get("content-desc") or "") == "Select all"]
        if hit:
            tap_node(hit[0])
            time.sleep(0.8)
            adb("shell", "input", "keyevent", "KEYCODE_DEL")
            time.sleep(0.5)
            return
        print("LOGIN clear: no Select all, keyevent clear", tag,
              flush=True)
        tap_node(node)  # long-press may have left a selection/menu
        time.sleep(0.8)
    n = min(90, max(len(cur or ""), len(want)) + 24)
    dels = "; ".join(["input keyevent 67"] * n)    # KEYCODE_DEL
    fwds = "; ".join(["input keyevent 112"] * n)   # KEYCODE_FORWARD_DEL
    adb("shell", f"input keyevent 123; {dels}; "   # MOVE_END ... DEL
                 f"input keyevent 122; {fwds}")    # MOVE_HOME, FWD_DEL
    time.sleep(0.6)


def _fill_login_field(rid, want, hint, tag, secret=False):
    shown = f"<{len(want)} chars>" if secret else repr(want)
    got = None
    for attempt in range(3):
        r = dump(f"{tag}-probe{attempt}")
        r = dismiss_dialogs(r, tag)
        node = _exact_rid_node(r, rid)
        if node is None:
            raise RuntimeError(f"login gate: {rid} absent ui={texts(r)}")
        before = _field_text(r, rid)
        print("LOGIN FIELD", rid, "attempt", attempt, "before",
              f"<{len(before or '')} chars>" if secret else repr(before),
              "want", shown, flush=True)
        if _field_matches(before, want, secret):
            return
        # Tap the exact field and prove focus before typing anything:
        # typing into whichever field kept focus is the splice class.
        focused = None
        for tap_try in range(2):
            tap_node(node)
            time.sleep(1)
            r = dump(f"{tag}-focused{attempt}-{tap_try}")
            focused = _exact_rid_node(r, rid)
            if focused is not None and \
                    focused.get("focused") == "true":
                break
            print("LOGIN FIELD", rid, "not focused after tap",
                  tap_try, "ui=", texts(r), flush=True)
            node = focused or node  # fresh bounds (keyboard shift)
        if focused is None or focused.get("focused") != "true":
            got = before
            _ensure_kb_hidden()  # dropdown/keyboard
            continue
        cur = _field_text(r, rid) or ""
        if rid == "server_url_edit" and cur in ("https://", "http://") \
                and want.startswith("http://"):
            # Prefilled scheme prefix: edit it in place rather than
            # fighting a watcher that may re-add it after a clear.
            # https:// -> http:// is deleting the 's' at index 4.
            if cur == "https://":
                adb("shell", "input keyevent 122; "  # MOVE_HOME
                             "input keyevent 22; input keyevent 22; "
                             "input keyevent 22; input keyevent 22; "
                             "input keyevent 112")   # FWD_DEL the 's'
                time.sleep(0.5)
            adb("shell", "input", "keyevent", "KEYCODE_MOVE_END")
            time.sleep(0.3)
            _type_slow(want[len("http://"):])
        else:
            _clear_focused(cur, want, hint, focused, tag, attempt)
            r = dump(f"{tag}-cleared{attempt}")
            cleared = _field_text(r, rid)
            print("LOGIN FIELD", rid, "after clear",
                  f"<{len(cleared or '')} chars>" if secret
                  else repr(cleared), flush=True)
            if cleared not in ("", hint):
                got = cleared
                if rid == "server_url_edit" and \
                        cleared in ("https://", "http://") and \
                        want.startswith("http://"):
                    # Clear worked but the app re-added the scheme
                    # prefix; next attempt edits it in place.
                    _ensure_kb_hidden()
                    continue
                print("LOGIN FIELD", rid, "clear failed, retrying",
                      flush=True)
                _ensure_kb_hidden()
                continue
            if attempt < 2:
                _type_slow(want)
            else:
                type_value(want)  # whole-string path as last resort
        r = dump(f"{tag}-check{attempt}")
        got = _field_text(r, rid)
        print("FIELD CHECK", tag, rid, "want", shown, "got",
              f"<{len(got or '')} chars>" if secret else repr(got),
              flush=True)
        _ensure_kb_hidden()  # must not eat the next tap
        if _field_matches(got, want, secret):
            return
        print("FIELD CHECK mismatch, retry", tag, rid,
              "attempt", attempt, flush=True)
    raise RuntimeError(
        f"login gate: field check failed {tag} {rid}: want {shown} "
        f"got {f'<{len(got or '')} chars>' if secret else repr(got)} "
        f"(refusing to submit)")


def login(tag):
    # Wait for all three exact fields (login screen can lag launch).
    r = None
    for i in range(15):
        r = dump(tag + "-login0")
        r = dismiss_dialogs(r, tag)
        if all(_exact_rid_node(r, rid) is not None
               for rid, _ in LOGIN_FIELDS):
            break
        print("LOGIN WAIT", i, texts(r), flush=True)
        time.sleep(2)
    else:
        raise RuntimeError(f"login gate: fields never appeared "
                           f"ui={texts(r)}")
    print("LOGIN UI", texts(r), flush=True)
    _fill_login_field("server_url_edit", seed_mod.APP_URL, "",
                      tag + "-server")
    step("type server URL")
    _fill_login_field("user_name_edit", seed_mod.USER, "Username",
                      tag + "-user")
    step("type username")
    _fill_login_field("user_pass_edit", seed_mod.PASS, "Password",
                      tag + "-pass", secret=True)
    step("type password")
    _ensure_kb_hidden()
    # Re-verify all three by exact rid in one dump before submit:
    # an autocomplete acceptance or focus slip between fields must
    # gate here, not become a wrong-server/wrong-user login attempt.
    r = dump(tag + "-login-filled")
    print("LOGIN FILLED", texts(r), flush=True)
    for rid, want, secret in (
            ("server_url_edit", seed_mod.APP_URL, False),
            ("user_name_edit", seed_mod.USER, False),
            ("user_pass_edit", seed_mod.PASS, True)):
        got = _field_text(r, rid)
        if not _field_matches(got, want, secret):
            raise RuntimeError(
                f"login gate: pre-submit {rid} want "
                f"{f'<{len(want)} chars>' if secret else repr(want)} got "
                f"{f'<{len(got or '')} chars>' if secret else repr(got)} "
                f"ui={texts(r)}")
    node = _exact_rid_node(r, "login")
    if node is not None:
        tap_node(node)
        time.sleep(1.2)
    else:
        tap_any(["login"], ["LOG IN", "Log in", "Login"],
                tag + "-submit")
    step("tap Log in")
    # First login downloads metadata; program card is the ready gate.
    # Analytics consent sheet ("help us improve") may cover home: No.
    for i in range(60):
        r = dump(tag + "-home")
        if exact_nodes(r, seed_mod.PROGRAM_NAME):
            break
        if exact_nodes(r, "No") and \
                "help us improve" in ui_text(r):
            tap_any([], ["No"], tag + "-analytics-no")
            time.sleep(2)
            continue
        r = dismiss_dialogs(r, tag)
        if exact_nodes(r, seed_mod.PROGRAM_NAME):
            break
        time.sleep(4)
    else:
        raise RuntimeError(f"login gate: program never appeared "
                           f"ui={texts(r)}")


def select_partner(tag, where):
    """Select Parity Partner A if the category selector is on screen.
    Returns True if selected here. Selector may be a labelled field
    ('Implementing partner') opening an option list, or inline
    options. Already-selected value alone does not count as proof of
    selection unless we tapped it in this journey."""
    r = dump(tag + f"-aoc-probe-{where}")
    flat = ui_text(r)
    print("AOC PROBE", where, texts(r), flush=True)
    if seed_mod.CATEGORY_NAME not in flat and \
            seed_mod.PARTNER_A not in flat:
        return False
    if exact_nodes(r, seed_mod.CATEGORY_NAME):
        tap_any([], [seed_mod.CATEGORY_NAME], tag + f"-aoc-open-{where}")
        step(f"open Implementing partner selector ({where})")
        time.sleep(2)
        r = dump(tag + f"-aoc-options-{where}")
        print("AOC OPTIONS", texts(r), flush=True)
    if exact_nodes(r, seed_mod.PARTNER_A) or \
            find(r, substr=seed_mod.PARTNER_A):
        tap_any([], [seed_mod.PARTNER_A], tag + f"-aoc-pick-{where}")
        step(f"select Parity Partner A ({where})")
        time.sleep(1.5)
        dump(tag + f"-aoc-picked-{where}")
        # Option lists sometimes need Done/OK to commit the choice.
        r = dump(tag + f"-aoc-commit-probe-{where}")
        for lab in ("Done", "OK", "Accept"):
            if exact_nodes(r, lab) and \
                    seed_mod.PARTNER_B in ui_text(r):
                tap_any([], [lab], tag + f"-aoc-commit-{where}")
                step(f"commit partner selection ({where})")
                break
        return True
    print("AOC selector present but Partner A option absent", where,
          flush=True)
    return False


def accept_if_present(tag, labels, step_name):
    r = dump(tag + "-accept-probe")
    for lab in labels:
        if exact_nodes(r, lab):
            tap_any([], [lab], tag + "-accept")
            step(step_name)
            time.sleep(2)
            return True
    return False


def do_task(tag, first_name, second=False):
    selected_at = []
    tap_any([], [seed_mod.PROGRAM_NAME], tag + "-program")
    step("tap program")
    time.sleep(3)
    r = dump(tag + "-tei-list")
    print("TEI LIST UI", texts(r), flush=True)
    r = dismiss_dialogs(r, tag)
    # Search-first registration (app requires searching before adding).
    try:
        set_field(["search"], ["Search", "First name"], first_name,
                  tag + "-search-name")
        step("type search first name")
        hide_kb()
        if not try_tap(["search"], ["Search"], tag + "-search-go"):
            adb("shell", "input", "keyevent", "KEYCODE_ENTER")
            time.sleep(2)
        step("tap search")
    except Exception as e:
        print("search-first miss (register directly)", e, flush=True)
    time.sleep(3)
    r = dump(tag + "-search-results")
    print("SEARCH RESULTS UI", texts(r), flush=True)
    if not try_tap(["fab", "add", "register"],
                   ["Register", "New", "Add", "Create new", "+"],
                   tag + "-register"):
        raise RuntimeError(f"no register action ui={texts(r)}")
    step("tap register")
    time.sleep(3)
    # Org-unit selector, then enrollment-date accept (order may swap).
    for i in range(3):
        r = dump(tag + f"-reg-pre{i}")
        print("REG PRE UI", i, texts(r), flush=True)
        if exact_nodes(r, seed_mod.OU_NAME):
            tap_any([], [seed_mod.OU_NAME], tag + "-ou")
            step("select org unit")
            time.sleep(1.5)
            accept_if_present(tag + "-ou", ["Done", "Accept", "Next", "OK"],
                              "confirm org unit")
            continue
        if exact_nodes(r, "Last name"):
            break
        if accept_if_present(tag + f"-date{i}",
                             ["Accept", "Done", "OK", "Next"],
                             "accept enrollment date"):
            continue
        break
    wait_for(["Last name"], tag + "-reg-form", timeout=60)
    # Attributes (first name may have carried over from search).
    r = dump(tag + "-reg-form2")
    vals = [(n.get("text") or "") for n in nodes(r)
            if "EditText" in n.get("class", "")]
    if first_name not in vals:
        set_field([], ["First name"], first_name, tag + "-first")
        step("type first name")
    set_field([], ["Last name"], seed_mod.LAST_NAME, tag + "-last")
    step("type last name")
    set_field([], ["Age years", "Age"], seed_mod.AGE, tag + "-age")
    step("type age")
    hide_kb()
    try:
        scroll_to("Village", tag + "-village-scroll")
    except Exception as e:
        print("village scroll miss", e, flush=True)
    set_field([], ["Village"], seed_mod.VILLAGE, tag + "-village")
    step("type village")
    hide_kb()
    if select_partner(tag, "registration"):
        selected_at.append("registration")
    dump(tag + "-before-enroll-save")
    if not try_tap(["save", "enroll"],
                   ["Save", "Enroll", "Save and enroll", "Done"],
                   tag + "-enroll-save"):
        # Disk-icon save is often desc-only.
        tap_any([], ["Save"], tag + "-enroll-save2")
    step("save enrollment")
    time.sleep(4)
    wait_for([seed_mod.STAGE_NAME, "Add event", "New event"],
             tag + "-dashboard", timeout=90)
    # Add the stage event.
    r = dump(tag + "-dashboard2")
    print("DASHBOARD UI", texts(r), flush=True)
    if not try_tap([], ["Add event", "New event", "Add", "+"],
                   tag + "-add-event"):
        tap_any([], [seed_mod.STAGE_NAME], tag + "-stage")
        step("tap stage")
        time.sleep(2)
        try_tap([], ["Add event", "New event", "Add", "+"],
                tag + "-add-event2")
    step("add event")
    time.sleep(3)
    for i in range(3):
        r = dump(tag + f"-event-pre{i}")
        print("EVENT PRE UI", i, texts(r), flush=True)
        if exact_nodes(r, "Visit reason"):
            break
        if exact_nodes(r, seed_mod.OU_NAME) and \
                not exact_nodes(r, "Visit reason"):
            tap_any([], [seed_mod.OU_NAME], tag + "-event-ou")
            step("select event org unit")
            accept_if_present(tag + "-event-ou",
                              ["Done", "Accept", "Next", "OK"],
                              "confirm event org unit")
            continue
        if accept_if_present(tag + f"-event-date{i}",
                             ["Accept", "Done", "OK", "Next"],
                             "accept event date"):
            continue
        break
    wait_for(["Visit reason"], tag + "-event-form", timeout=60)
    if not second and select_partner(tag, "event"):
        selected_at.append("event")
    for label, value in seed_mod.DE_VALUES.items():
        try:
            scroll_to(label, tag + "-de-scroll")
        except Exception as e:
            print("de scroll miss", label, e, flush=True)
        set_field([], [label], value, tag + "-de-" + label.split()[0])
        step(f"type {label}")
        hide_kb()
    if second and select_partner(tag, "event-second-route"):
        selected_at.append("event-second-route")
    if not selected_at:
        raise RuntimeError(
            "harness gate: Implementing partner selector never found "
            "in registration or event form (metadata/AOC download "
            "problem or selector label differs; see AOC PROBE dumps)")
    dump(tag + "-before-save")
    # Complete the event (bug: AOC dropped on completion).
    r = dump(tag + "-complete-probe")
    if not try_tap([], ["Complete"], tag + "-complete"):
        # Overflow menu may hold Complete.
        try_tap([], ["More options"], tag + "-overflow")
        time.sleep(1.5)
        dump(tag + "-overflow-menu")
        tap_any([], ["Complete", "Complete event"], tag + "-complete2")
    step("tap Complete")
    time.sleep(2)
    accept_if_present(tag + "-complete-confirm",
                      ["Complete", "Yes", "OK", "Save and complete"],
                      "confirm complete")
    time.sleep(3)
    dump(tag + "-after-save")
    return selected_at


def sync_and_read(tag, first_name):
    """Trigger sync, then poll the server. Buggy sync is rejected, so
    absence after the full poll + sync-error text is the evidence;
    fixed/website presence returns early."""
    for i in range(3):
        r = dump(tag + f"-sync-nav{i}")
        flat = ui_text(r)
        print("SYNC NAV UI", i, texts(r), flush=True)
        if try_tap(["sync"], ["Sync now", "Sync"], tag + "-sync"):
            step("tap sync")
            break
        back()
        time.sleep(2)
    sync_error = None
    t0 = time.time()
    while time.time() - t0 < 150:
        time.sleep(10)
        after, detail = seed_mod.get_state(first_name)
        print("POLL", tag, after, detail.get("event_present"),
              detail.get("status"), flush=True)
        if after == seed_mod.RIGHT:
            return after, detail, sync_error
        r = dump(tag + "-sync-state")
        flat = ui_text(r)
        if "attribute option combo" in flat.lower():
            sync_error = flat[:1000]
            print("SYNC ERROR TEXT", sync_error, flush=True)
            # Error shown + TEI on server but no event: rejection
            # confirmed; one more readback, then stop polling.
            after, detail = seed_mod.get_state(first_name)
            return after, detail, sync_error
    after, detail = seed_mod.get_state(first_name)
    return after, detail, sync_error


def arm(apk, tag, second=False):
    global STEPS
    STEPS = []
    first_name = "Parity" + tag.replace("-", "") + "58142"
    before = seed_mod.seed(first_name)
    print(tag, "before", before, "first_name", first_name, flush=True)
    pkg = install_discover(apk, tag, PKG)
    for perm in ("POST_NOTIFICATIONS", "CAMERA"):
        adb("shell", "pm", "grant", pkg, f"android.permission.{perm}")
    launch(pkg, tag)
    login(tag)
    selected_at = do_task(tag, first_name, second=second)
    after, detail, sync_error = sync_and_read(tag, first_name)
    print(tag, "after", after, "detail", detail,
          "selected_at", selected_at, "steps", len(STEPS), STEPS,
          flush=True)
    return {"tag": tag, "before": before, "after": after,
            "detail": {"event_present": detail.get("event_present"),
                       "tei_present": detail.get("tei_present"),
                       "status": detail.get("status"),
                       "aoc_uid": detail.get("aoc_uid"),
                       "sync_error_seen": bool(sync_error),
                       "aoc_selected_at": selected_at,
                       "steps": list(STEPS), "step_count": len(STEPS)}}


if __name__ == "__main__":
    run_main(arm)
