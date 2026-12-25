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
type server URL, username, password, tap Log in (+ analytics No),
then the attribute form is ALREADY open (CI 51738127346: program
spinner_text on top, First/Last/Age/Village label+input_editText
AutoComplete pairs below; tapping the program name only opens the
All Parity Person / Parity Tracker spinner dropdown and there is
no register action on that dropdown). Fill the 4 attributes
directly by label->paired input, scroll the form for the org-unit
selector (pick Parity Org Unit), Implementing partner ->
Parity Partner A (registration and/or event form, wherever the app
presents it; recorded), enrollment date if interposed, then the
enroll/register/save action (exact labels Enroll/Register/Save and
enroll/...). CI 51743408630: no such label exists -- the 4 filled
attributes end at y=1019 on the 2400px screen, 14 swipes changed
nothing, and texts() drops text/desc-less nodes, so the action is
an icon-only FAB (search magnifier on the search form, checkmark
on registration) invisible in the log. The scan therefore logs
every clickable node and, once scrolling stops moving, taps the
bottom-right/top-right icon FAB, then re-classifies the landing
screen (dashboard = enrolled; Register/+ = register then refill;
attribute form again = registration, refill and FAB again to
enroll; identical screen = FAB no-op gate). CI 51746341599: that
FAB was search, 'Create new' on no-results opened the Enrollment
date picker (clear/Accept, no OK/Cancel) before the registration
form and _open_form gated on it; _open_form now confirms the
picker with Accept (never clear) and continues to the attribute
form refill, then enroll/event as above. If the open form
proves to be search (exact Search action, no enroll action),
search, tap register on the results, refill any non-carried
attributes, then org/partner/enroll as above. Then add event, accept date, fill 4 data elements,
Complete, sync. Verified count comes from the locked run's
recorded steps, never an estimate here.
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
        # Label tap may not open the selector; tap the clickable
        # field/spinner below the label when one exists.
        lab_node = exact_nodes(r, seed_mod.CATEGORY_NAME)[0]
        lx, ly = center(lab_node)
        below = [n for n in nodes(r)
                 if n.get("clickable") == "true"
                 and 0 <= center(n)[1] - ly < 300
                 and not (n.get("resource-id") or "").endswith(
                     "/spinner_text")]
        if below and lab_node.get("clickable") != "true":
            tap_node(min(below, key=lambda n: center(n)[1] - ly))
        else:
            tap_node(lab_node)
        step(f"open Implementing partner selector ({where})")
        time.sleep(2)
        r = dump(tag + f"-aoc-options-{where}")
        print("AOC OPTIONS", texts(r), flush=True)
    _lab, _node = _exact_action(r, (seed_mod.PARTNER_A,))
    if _node is not None:
        tap_node(_node)
        step(f"select Parity Partner A ({where})")
        time.sleep(1.5)
        dump(tag + f"-aoc-picked-{where}")
        # Option lists sometimes need Done/OK to commit the choice.
        r = dump(tag + f"-aoc-commit-probe-{where}")
        if seed_mod.PARTNER_B in ui_text(r):
            lab, node = _exact_action(r, ("Done", "OK", "Accept"))
            if node is not None:
                tap_node(node)
                step(f"commit partner selection ({where})")
        return True
    print("AOC selector present but Partner A option absent", where,
          flush=True)
    return False


def accept_if_present(tag, labels, step_name):
    r = dump(tag + "-accept-probe")
    lab, node = _exact_action(r, tuple(labels))
    if node is not None:
        tap_node(node)
        step(step_name)
        time.sleep(2)
        return True
    return False


ENROLL_LABELS = ("Enroll", "ENROLL", "Register", "REGISTER",
                 "Save and enroll", "Save enrollment", "Enroll now",
                 "Register now", "Create and enroll", "Save", "Create",
                 "Done", "Confirm", "Check", "Submit", "Next",
                 "Continue")
REGISTER_LABELS = ("Register", "REGISTER", "Add new", "Create new",
                   "New registration", "Enroll new", "Register new",
                   "Add", "+")
ORG_LABELS = ("Organisation unit", "Organization unit", "Org unit",
              "Select organisation unit", "Select organization unit",
              "Select org unit", "Organisation", "Organization")


def _exact_action(r, labels):
    """Exact text/desc action node, never the program spinner, a form
    label, or an input. Clickable nodes first. Returns (label, node).
    (tap_any's substring phase would match '+'/'Add' inside unrelated
    text, and its exact phase happily taps spinner_text -- the
    51738127346 failure: tapping 'Parity Tracker 58142' opened the
    All Parity Person / Parity Tracker spinner dropdown.)"""
    for lab in labels:
        cand = [n for n in exact_nodes(r, lab)
                if not (n.get("resource-id") or "").endswith(
                    ("/spinner_text", "/label", "/input_editText"))]
        if cand:
            cand.sort(key=lambda n: n.get("clickable") != "true")
            return lab, cand[0]
    return None, None


def _bounds(n):
    import re as _re
    m = _re.match(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]",
                  n.get("bounds") or "")
    return tuple(map(int, m.groups())) if m else None


def _clickables(r):
    """Every clickable node, incl. text/desc-less icon buttons that
    texts() filters out -- the 51743408630 blind spot: REG SCAN
    showed only spinner+labels+inputs while the enroll/search FAB
    sat unlogged below/right of the form."""
    return [(n.get("text"), n.get("content-desc"),
             n.get("resource-id"), n.get("class"), n.get("bounds"),
             n.get("enabled"))
            for n in nodes(r) if n.get("clickable") == "true"]


_FAB_GOOD = ("fab", "enroll", "register", "save", "search", "done",
             "check", "confirm", "submit", "create", "next",
             "complete", "add")
_FAB_BAD = ("back", "navigation", "menu", "more", "overflow",
            "filter", "sort", "qr", "scan", "camera", "delete",
            "clear", "close", "spinner", "label", "input")


def _fab_action(r):
    """Icon-only form action (search/enroll checkmark FAB or toolbar
    check): small clickable (or fab-rid) node in the bottom area or
    top-right corner, never spinner/label/input/container, never a
    back/menu/filter/scan icon. Keyword rid/desc first, then the
    most bottom-right candidate. Returns (desc-or-rid, node)."""
    cand = []
    for n in nodes(r):
        rid = (n.get("resource-id") or "").lower()
        desc = (n.get("content-desc") or "").strip().lower()
        cls = n.get("class") or ""
        if rid.endswith(("/spinner_text", "/label",
                         "/input_edittext")):
            continue
        if "EditText" in cls or "AutoComplete" in cls:
            continue
        if any(k in rid or k in desc for k in _FAB_BAD):
            continue
        b = _bounds(n)
        if b is None:
            continue
        x1, y1, x2, y2 = b
        w, h = x2 - x1, y2 - y1
        if not (60 <= w <= 420 and 60 <= h <= 420):
            continue  # container/full-width bar, not an icon FAB
        cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
        if not ((1200 < cy <= 2250 and cx > 600)
                or (cy < 350 and cx > 750)):
            continue  # FAB: bottom-right above any bottom nav
            # (nav items sit cy>2250), or toolbar top-right check
        if n.get("enabled") == "false":
            continue
        good = any(k in rid or k in desc for k in _FAB_GOOD)
        if n.get("clickable") != "true" and not good:
            continue  # icon child only counts via a fab-ish rid/desc
        cand.append((not good, n.get("clickable") != "true",
                     -(cx + cy), n))
    if not cand:
        return None, None
    cand.sort(key=lambda t: t[:3])
    node = cand[0][3]
    return (node.get("content-desc") or node.get("resource-id")
            or node.get("class") or "fab"), node


def _attr_input(r, label):
    """Input under an exact form label. CI 51738127346: attributes are
    label + AutoCompleteTextView rid input_editText ('Enter text' /
    'Enter number' hints), so common.set_field (EditText-class only)
    sees no field at all. Pair by geometry: nearest input at/below
    the label."""
    labs = exact_nodes(r, label)
    if not labs:
        return None
    lx, ly = center(labs[0])
    inputs = [n for n in nodes(r)
              if (n.get("resource-id") or "").endswith("/input_editText")
              or "EditText" in n.get("class", "")
              or "AutoComplete" in n.get("class", "")]
    below = [n for n in inputs if center(n)[1] >= ly - 10]
    if not below:
        return None
    return min(below, key=lambda n: (center(n)[1] - ly,
                                     abs(center(n)[0] - lx)))


def _fill_attr(label, value, tag, step_name):
    """Fill one label+input_editText attribute directly (registration
    form is already open after login; see do_task). Tap the paired
    input, prove focus, clear without Ctrl+A (AutoComplete splice
    class, as login), type slowly, verify the paired input's text.
    Already-correct values (search carry-over) are not re-typed and
    not counted as a step. Scrolls down if the label is off-screen."""
    for attempt in range(6):
        r = dump(tag + f"-probe{attempt}")
        r = dismiss_dialogs(r, tag)
        node = _attr_input(r, label)
        if node is None:
            print("ATTR not on screen, scroll", label, texts(r),
                  flush=True)
            adb("shell", "input", "swipe", "540", "1700", "540",
                "800", "300")
            time.sleep(1.2)
            continue
        cur = (node.get("text") or "").strip()
        if cur == str(value):
            print("ATTR already", label, repr(cur), flush=True)
            return False
        tap_node(node)
        time.sleep(1)
        r = dump(tag + f"-focused{attempt}")
        node = _attr_input(r, label)
        if node is None or node.get("focused") != "true":
            print("ATTR not focused", label, texts(r), flush=True)
            _ensure_kb_hidden()
            continue
        cur = (node.get("text") or "").strip()
        hint = cur if cur in ("Enter text", "Enter number") else ""
        if cur and not hint:
            _clear_focused(cur, str(value), hint, node, tag, attempt)
        _type_slow(str(value))
        r = dump(tag + f"-check{attempt}")
        node = _attr_input(r, label)
        # `node is not None`, never truthiness: an Element's bool is
        # its child count, so `if node` made got always None in
        # 51743408630, every fill fell into the retry/'already' path
        # and step() was never counted for the 4 attributes.
        got = (node.get("text") or "").strip() \
            if node is not None else None
        print("ATTR CHECK", label, "want", repr(str(value)),
              "got", repr(got), flush=True)
        _ensure_kb_hidden()
        if got == str(value):
            step(step_name)
            return True
    raise RuntimeError(f"attr gate: could not fill {label!r}="
                       f"{value!r} ui={texts(dump(tag + '-timeout'))}")


def _fill_attributes(tag, first_name):
    _fill_attr("First name", first_name, tag + "-first",
               "type first name")
    _fill_attr("Last name", seed_mod.LAST_NAME, tag + "-last",
               "type last name")
    _fill_attr("Age years", seed_mod.AGE, tag + "-age", "type age")
    _fill_attr("Village", seed_mod.VILLAGE, tag + "-village",
               "type village")


def _select_org_unit(r, tag):
    """Org-unit selector if present on this screen: a labelled field /
    placeholder, or the OU name itself as a tappable field value.
    Opens it, picks Parity Org Unit, confirms. True if handled."""
    lab, node = _exact_action(r, ORG_LABELS)
    if node is None:
        # Placeholder/value under an org label the exact list missed,
        # or OU already shown as the field value: only act if an
        # org-ish label is anywhere on screen (never tap a bare OU
        # mention in e.g. a header).
        flat = ui_text(r).lower()
        if not any(k in flat for k in ("organisation unit",
                                       "organization unit",
                                       "org unit")):
            return False
        lab, node = _exact_action(
            r, (seed_mod.OU_NAME, "Select", "Select one"))
        if node is None:
            return False
    print("ORG UNIT selector via", lab, node.get("bounds"),
          flush=True)
    # If the label itself is not clickable, tap the field below it.
    if node.get("clickable") != "true":
        lx, ly = center(node)
        below = [n for n in nodes(r)
                 if n.get("clickable") == "true"
                 and 0 <= center(n)[1] - ly < 260
                 and not (n.get("resource-id") or "").endswith(
                     "/spinner_text")]
        if below:
            node = min(below, key=lambda n: center(n)[1] - ly)
    tap_node(node)
    step("open org unit selector")
    time.sleep(2)
    r = dump(tag + "-ou-options")
    print("ORG UNIT OPTIONS", texts(r), flush=True)
    lab, node = _exact_action(r, (seed_mod.OU_NAME,))
    if node is None:
        # Selector may already hold the OU and the tap just focused
        # it; if OU is on screen at all, treat as selected, else gate.
        if exact_nodes(r, seed_mod.OU_NAME):
            print("ORG UNIT already selected", flush=True)
            return True
        raise RuntimeError(f"org unit gate: {seed_mod.OU_NAME!r} not "
                           f"in selector ui={texts(r)}")
    tap_node(node)
    step("select org unit")
    time.sleep(1.5)
    accept_if_present(tag + "-ou", ["Done", "Accept", "Select", "OK",
                                    "Next"], "confirm org unit")
    return True


def _confirm_date_picker(r, tag):
    """Confirm an interposed date picker, True if one was confirmed.
    CI 51746341599: search FAB -> no results -> 'Create new' opens an
    'Enrollment date' picker (android:id/alertTitle +
    date_picker_header_*) BEFORE the registration attribute form,
    with 'clear' (com.dhis2:id/clearBtn) and 'Accept'
    (com.dhis2:id/acceptBtn) -- no OK/Cancel. _open_form looped on
    it for all 20 rounds and gated. Confirm with Accept (exact rid
    first, exact Accept/OK label fallback); NEVER clear/Cancel,
    which would drop the enrollment date / abort registration.
    Detection requires picker structure (acceptBtn rid or
    date_picker_header), so a stray 'Accept' elsewhere is untouched."""
    accept = _exact_rid_node(r, "acceptBtn")
    is_picker = accept is not None or any(
        "date_picker_header" in (n.get("resource-id") or "")
        for n in nodes(r))
    if not is_picker:
        return False
    if accept is None:
        _lab, accept = _exact_action(r, ("Accept", "OK"))
    if accept is None:
        raise RuntimeError(
            f"date picker gate: picker present but no Accept/OK "
            f"action ui={texts(r)} clickables={_clickables(r)}")
    title = [n.get("text") for n in nodes(r)
             if (n.get("resource-id") or "").endswith("/alertTitle")]
    print("DATE PICKER confirm", title, accept.get("text"),
          accept.get("resource-id"), accept.get("bounds"), flush=True)
    dump(tag + "-before-date-accept")
    tap_node(accept)
    step("confirm enrollment date (Accept)")
    time.sleep(3)
    return True


def _open_form(tag):
    """Get to the attribute form without ever tapping spinner_text.
    CI 51738127346: after login+analytics-No the form is ALREADY open
    (program spinner on top, First/Last/Age/Village label+input
    pairs below) -- tapping the program name there only opens the
    All Parity Person / Parity Tracker dropdown. Fallbacks for other
    landings: register action on a TEI list, or a non-spinner program
    card on a home list. CI 51746341599: 'Create new' after search
    interposes the Enrollment date picker before the form; confirm
    it (Accept) and keep looping to the attribute form, after which
    the caller refills attributes and continues to enroll/event."""
    for i in range(20):
        r = dump(tag + f"-open{i}")
        r = dismiss_dialogs(r, tag)
        print("OPEN UI", i, texts(r), flush=True)
        if exact_nodes(r, "First name") and \
                exact_nodes(r, "Last name"):
            print("FORM ALREADY OPEN (attributes on screen)",
                  flush=True)
            return r
        if _confirm_date_picker(r, tag + f"-open{i}"):
            continue
        cards = [n for n in exact_nodes(r, seed_mod.PROGRAM_NAME)
                 if not (n.get("resource-id") or "").endswith(
                     "/spinner_text")]
        if cards:
            tap_node(cards[0])
            step("tap program")
            time.sleep(3)
            continue
        lab, node = _exact_action(r, REGISTER_LABELS)
        if node is not None:
            tap_node(node)
            step("tap register")
            time.sleep(3)
            continue
        time.sleep(3)
    raise RuntimeError(f"open gate: attribute form never appeared "
                       f"ui={texts(dump(tag + '-open-timeout'))}")


def do_task(tag, first_name, second=False):
    selected_at = []
    _open_form(tag)
    # Registration/search attribute form is open: fill directly. No
    # program-spinner tap, no search-name field hunt (51738127346).
    _fill_attributes(tag, first_name)
    searched = False
    org_done = False
    partner_probes = 0
    prev_sig = None
    fab_taps = 0
    for i in range(20):
        r = dump(tag + f"-reg-scan{i}")
        r = dismiss_dialogs(r, tag)
        print("REG SCAN UI", i, texts(r), flush=True)
        print("REG SCAN CLICKABLES", i, _clickables(r), flush=True)
        if not org_done and _select_org_unit(r, tag + "-reg"):
            org_done = True
            prev_sig = None
            continue
        if "registration" not in selected_at and partner_probes < 2 \
                and (seed_mod.CATEGORY_NAME in ui_text(r)
                     or seed_mod.PARTNER_A in ui_text(r)):
            partner_probes += 1
            if select_partner(tag, "registration"):
                selected_at.append("registration")
                prev_sig = None
                continue
        # Enrollment-date picker/dialog, if it interposes.
        if accept_if_present(tag + f"-date{i}",
                             ["Accept", "OK"],
                             "accept enrollment date"):
            prev_sig = None
            continue
        sig = tuple(texts(r))
        form_end = (sig == prev_sig)  # scroll stopped moving
        prev_sig = sig
        lab, node = _exact_action(r, ENROLL_LABELS)
        # 'Done'/'Create' alone are weak: only as exact actions when
        # no stronger label exists (list order already ensures that).
        # A pinned Enroll/Save must not fire before the org/partner
        # controls below the attributes have been scanned: defer
        # until partner is selected or the form stops scrolling
        # (partner may legitimately live only in the event form).
        if node is not None and (selected_at or form_end or i >= 12):
            dump(tag + "-before-enroll-save")
            tap_node(node)
            step(f"tap {lab} (enroll/register)")
            time.sleep(4)
            break
        if node is not None:
            print("ENROLL deferred until org/partner scan ends",
                  lab, flush=True)
        lab, node = _exact_action(r, ("Search", "SEARCH"))
        if node is not None and not searched and \
                (form_end or i >= 12):
            # This was the search form, not registration: search,
            # then register from the results and refill (carry-over
            # values are skipped, not re-counted).
            searched = True
            tap_node(node)
            step("tap search")
            time.sleep(4)
            for j in range(8):
                r = dump(tag + f"-search-results{j}")
                r = dismiss_dialogs(r, tag)
                print("SEARCH RESULTS UI", j, texts(r), flush=True)
                lab, node = _exact_action(r, REGISTER_LABELS)
                if node is not None:
                    tap_node(node)
                    step("tap register")
                    time.sleep(3)
                    break
                adb("shell", "input", "swipe", "540", "1700",
                    "540", "800", "300")
                time.sleep(1.2)
            else:
                raise RuntimeError(
                    f"no register action after search "
                    f"ui={texts(dump(tag + '-search-timeout'))}")
            _open_form(tag + "-post-search")
            _fill_attributes(tag + "-post-search", first_name)
            prev_sig = None
            partner_probes = 0
            continue
        # Icon-only FAB (51743408630): no Enroll/Register/Save/
        # Search label at all, form already fits (Village ends
        # y=1019/2400) and swipes move nothing, so once the scan
        # signature stops changing the bottom-right FAB is the
        # form action -- search magnifier on the search form,
        # checkmark enroll on registration. Only on the attribute
        # form, capped, and the landing screen is re-classified
        # below instead of assuming the tap enrolled.
        fab_lab, fab_node = _fab_action(r)
        if fab_node is not None and form_end and fab_taps < 4 \
                and exact_nodes(r, "First name"):
            pre_sig = sig
            fab_taps += 1
            print("REG FAB TAP", fab_taps, fab_lab,
                  fab_node.get("bounds"), flush=True)
            dump(tag + f"-before-fab{fab_taps}")
            tap_node(fab_node)
            step(f"tap form FAB {fab_lab} (search/enroll)")
            time.sleep(4)
            enrolled = False
            refill = False
            for k in range(3):
                r = dump(tag + f"-post-fab{fab_taps}-{k}")
                r = dismiss_dialogs(r, tag)
                print("POST FAB UI", fab_taps, k, texts(r),
                      flush=True)
                print("POST FAB CLICKABLES", fab_taps, k,
                      _clickables(r), flush=True)
                if exact_nodes(r, seed_mod.STAGE_NAME) or \
                        _exact_action(
                            r, ("Add event", "New event",
                                "Add new event"))[1] is not None:
                    enrolled = True  # dashboard: FAB was enroll
                    break
                lab, node = _exact_action(r, REGISTER_LABELS)
                if node is not None:
                    # Search results / no-results: register, then
                    # refill below (carry-over skipped, not counted).
                    tap_node(node)
                    step(f"tap {lab} (register after search)")
                    time.sleep(3)
                    _open_form(tag + "-post-fab-register")
                    refill = True
                    break
                if exact_nodes(r, "First name"):
                    if k == 0 and tuple(texts(r)) == pre_sig:
                        raise RuntimeError(
                            f"enroll gate: FAB {fab_lab!r} at "
                            f"{fab_node.get('bounds')} was a no-op "
                            f"(identical form after tap; validation "
                            f"or wrong icon) ui={texts(r)} "
                            f"clickables={_clickables(r)}")
                    refill = True  # registration form: refill, rescan
                    break
                # No form/dashboard/register label: a register '+'
                # FAB or an interposed dialog. Tap a further FAB
                # if one exists; otherwise hand back to the scan
                # loop (org/date/partner handling at its top).
                fab2_lab, fab2_node = _fab_action(r)
                if fab2_node is None or fab_taps >= 4:
                    break
                fab_taps += 1
                print("REG FAB TAP", fab_taps, fab2_lab,
                      fab2_node.get("bounds"), flush=True)
                tap_node(fab2_node)
                step(f"tap form FAB {fab2_lab} (register/add)")
                time.sleep(4)
            if enrolled:
                break
            if refill:
                _fill_attributes(tag + f"-post-fab{fab_taps}",
                                 first_name)
                partner_probes = 0
            prev_sig = None
            continue
        # Nothing actionable yet: org/partner/date/enroll controls
        # are below the attributes in the scrolling form.
        adb("shell", "input", "swipe", "540", "1800", "540", "700",
            "300")
        time.sleep(1.2)
    else:
        r = dump(tag + "-enroll-timeout")
        raise RuntimeError(
            f"enroll gate: no enroll/register/save action found "
            f"ui={texts(r)} clickables={_clickables(r)}")
    # A date/org dialog may still interpose after the enroll tap.
    for i in range(3):
        r = dump(tag + f"-post-enroll{i}")
        print("POST ENROLL UI", i, texts(r), flush=True)
        if exact_nodes(r, seed_mod.STAGE_NAME) or \
                _exact_action(r, ("Add event", "New event",
                                  "Add new event"))[1] is not None:
            break
        if _select_org_unit(r, tag + "-post-enroll"):
            continue
        if accept_if_present(tag + f"-post-enroll-date{i}",
                             ["Accept", "Done", "OK", "Enroll",
                              "Register", "Save"],
                             "confirm enrollment"):
            time.sleep(2)
            continue
        time.sleep(2)
    wait_for([seed_mod.STAGE_NAME, "Add event", "New event"],
             tag + "-dashboard", timeout=90)
    # Add the stage event.
    r = dump(tag + "-dashboard2")
    print("DASHBOARD UI", texts(r), flush=True)
    lab, node = _exact_action(
        r, ("Add event", "New event", "Add new event", "Add", "+"))
    if node is None:
        lab, node = _exact_action(r, (seed_mod.STAGE_NAME,))
        if node is None:
            raise RuntimeError(f"dashboard gate: no stage/add-event "
                               f"ui={texts(r)}")
        tap_node(node)
        step("tap stage")
        time.sleep(2)
        r = dump(tag + "-stage-open")
        print("STAGE UI", texts(r), flush=True)
        lab, node = _exact_action(
            r, ("Add event", "New event", "Add new event", "Add",
                "+"))
        if node is None:
            raise RuntimeError(f"stage gate: no add-event action "
                               f"ui={texts(r)}")
    tap_node(node)
    step("add event")
    time.sleep(3)
    for i in range(4):
        r = dump(tag + f"-event-pre{i}")
        print("EVENT PRE UI", i, texts(r), flush=True)
        if exact_nodes(r, "Visit reason"):
            break
        if _select_org_unit(r, tag + "-event"):
            continue
        if accept_if_present(tag + f"-event-date{i}",
                             ["Accept", "Done", "OK", "Next"],
                             "accept event date"):
            continue
        time.sleep(2)
    wait_for(["Visit reason"], tag + "-event-form", timeout=60)
    if not second and select_partner(tag, "event"):
        selected_at.append("event")
    for label, value in seed_mod.DE_VALUES.items():
        _fill_attr(label, value,
                   tag + "-de-" + label.split()[0], f"type {label}")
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
    print("COMPLETE PROBE UI", texts(r), flush=True)
    lab, node = _exact_action(
        r, ("Complete", "Complete event", "COMPLETE"))
    if node is None:
        # Overflow menu may hold Complete; scroll the form end first.
        for i in range(4):
            adb("shell", "input", "swipe", "540", "1800", "540",
                "700", "300")
            time.sleep(1.2)
            r = dump(tag + f"-complete-scroll{i}")
            print("COMPLETE SCROLL UI", i, texts(r), flush=True)
            lab, node = _exact_action(
                r, ("Complete", "Complete event", "COMPLETE"))
            if node is not None:
                break
    if node is None:
        lab, node = _exact_action(r, ("More options",))
        if node is not None:
            tap_node(node)
            step("open overflow menu")
            time.sleep(1.5)
            r = dump(tag + "-overflow-menu")
            print("OVERFLOW UI", texts(r), flush=True)
            lab, node = _exact_action(
                r, ("Complete", "Complete event", "COMPLETE"))
    if node is None:
        raise RuntimeError(f"complete gate: no Complete action "
                           f"ui={texts(r)}")
    tap_node(node)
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
