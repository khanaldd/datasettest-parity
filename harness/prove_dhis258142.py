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
form refill, then enroll/event as above. CI 51749792862: Accept
lands NOT on a flat attribute form but on the sectioned enrollment
form 'Enroll in Parity Tracker 58142': section 1 'Enrollment data'
2/2 expanded (Enrollment date * = 2026-12-25 inputEditText,
Enrolling OU: * = Parity Org Unit, 'Next' com.dhis2:id/sectionButton
[807,896][1038,1001]), section 2 'Attributes - Parity Person' 4/4
collapsed (search attributes carried over, hence 4/4) -- no First/
Last name nodes exist until that section expands, so _open_form's
attribute gate looped 20x on an already-complete form. _open_form
now recognises the sectioned enrollment form and navigates it:
tap the sectionButton Next first, then the Attributes section
header, then (only if both are no-ops) the icon FAB, returning the
expanded attribute form for refill or the dashboard if the FAB
enrolled directly. Section-form labels carry the mandatory '*'
(Enrollment date *), so attribute/DE label matching is
asterisk-tolerant. The same section navigation (Next/header/FAB,
partner probe before advancing) carries the event-pre screen to
the DE form. If the open form
proves to be search (exact Search action, no enroll action),
search, tap register on the results, refill any non-carried
attributes, then org/partner/enroll as above. Then add event, accept date, fill 4 data elements,
Complete, sync. Verified count comes from the locked run's
recorded steps, never an estimate here.
CI 51753110411: enrollment lands on the TEI dashboard ('Edit parity
person', Not synced/Sync, stage card 'Parity Visit' 0 events,
addStageButton [912,986][1038,1112] with desc 'New event'). Tapping
it opens a menu (Schedule new / Add new / Referral), NOT the event
form; the event-pre loop scrolled (dismissing the menu), then
_select_org_unit mistook the dashboard summary 'Enrolled in: Parity
Org Unit' for a selector -- bare 'org unit' is a substring of the OU
name itself -- and looped tapping it (fake steps 15-32) until the
'Visit reason' wait timed out on the dashboard. Event-pre now taps
'Add new' on that menu before any org/scroll handling, re-taps
addStageButton by exact rid if back on the dashboard (the generic
FAB hunt requires cy>1200, the stage '+' sits at cy~1049), and
_select_org_unit refuses dashboard summaries / plain non-clickable
OU text. Then partner select, DE fill, Complete, sync as below.
Second route: same, but AOC selected AFTER filling data elements
(order swap; bug is 'not stored after event completion').
Explore-first: every screen dumped; a missing selector/field is a
harness gate (raise), never a verdict.
CI 51757790582 (full): buggy null 3/3 AND fixed null 3/3, TEI/event
absent on server. Log UI after complete: buggy completion stacks a
'Parity Partner Combo' AOC prompt (Partner A/B, clear/Cancel; back
does not dismiss it) under/over 'Generate new event / Do you want
to create another event?' (Cancel/OK); the old sync nav back()x3
never reached a sync trigger on buggy (steps end complete+confirm)
and fixed tapped dashboard 'Sync' once with the poll UI unlogged,
still null. sync_and_read now logs post-complete UI, dismisses
Generate via Cancel and the combo prompt via Cancel (never
re-selecting Partner A there, which would mask the dropped AOC),
then tries sync triggers in order -- dashboard Sync / syncButton,
overflow Sync now, home/settings Sync now -- polling the server
with UI logged after each, and gates (raise) if no trigger was
ever tapped, so a null is never read as evidence without sync.
Second route in that run never left the 'Parity Tracker 58142 -
New event' screen (Parity Visit detailsStageName, Event date *,
Org unit *, Implementing partner *): NEXT (action_button) only
appears once the mandatory partner is selected, so deferring the
partner spun event-pre 14x and the Visit-reason wait timed out.
Event-pre now recognises the New event screen, selects the
mandatory partner there on both routes (second route then attempts
a post-DE re-selection on the DE form / Details tab), and taps
NEXT explicitly instead of via the dashboard FAB fallback
(_is_dashboard no longer matches the New event screen's stage
name). Fixed DE header showed '... | Parity Partner A', buggy
did not -- the dropped AOC is visible before completion.
CI 51767251377 (explore-fixed): dashboard 'Sync' does NOT upload;
it opens a bottom sheet 'Sync needed / Do you want to send your
changes for this Parity Person / ... | Parity Partner A / Tap
here to explore / Not now / Send' (Send text [870,2187][954,2236]
inside clickable [807,2149][1017,2275]). _confirm_sync_if_asked
only knew Sync now/Synchronize/Manual sync/Yes, never tapped
Send, so the TEI stayed local 'Not synced' through the dashboard
poll; the settings loop then tapped the sheet's 'sync' icon 5x
(fake steps 27-31) and back() dismissed the sheet unsent. That
is the upload blocker -- not sync period (manual Send bypasses
it), org unit, or program access (seed assigns capture/dataView/
teiSearch OU, program OPEN + OU-linked, rwrw sharing). Confirm
now taps Send on that sheet (and re-taps if it reappears during
the poll), the sheet is excluded from overflow/settings triggers,
polls are longer, sync-status text is logged every round, and
unfiltered server TEI/event counts are printed pre/post sync.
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
    ('Implementing partner', possibly 'Implementing partner *' in
    the sectioned form) opening an option list, or inline options.
    Already-selected value alone does not count as proof of
    selection unless we tapped it in this journey. If the selector
    is below the fold (event form sections), scroll-probe down and
    restore the scroll position when it is not found, so the DE
    fill that follows still starts where it left off."""
    r = None
    scrolled = 0
    for probe in range(3):
        r = dump(tag + f"-aoc-probe-{where}-{probe}")
        flat = ui_text(r)
        print("AOC PROBE", where, probe, texts(r), flush=True)
        if seed_mod.CATEGORY_NAME in flat or \
                seed_mod.PARTNER_A in flat:
            break
        if probe < 2:
            adb("shell", "input", "swipe", "540", "1700", "540",
                "800", "300")
            time.sleep(1.2)
            scrolled += 1
    else:
        for _ in range(scrolled):
            adb("shell", "input", "swipe", "540", "800", "540",
                "1700", "300")
            time.sleep(0.8)
        return False
    if _label_nodes(r, seed_mod.CATEGORY_NAME):
        # Label tap may not open the selector; tap the clickable
        # field/spinner below the label when one exists. Never the
        # sectionButton Next below it -- advancing the section
        # without selecting would skip the AOC entirely.
        lab_node = _label_nodes(r, seed_mod.CATEGORY_NAME)[0]
        lx, ly = center(lab_node)
        below = [n for n in nodes(r)
                 if n.get("clickable") == "true"
                 and 0 <= center(n)[1] - ly < 300
                 and not (n.get("resource-id") or "").endswith(
                     ("/spinner_text", "/sectionButton"))]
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


def _label_nodes(r, label):
    """Form-label nodes for `label`, asterisk/colon tolerant: the
    search form shows plain 'First name' (51738127346) but the
    sectioned enrollment form marks mandatory fields 'Enrollment
    date *' / 'Enrolling OU: *' (51749792862), so the carried-over
    attributes and compulsory DEs presumably render 'First name *'
    / 'Visit reason *' once their section expands. Exact match
    first, then label + only '*'/':'/space suffix. Never a bare
    prefix match ('Age' must not match 'Age years')."""
    hits = exact_nodes(r, label)
    if hits:
        return hits
    out = []
    for n in nodes(r):
        for raw in (n.get("text") or "", n.get("content-desc") or ""):
            t = raw.strip()
            if t.lower().startswith(label.lower()) and \
                    t[len(label):].strip(" *:") == "":
                out.append(n)
                break
    return out


def _attr_input(r, label):
    """Input under an exact form label. CI 51738127346: attributes are
    label + AutoCompleteTextView rid input_editText ('Enter text' /
    'Enter number' hints), so common.set_field (EditText-class only)
    sees no field at all. Pair by geometry: nearest input at/below
    the label. Section-form inputs use rid inputEditText instead
    (51749792862); the EditText-class arm covers both."""
    labs = _label_nodes(r, label)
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
    not counted as a step. Scrolls if the label is off-screen: down
    first (fields below), then back up -- a partner probe or section
    advance may have left the form scrolled past the first DE, and
    down-only scrolling would gate on a field that is above."""
    for attempt in range(9):
        r = dump(tag + f"-probe{attempt}")
        r = dismiss_dialogs(r, tag)
        node = _attr_input(r, label)
        if node is None:
            print("ATTR not on screen, scroll", label, texts(r),
                  flush=True)
            if attempt < 3:
                adb("shell", "input", "swipe", "540", "1700", "540",
                    "800", "300")
            else:
                adb("shell", "input", "swipe", "540", "800", "540",
                    "1700", "300")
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
    # Dashboard summary is NOT a selector (51753110411): 'Enrolled
    # in: Parity Org Unit' under 'Edit parity person' / Not synced
    # is plain TextView text; tapping it is a no-op and looping on
    # it starved the add-event menu handling until timeout.
    if _is_dashboard(r) or any(
            (n.get("text") or "").strip().startswith("Enrolled in")
            for n in nodes(r)):
        return False
    lab, node = _exact_action(r, ORG_LABELS)
    if node is None:
        # Placeholder/value under an org label the exact list missed,
        # or OU already shown as the field value: only act if an
        # org-ish label is anywhere on screen (never tap a bare OU
        # mention in e.g. a header). Bare 'org unit' must NOT be a
        # trigger: it is a substring of OU_NAME itself, so every
        # screen merely mentioning the OU passed this check.
        flat = ui_text(r).lower()
        if not any(k in flat for k in ("organisation unit",
                                       "organization unit",
                                       "enrolling ou",
                                       "select org")):
            return False
        lab, node = _exact_action(
            r, (seed_mod.OU_NAME, "Select", "Select one"))
        if node is None:
            return False
        # OU name as selector only if it is a real field: clickable,
        # an input/spinner, or rid-bearing. Plain summary TextView
        # (no rid, not clickable) is display text, not a control.
        if lab == seed_mod.OU_NAME and \
                node.get("clickable") != "true" and \
                not node.get("resource-id") and \
                "EditText" not in (node.get("class") or "") and \
                "Spinner" not in (node.get("class") or ""):
            print("ORG UNIT plain text only, not a selector",
                  node.get("bounds"), flush=True)
            return False
    if node.get("enabled") == "false":
        # Already-filled disabled field (Enrolling OU on the
        # enrollment form): value is set, tapping counts fake steps.
        print("ORG UNIT field disabled/already set via", lab,
              node.get("bounds"), flush=True)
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


def _section_headers(r):
    """Section header rows of a sectioned form: (name, info, node)
    from com.dhis2:id/sectionName + sectionFieldsInfo ('2/2',
    '4/4'). CI 51749792862 enrollment form: 'Enrollment data' 2/2
    expanded, 'Attributes - Parity Person' 4/4 collapsed, plus a
    duplicate 'Enrollment data' header (sticky/RecyclerView echo)
    with no fields under it -- callers must not assume uniqueness,
    and must prefer the header that has a sectionButton/fields."""
    infos = [n for n in nodes(r)
             if (n.get("resource-id") or "").endswith(
                 "/sectionFieldsInfo")]
    out = []
    for n in nodes(r):
        if (n.get("resource-id") or "").endswith("/sectionName"):
            ny = center(n)[1]
            info = min(infos, key=lambda m: abs(center(m)[1] - ny),
                       default=None)
            out.append(((n.get("text") or "").strip(),
                        (info.get("text") or "").strip()
                        if info is not None
                        and abs(center(info)[1] - ny) < 80 else "",
                        n))
    return out


def _is_enrollment_form(r):
    """Sectioned enrollment form (51749792862): title 'Enroll in
    Parity Tracker 58142', section 1 Enrollment data 2/2 with
    Enrollment date * already set (2026-12-25, confirmed via the
    date picker) and Enrolling OU already Parity Org Unit, section
    2 Attributes 4/4 collapsed. Distinct from the flat search form
    (spinner_text + attribute inputs, no sectionName nodes)."""
    names = [name for name, _info, _n in _section_headers(r)]
    return any(name == "Enrollment data" for name in names) or \
        any((n.get("text") or "").strip().startswith("Enroll in ")
            for n in nodes(r))


def _is_new_event_screen(r):
    """'Parity Tracker 58142 - New event' creation screen
    (51757790582): Parity Visit as detailsStageName, Event date *,
    Org unit *, Implementing partner *, NEXT (action_button) only
    once the mandatory partner is selected. Distinct from the TEI
    dashboard (programStageName/programStageCount/addStageButton)
    and the DE form (programStageName + Visit reason labels)."""
    return _exact_rid_node(r, "detailsStageName") is not None or \
        ("- New event" in ui_text(r)
         and bool(_label_nodes(r, "Event date")))


def _is_dashboard(r):
    # Stage name alone is NOT dashboard: it also heads the New
    # event screen (detailsStageName) and the DE form
    # (programStageName), which made event-pre treat New event as
    # dashboard and tap NEXT via the add-event FAB fallback, and
    # spin the second route there (51757790582).
    if _is_new_event_screen(r):
        return False
    return _exact_rid_node(r, "addStageButton") is not None or \
        _exact_rid_node(r, "programStageCount") is not None or \
        _exact_action(r, ("Add event", "New event",
                          "Add new event"))[1] is not None


def _attributes_visible(r):
    """Attribute section expanded: at least two attribute labels on
    screen (First name may have scrolled off the top after the
    section advance + scroll probe; a collapsed Attributes header
    shows none of them)."""
    return sum(bool(_label_nodes(r, lab)) for lab in
               ("First name", "Last name", "Age years",
                "Village")) >= 2


def _tap_section_button(r, tag, step_name):
    """Tap the sectioned form's advance button by exact rid
    sectionButton ('Next' [807,896][1038,1001] on Enrollment data,
    51749792862; text may become Save/Done on the last section).
    Exact rid only: a text-'Next' hunt could hit the date picker's
    Next month or a dialog. Returns the button text, or None."""
    btns = [n for n in nodes(r)
            if (n.get("resource-id") or "").endswith("/sectionButton")
            and n.get("enabled") != "false" and _bounds(n)]
    if not btns:
        return None
    # The expanded section's button sits above the next collapsed
    # header; with duplicate/sticky echoes, the topmost enabled
    # button is the live one.
    btn = min(btns, key=lambda n: center(n)[1])
    print("SECTION BUTTON", tag, repr(btn.get("text")),
          btn.get("bounds"), "of", len(btns), flush=True)
    dump(tag + "-before-section-button")
    tap_node(btn)
    step(step_name)
    time.sleep(3)
    return (btn.get("text") or "Next").strip()


def _tap_section_header(r, prefix, tag, step_name):
    """Tap a collapsed section header by sectionName prefix (e.g.
    'Attributes'). The TextView itself may not be clickable; the
    tap lands on its header row, whose parent handles it. Skips a
    header already expanded (its fields are the ones on screen is
    the caller's check -- here: prefer the lowest matching header
    so a sticky duplicate at the top is not tapped instead of the
    real collapsed row below the expanded section)."""
    hits = [(name, info, n) for name, info, n in _section_headers(r)
            if name.lower().startswith(prefix.lower())]
    if not hits:
        return False
    name, info, node = max(hits, key=lambda h: center(h[2])[1])
    print("SECTION HEADER TAP", tag, repr(name), info,
          node.get("bounds"), flush=True)
    dump(tag + "-before-section-header")
    tap_node(node)
    step(step_name)
    time.sleep(3)
    return True


def _navigate_enrollment_sections(tag):
    """Drive the sectioned enrollment form (51749792862) to the
    expanded attribute form, or to the dashboard if advancing
    enrolls directly. Enrollment data is already 2/2 (date
    2026-12-25 from the picker Accept, OU Parity Org Unit) and
    Attributes already 4/4 carried from search, so nothing here
    re-types date/OU/attributes -- refill verification is the
    caller's _fill_attributes, which skips already-correct values.
    Order: sectionButton Next (the form's own advance), then the
    Attributes section header, then the icon FAB (enroll/save
    checkmark) only if both were no-ops. A no-op is an unchanged
    text signature; each strategy is tried at most twice so a
    validation block gates with full UI+clickables instead of
    looping. Returns the landing dump (attributes or dashboard)."""
    tried = {"next": 0, "header": 0, "fab": 0}
    scrolled = False
    prev_sig = None
    for i in range(8):
        r = dump(tag + f"-enroll-section{i}")
        r = dismiss_dialogs(r, tag)
        print("ENROLL SECTION UI", i, texts(r), flush=True)
        print("ENROLL SECTION HEADERS", i,
              [(name, info) for name, info, _n
               in _section_headers(r)],
              "clickables", _clickables(r), flush=True)
        if _attributes_visible(r):
            print("ENROLL SECTION attributes expanded", flush=True)
            return r
        if _is_dashboard(r):
            print("ENROLL SECTION dashboard (enrolled)", flush=True)
            return r
        if _confirm_date_picker(r, tag + f"-enroll-section{i}"):
            prev_sig = None
            continue
        if not _is_enrollment_form(r):
            # Left the enrollment form some other way (dialog,
            # TEI list...): hand back to _open_form's loop rather
            # than tapping section controls that are not there.
            return r
        sig = tuple(texts(r))
        moved = prev_sig is None or sig != prev_sig
        prev_sig = sig
        if (tried["next"] or tried["header"]) and not scrolled:
            # The advance may have expanded Attributes below the
            # fold (header was at y~1081, 4 fields + button follow):
            # scroll once to reveal First/Last name before tapping
            # Next again, which on the last section could save/
            # enroll without the refill verification.
            scrolled = True
            adb("shell", "input", "swipe", "540", "1800", "540",
                "700", "300")
            time.sleep(1.2)
            prev_sig = None
            continue
        # Next first while it is moving the form; a Next that
        # changed nothing twice means it is not the advance here.
        if tried["next"] < 2 and (moved or tried["next"] == 0):
            btn = _tap_section_button(
                r, tag + f"-enroll-next{i}",
                "tap Next (enrollment section)")
            if btn is not None:
                tried["next"] += 1
                continue
        if tried["header"] < 2:
            if _tap_section_header(
                    r, "Attributes", tag + f"-enroll-header{i}",
                    "tap Attributes section"):
                tried["header"] += 1
                continue
        if tried["fab"] < 1:
            fab_lab, fab_node = _fab_action(r)
            if fab_node is not None:
                print("ENROLL SECTION FAB TAP", fab_lab,
                      fab_node.get("bounds"), flush=True)
                dump(tag + "-before-enroll-fab")
                tap_node(fab_node)
                step(f"tap enrollment FAB {fab_lab} (enroll/save)")
                time.sleep(4)
                tried["fab"] += 1
                prev_sig = None
                continue
        # Nothing left to try on this screen: scroll once in case
        # the Attributes header / FAB is below the fold, then gate.
        if i < 7 and tried["next"] >= 2 and tried["header"] >= 2:
            adb("shell", "input", "swipe", "540", "1800", "540",
                "700", "300")
            time.sleep(1.2)
            prev_sig = None
            continue
        break
    r = dump(tag + "-enroll-section-timeout")
    raise RuntimeError(
        f"enrollment section gate: attributes never expanded and "
        f"no dashboard ui={texts(r)} clickables={_clickables(r)}")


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
    the caller refills attributes and continues to enroll/event.
    CI 51749792862: Accept lands on the sectioned enrollment form
    (Enrollment data 2/2, date 2026-12-25 set, Attributes 4/4
    collapsed -- no First/Last name nodes at all), so the plain
    attribute gate looped 20x and died. That form is navigated by
    its sections (Next sectionButton / Attributes header / FAB);
    the return is then the expanded attribute form OR the
    dashboard if advancing enrolled directly -- callers check
    _is_dashboard before refilling."""
    for i in range(20):
        r = dump(tag + f"-open{i}")
        r = dismiss_dialogs(r, tag)
        print("OPEN UI", i, texts(r), flush=True)
        if _attributes_visible(r):
            print("FORM ALREADY OPEN (attributes on screen)",
                  flush=True)
            return r
        if _confirm_date_picker(r, tag + f"-open{i}"):
            continue
        if _is_enrollment_form(r):
            return _navigate_enrollment_sections(tag)
        if _is_dashboard(r):
            print("FORM OPEN landed on dashboard (enrolled)",
                  flush=True)
            return r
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
    r = dump(tag + "-open-timeout")
    raise RuntimeError(f"open gate: attribute form never appeared "
                       f"ui={texts(r)} clickables={_clickables(r)}")


def _tap_add_event(r, tag):
    """Tap the dashboard add-event control, True if tapped.
    CI 51753110411: stage card 'Parity Visit' 0 events with
    com.dhis2:id/addStageButton ComposeView [912,986][1038,1112]
    (clickable) wrapping desc 'New event' [944,1018][1007,1081].
    Exact rid first; the generic _fab_action cannot see it (its
    bottom-FAB window requires cy>1200, this '+' is at cy~1049,
    mid-screen beside the stage row), which is why the old
    dashboard fallback in event-pre never fired. Tapping it opens
    the Schedule new / Add new / Referral menu -- the caller must
    then tap 'Add new'; this alone does not open the event form."""
    node = _exact_rid_node(r, "addStageButton")
    lab = "addStageButton"
    if node is None:
        lab, node = _exact_action(
            r, ("Add event", "New event", "Add new event"))
    if node is None:
        lab, node = _fab_action(r)
        if node is not None:
            lab = f"FAB {lab}"
    if node is None:
        return False
    print("ADD EVENT TAP", tag, lab, node.get("bounds"), flush=True)
    dump(tag + "-before-add-event")
    tap_node(node)
    step("tap New event (add event)")
    time.sleep(3)
    return True


def do_task(tag, first_name, second=False):
    selected_at = []
    opened = _open_form(tag)
    # Section navigation may have enrolled directly (FAB/Next on
    # the last enrollment section -> dashboard): then there is no
    # attribute form to refill and no enroll action left to find.
    already_enrolled = _is_dashboard(opened) and \
        not _attributes_visible(opened)
    if already_enrolled:
        print("OPEN landed on dashboard (already enrolled)",
              flush=True)
    else:
        # Registration/search attribute form is open: fill
        # directly. No program-spinner tap, no search-name field
        # hunt (51738127346). Carried-over section values (4/4)
        # verify as already-correct and are not re-typed/counted.
        _fill_attributes(tag, first_name)
    searched = False
    org_done = False
    partner_probes = 0
    prev_sig = None
    fab_taps = 0
    for i in range(0 if already_enrolled else 20):
        r = dump(tag + f"-reg-scan{i}")
        r = dismiss_dialogs(r, tag)
        print("REG SCAN UI", i, texts(r), flush=True)
        print("REG SCAN CLICKABLES", i, _clickables(r), flush=True)
        if _is_enrollment_form(r) and not _attributes_visible(r) \
                and not _is_dashboard(r) and not any(
                    _label_nodes(r, lab) for lab in
                    ("First name", "Last name", "Age years",
                     "Village")):
            # Sectioned enrollment form with Attributes collapsed
            # again (51749792862 shape): navigate its sections
            # (Next/header/FAB) instead of hunting enroll labels
            # on a form whose only advance is sectionButton Next.
            landed = _navigate_enrollment_sections(tag + "-reg")
            if _is_dashboard(landed):
                break
            _fill_attributes(tag + "-reg-section", first_name)
            prev_sig = None
            partner_probes = 0
            continue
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
            landed = _open_form(tag + "-post-search")
            if _is_dashboard(landed) and \
                    not _attributes_visible(landed):
                break  # section advance enrolled directly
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
                and any(_label_nodes(r, lab) for lab in
                        ("First name", "Last name", "Age years",
                         "Village")):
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
                    landed = _open_form(tag + "-post-fab-register")
                    # Create new -> date Accept -> enrollment
                    # sections (51749792862): _open_form navigates
                    # Next/header/FAB; landing may be the expanded
                    # attributes (refill-verify) or the dashboard
                    # (already enrolled, nothing to refill).
                    if _is_dashboard(landed) and \
                            not _attributes_visible(landed):
                        enrolled = True
                    else:
                        refill = True
                    break
                if _is_enrollment_form(r) and \
                        not _attributes_visible(r):
                    landed = _navigate_enrollment_sections(
                        tag + "-post-fab-section")
                    if _is_dashboard(landed):
                        enrolled = True
                    else:
                        refill = True
                    break
                if _label_nodes(r, "First name"):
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
        if not already_enrolled:
            r = dump(tag + "-enroll-timeout")
            raise RuntimeError(
                f"enroll gate: no enroll/register/save action found "
                f"ui={texts(r)} clickables={_clickables(r)}")
    # A date/org dialog or a further enrollment section may still
    # interpose after the enroll tap: REG SCAN's Next may only have
    # advanced Enrollment data -> Attributes, in which case the
    # sectionButton here is Save/Next on the last section.
    for i in range(6):
        r = dump(tag + f"-post-enroll{i}")
        print("POST ENROLL UI", i, texts(r), flush=True)
        print("POST ENROLL CLICKABLES", i, _clickables(r),
              flush=True)
        if _is_dashboard(r):
            break
        if _confirm_date_picker(r, tag + f"-post-enroll{i}"):
            continue
        if _is_enrollment_form(r) and not _attributes_visible(r):
            landed = _navigate_enrollment_sections(
                tag + "-post-enroll-section")
            if _is_dashboard(landed):
                break
            _fill_attributes(tag + "-post-enroll-section",
                             first_name)
            continue
        if _select_org_unit(r, tag + "-post-enroll"):
            continue
        if _tap_section_button(r, tag + f"-post-enroll-next{i}",
                               "tap Next/Save (enrollment section)"):
            continue
        if accept_if_present(tag + f"-post-enroll-date{i}",
                             ["Accept", "Done", "OK", "Enroll",
                              "Register", "Save"],
                             "confirm enrollment"):
            time.sleep(2)
            continue
        if _is_enrollment_form(r) or _attributes_visible(r):
            fab_lab, fab_node = _fab_action(r)
            if fab_node is not None:
                print("POST ENROLL FAB TAP", fab_lab,
                      fab_node.get("bounds"), flush=True)
                tap_node(fab_node)
                step(f"tap enrollment FAB {fab_lab} (enroll/save)")
                time.sleep(4)
                continue
        time.sleep(2)
    wait_for([seed_mod.STAGE_NAME, "Add event", "New event"],
             tag + "-dashboard", timeout=90)
    # Add the stage event: exact Add-event label, else the stage
    # row, else the icon-only '+' FAB (texts() drops it; the
    # dashboard FAB is add-event, as searchButton was search).
    r = dump(tag + "-dashboard2")
    print("DASHBOARD UI", texts(r), flush=True)
    print("DASHBOARD CLICKABLES", _clickables(r), flush=True)
    if not _tap_add_event(r, tag + "-dashboard"):
        # No addStageButton/New-event/FAB: tap the stage row itself
        # (may expand the stage to reveal its add action), retry.
        lab, node = _exact_action(r, (seed_mod.STAGE_NAME,))
        if node is None:
            raise RuntimeError(
                f"dashboard gate: no stage/add-event/FAB "
                f"ui={texts(r)} clickables={_clickables(r)}")
        tap_node(node)
        step("tap stage")
        time.sleep(2)
        r = dump(tag + "-stage-open")
        print("STAGE UI", texts(r), flush=True)
        print("STAGE CLICKABLES", _clickables(r), flush=True)
        if not _tap_add_event(r, tag + "-stage"):
            raise RuntimeError(
                f"dashboard gate: stage tapped but no add-event/FAB "
                f"ui={texts(r)} clickables={_clickables(r)}")
    # Event-pre: date picker, org/category dialog, or sectioned
    # event form (Event data section -> DE section) may interpose
    # before the DE labels. Navigate sections to the DE form:
    # partner selector first if it lives here (never advance past
    # it unselected on the first route; second route defers and
    # the gate below surfaces if the dialog will not proceed
    # without it), then sectionButton Next, then a collapsed
    # section header, then FAB only on a dashboard-like screen
    # (add-event '+'; a FAB inside the event form is save, and
    # tapping it before DEs are filled would save an empty event).
    tapped_headers = set()
    event_scrolled = False
    menu_taps = org_taps = accept_taps = dash_taps = 0
    for i in range(14):
        r = dump(tag + f"-event-pre{i}")
        r = dismiss_dialogs(r, tag)
        print("EVENT PRE UI", i, texts(r), flush=True)
        print("EVENT PRE CLICKABLES", i, _clickables(r), flush=True)
        if _label_nodes(r, "Visit reason"):
            break
        # Add-event menu (51753110411): Schedule new / Add new /
        # Referral. 'Add new' is the immediate-event action; handle
        # it BEFORE partner/org/scroll -- a scroll swipe dismisses
        # the menu back to the dashboard, and org handling there
        # used to loop on the 'Enrolled in' summary. Menu context
        # required so a stray 'Add new' elsewhere is not tapped.
        flat = ui_text(r)
        lab, node = _exact_action(r, ("Add new",))
        if node is not None and menu_taps < 2 and \
                ("Schedule new" in flat or "Referral" in flat):
            print("EVENT MENU tap Add new", node.get("bounds"),
                  flush=True)
            dump(tag + f"-event-menu{i}")
            tap_node(node)
            step("tap Add new (event menu)")
            menu_taps += 1
            time.sleep(3)
            continue
        if _confirm_date_picker(r, tag + f"-event-pre{i}"):
            continue
        if _is_new_event_screen(r):
            # New event screen (51757790582): NEXT (action_button
            # [807,2169][1038,2295]) appears only after the
            # mandatory Implementing partner is selected; without
            # it there is no advance at all, so the second route
            # cannot defer the partner past this screen (it spun
            # here 14x, then the Visit-reason wait timed out).
            # Select it here on both routes -- second route's
            # order swap is the post-DE re-selection attempt
            # below -- then tap NEXT explicitly, never via the
            # dashboard add-event FAB fallback.
            nxt = _exact_rid_node(r, "action_button")
            if nxt is None:
                _lab, nxt = _exact_action(r, ("NEXT", "Next"))
            if nxt is not None and nxt.get("enabled") != "false":
                print("NEW EVENT tap NEXT", nxt.get("bounds"),
                      flush=True)
                dump(tag + f"-new-event-next{i}")
                tap_node(nxt)
                step("tap NEXT (new event)")
                time.sleep(3)
                continue
            if not selected_at:
                print("NEW EVENT no NEXT; mandatory partner "
                      "selection gates it (second route defers "
                      "only the re-selection)", flush=True)
                if select_partner(tag, "event"):
                    selected_at.append(
                        "event-mandatory-pre-de" if second
                        else "event")
                    continue
                raise RuntimeError(
                    f"event-pre gate: New event screen, no NEXT "
                    f"and partner selection failed "
                    f"ui={texts(r)} clickables={_clickables(r)}")
            raise RuntimeError(
                f"event-pre gate: New event screen, partner "
                f"selected {selected_at} but NEXT absent/disabled "
                f"ui={texts(r)} clickables={_clickables(r)}")
        if (seed_mod.CATEGORY_NAME in ui_text(r)
                or seed_mod.PARTNER_A in ui_text(r)):
            if second:
                print("EVENT PRE partner selector present; "
                      "second route defers re-selection until "
                      "after DEs", flush=True)
            elif "event" not in selected_at and \
                    select_partner(tag, "event"):
                selected_at.append("event")
                continue
        if org_taps < 2 and _select_org_unit(r, tag + "-event"):
            org_taps += 1
            continue
        if _section_headers(r) and not event_scrolled:
            # DE section may already be expanded below the fold;
            # scroll once before advancing, so Next is not tapped
            # on the DE section itself (which could save/complete
            # an empty event instead of revealing its fields).
            event_scrolled = True
            adb("shell", "input", "swipe", "540", "1800", "540",
                "700", "300")
            time.sleep(1.2)
            continue
        if _tap_section_button(r, tag + f"-event-next{i}",
                               "tap Next (event section)"):
            event_scrolled = False
            continue
        headers = [(name, info, n) for name, info, n
                   in _section_headers(r)
                   if name != "Enrollment data"
                   and name not in tapped_headers]
        if headers:
            tapped_headers.add(headers[-1][0])
            if _tap_section_header(
                    r, headers[-1][0], tag + f"-event-header{i}",
                    "tap event section"):
                event_scrolled = False
                continue
        # Event-creation dialog confirm (date/OU/partner dialog
        # after Add new): partner handling above already ran, so
        # Done/Create here commits the dialog into the DE form.
        # Capped: a validation-blocked dialog must gate, not loop
        # counting fake confirm steps.
        if accept_taps < 2 and accept_if_present(
                tag + f"-event-date{i}",
                ["Accept", "Done", "OK", "Create"],
                "confirm event creation"):
            accept_taps += 1
            continue
        if _is_dashboard(r) and dash_taps < 2:
            # Back on the TEI dashboard (menu dismissed / add tap
            # was a no-op): re-tap addStageButton by exact rid via
            # _tap_add_event -- _fab_action's cy>1200 window misses
            # the stage '+' at cy~1049 (51753110411).
            if _tap_add_event(r, tag + f"-event-pre-dash{i}"):
                dash_taps += 1
                continue
        if len(texts(r)) <= 6:
            # Small menu/dialog we do not recognise: scrolling
            # would dismiss it and lose the evidence (exactly how
            # the Add-new menu vanished in 51753110411). Gate with
            # the full dump instead.
            raise RuntimeError(
                f"event-pre gate: unrecognised menu/dialog "
                f"ui={texts(r)} clickables={_clickables(r)}")
        # Flat DE form below the fold, or a screen we have not
        # classified: scroll to reveal, loop re-classifies.
        adb("shell", "input", "swipe", "540", "1800", "540",
            "700", "300")
        time.sleep(1.2)
    wait_for(["Visit reason"], tag + "-event-form", timeout=60)
    if not second and "event" not in selected_at and \
            select_partner(tag, "event"):
        selected_at.append("event")
    for label, value in seed_mod.DE_VALUES.items():
        try:
            _fill_attr(label, value,
                       tag + "-de-" + label.split()[0],
                       f"type {label}")
        except RuntimeError:
            # _fill_attr already scroll-searched down and up: the
            # DE is in a later collapsed section, not merely below
            # the fold. Advance once (Next sectionButton, else
            # lowest section header) and retry; a second failure
            # gates with the section dumps in the log.
            r = dump(tag + "-de-section-" + label.split()[0])
            print("DE SECTION ADVANCE", label, texts(r),
                  _clickables(r), flush=True)
            if not _section_headers(r):
                raise
            if not _tap_section_button(
                    r, tag + "-de-next-" + label.split()[0],
                    "tap Next (event section)"):
                headers = _section_headers(r)
                if not _tap_section_header(
                        r, headers[-1][0],
                        tag + "-de-header-" + label.split()[0],
                        "tap event section"):
                    raise
            _fill_attr(label, value,
                       tag + "-de-retry-" + label.split()[0],
                       f"type {label}")
    if second:
        # Order swap within what the app allows (51757790582):
        # the mandatory partner was already selected on the New
        # event screen to reveal NEXT, so re-select Partner A
        # after the DEs -- on the DE form if a selector lives
        # there, else via the Details tab and back to Data
        # entry. Absence is logged, not gated: selected_at
        # already records the mandatory pre-DE selection.
        if select_partner(tag, "event-second-route"):
            selected_at.append("event-second-route")
        else:
            r = dump(tag + "-second-route-details-probe")
            print("SECOND ROUTE no DE-form partner selector; "
                  "Details-tab probe ui=", texts(r), flush=True)
            details = _exact_rid_node(r, "navigation_details")
            if details is not None:
                tap_node(details)
                step("tap Details tab (second route)")
                time.sleep(3)
                r = dump(tag + "-second-route-details")
                print("SECOND ROUTE DETAILS UI", texts(r),
                      _clickables(r), flush=True)
                if select_partner(tag, "event-second-route-details"):
                    selected_at.append("event-second-route-details")
                r = dump(tag + "-second-route-return-probe")
                entry = _exact_rid_node(r, "navigation_data_entry")
                if entry is not None:
                    tap_node(entry)
                    step("tap Data entry tab (second route)")
                    time.sleep(3)
                else:
                    print("SECOND ROUTE no Data entry tab; back",
                          texts(r), flush=True)
                    back()
                    time.sleep(2)
            else:
                print("SECOND ROUTE no Details tab; post-DE "
                      "re-selection unavailable", flush=True)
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
                back()  # close menu before section/FAB fallback
                time.sleep(1.5)
    if node is None:
        # Sectioned event form: Complete may live past the DE
        # section's Next, or the save/complete action is the
        # icon-only FAB checkmark. Only after the overflow search
        # above failed -- advancing/saving without completing
        # could store the AOC correctly even on the buggy build,
        # so this fallback must never pre-empt a real Complete.
        for i in range(3):
            r = dump(tag + f"-complete-section{i}")
            print("COMPLETE SECTION UI", i, texts(r),
                  _clickables(r), flush=True)
            lab, node = _exact_action(
                r, ("Complete", "Complete event", "COMPLETE"))
            if node is not None:
                break
            if _tap_section_button(
                    r, tag + f"-complete-next{i}",
                    "tap Next (event section)"):
                continue
            fab_lab, fab_node = _fab_action(r)
            if fab_node is not None:
                print("COMPLETE FAB TAP", fab_lab,
                      fab_node.get("bounds"), flush=True)
                lab, node = f"FAB {fab_lab}", fab_node
                break
            break
    if node is None:
        raise RuntimeError(f"complete gate: no Complete action "
                           f"ui={texts(r)} "
                           f"clickables={_clickables(r)}")
    tap_node(node)
    step("tap Complete" if not str(lab).startswith("FAB")
         else f"tap Complete FAB {lab}")
    time.sleep(2)
    accept_if_present(tag + "-complete-confirm",
                      ["Complete", "Yes", "OK", "Save and complete"],
                      "confirm complete")
    time.sleep(3)
    # Log UI after complete (51757790582: this dump was silent, so
    # the stacked Generate-new-event / Parity Partner Combo dialogs
    # only surfaced as SYNC NAV UI and the sync nav back()x3 spun
    # on the non-dismissible combo prompt).
    r = dump(tag + "-after-save")
    print("POST COMPLETE UI", texts(r), flush=True)
    print("POST COMPLETE CLICKABLES", _clickables(r), flush=True)
    return selected_at


def _in_app(r):
    return any((n.get("resource-id") or "").startswith("com.dhis2")
               for n in nodes(r))


def _dismiss_post_complete_dialogs(tag, info):
    """Dismiss the stacked post-complete dialogs (51757790582),
    logging UI each round; returns the first non-dialog dump.
    'Generate new event / Do you want to create another event?'
    -> Cancel (negative rid; OK would create another event).
    'Parity Partner Combo' AOC prompt (Partner A/B, clear/Cancel;
    back does NOT dismiss it) -> Cancel (cancel_button rid),
    NEVER re-selecting Partner A: that prompt is the dropped-AOC
    manifestation, and re-selecting there would mask the bug.
    Either order, capped; a dialog without Cancel gates."""
    r = None
    for i in range(6):
        r = dump(tag + f"-sync-nav{i}")
        print("SYNC NAV UI", i, texts(r), flush=True)
        print("SYNC NAV CLICKABLES", i, _clickables(r), flush=True)
        flat = ui_text(r)
        if "Generate new event" in flat or \
                "create another event" in flat:
            info["generate_dialog_seen"] = True
            node = _exact_rid_node(r, "negative") or \
                _exact_action(r, ("Cancel",))[1]
            if node is None:
                raise RuntimeError(
                    f"sync gate: Generate-new-event dialog "
                    f"without Cancel ui={texts(r)}")
            tap_node(node)
            step("tap Cancel (generate new event)")
            time.sleep(3)
            continue
        if "Parity Partner Combo" in flat and \
                _exact_rid_node(r, "cancel_button") is not None:
            info["combo_prompt_seen"] = True
            print("POST COMPLETE partner combo prompt; Cancel "
                  "without re-selecting (dropped AOC evidence)",
                  flush=True)
            tap_node(_exact_rid_node(r, "cancel_button"))
            step("tap Cancel (partner combo prompt)")
            time.sleep(3)
            continue
        return r
    raise RuntimeError(
        f"sync gate: post-complete dialogs never cleared "
        f"ui={texts(r)} clickables={_clickables(r)}")


def _sync_sheet(r):
    """The manual-send bottom sheet (51767251377): dashboard Sync
    opens it, nothing uploads until 'Send' is tapped. Identified
    by its copy, never by a bare 'Sync'/'Send' label alone."""
    flat = ui_text(r).lower()
    return ("sync needed" in flat
            or "send your changes" in flat) \
        and _exact_action(r, ("Send",))[1] is not None


def _sync_status_texts(r):
    """Sync-state lines on screen (status screen / dashboard /
    sheet), for the log + detail: Not synced, Sync needed,
    Syncing, error/rejection copy, last-sync lines."""
    keys = ("sync", "not synced", "synced", "error", "failed",
            "rejected", "attribute option combo", "send your")
    out = []
    for t in texts(r):
        s = (t[0] or t[1] or "").strip()
        if s and any(k in s.lower() for k in keys) \
                and s not in out:
            out.append(s)
    return out


def _tap_send_sheet(r, info, where):
    """Tap 'Send' on the sync-needed sheet; record the force."""
    lab, node = _exact_action(r, ("Send",))
    if node is None:
        return False
    print("SYNC SEND TAP", where, node.get("bounds"),
          "status", _sync_status_texts(r), flush=True)
    tap_node(node)
    step("confirm sync (Send)")
    info["sync_confirmed"] = True
    info.setdefault("sync_confirm_labels", []).append("Send")
    time.sleep(3)
    return True


def _poll_server(tag, first_name, seconds, info, sync_error):
    """Poll server + log UI state each round (51757790582 fixed
    poll UI was unlogged, so whether dashboard Sync opened a
    confirm, ran, or errored is unknown). Early-return RIGHT, or
    TEI-present + AOC sync-error text (rejection confirmed).
    51767251377: log sync-status text every round and force the
    upload if the Send sheet (re)appears mid-poll; print
    unfiltered server counts at the end so a filtered-readback
    miss cannot masquerade as absence."""
    after, detail = seed_mod.get_state(first_name)
    t0 = time.time()
    while time.time() - t0 < seconds:
        time.sleep(10)
        after, detail = seed_mod.get_state(first_name)
        print("POLL", tag, after, "tei", detail.get("tei_present"),
              "event", detail.get("event_present"),
              detail.get("status"), flush=True)
        if after == seed_mod.RIGHT:
            break
        r = dump(tag + "-sync-state")
        status = _sync_status_texts(r)
        info["sync_status_texts"] = status
        print("SYNC POLL UI", texts(r)[:20], flush=True)
        print("SYNC STATUS", tag, status, flush=True)
        if _sync_sheet(r):
            # Confirm was missed or the app re-asked: force data
            # sync now instead of polling an unsent TEI.
            _tap_send_sheet(r, info, "poll")
            continue
        flat = ui_text(r)
        low = flat.lower()
        if "attribute option combo" in low or \
                ("sync" in low and any(k in low for k in
                                       ("error", "failed",
                                        "rejected"))):
            sync_error = flat[:1000]
            print("SYNC ERROR TEXT", sync_error, flush=True)
            if detail.get("tei_present"):
                after, detail = seed_mod.get_state(first_name)
                break
    info["server_counts"] = seed_mod.server_counts(first_name)
    detail.update(info)
    return after, detail, sync_error


def _confirm_sync_if_asked(tag, info):
    """After a sync trigger tap, confirm the upload. Dashboard
    Sync opens the 'Sync needed ... Not now / Send' sheet
    (51767251377: never tapping Send was the whole blocker);
    other triggers may ask Sync now / Synchronize / Yes.
    Dismiss post-complete dialogs first if they reappeared; tap
    'Send' only on that sheet, other labels only on a screen
    mentioning sync. Loops in case a second confirm stacks.
    Returns True if any confirm was tapped."""
    confirmed = False
    for i in range(3):
        r = _dismiss_post_complete_dialogs(
            tag + f"-confirm{i}", info)
        status = _sync_status_texts(r)
        info["sync_status_texts"] = status
        print("SYNC CONFIRM UI", i, texts(r), _clickables(r),
              flush=True)
        print("SYNC STATUS", tag, status, flush=True)
        if _sync_sheet(r):
            if _tap_send_sheet(r, info, "confirm"):
                confirmed = True
                continue
            return confirmed
        if "sync" not in ui_text(r).lower():
            return confirmed
        lab, node = _exact_action(
            r, ("Sync now", "Synchronize", "Manual sync", "Yes"))
        if node is None:
            return confirmed
        tap_node(node)
        step(f"confirm sync ({lab})")
        info["sync_confirmed"] = True
        info.setdefault("sync_confirm_labels", []).append(lab)
        confirmed = True
        time.sleep(3)
    return confirmed


def sync_and_read(tag, first_name):
    """Trigger sync (all arms), then poll the server after each
    trigger. Buggy sync is rejected / combo prompt cancelled, so
    absence after a genuinely tapped trigger + full poll is the
    evidence; fixed presence returns early. No trigger ever
    tapped = harness gate (raise), never a null verdict.
    Triggers, in order: (a) back to TEI dashboard Sync /
    syncButton, (b) dashboard overflow Sync now, (c) home /
    settings Sync now. CI 51757790582: buggy never got past the
    combo prompt to any trigger; fixed tapped dashboard Sync
    once, poll unlogged, TEI/event still absent."""
    info = {"sync_triggered": False, "sync_triggers": [],
            "sync_confirmed": False, "sync_confirm_labels": [],
            "sync_status_texts": [], "server_counts": None,
            "combo_prompt_seen": False,
            "generate_dialog_seen": False}
    sync_error = None
    after, detail = seed_mod.get_state(first_name)
    print("PRE SYNC POLL", tag, after, detail.get("tei_present"),
          detail.get("event_present"), flush=True)
    info["server_counts"] = seed_mod.server_counts(first_name)
    if after == seed_mod.RIGHT:
        detail.update(info)
        return after, detail, sync_error

    def triggered(name, seconds):
        nonlocal after, detail, sync_error
        info["sync_triggered"] = True
        info["sync_triggers"].append(name)
        _confirm_sync_if_asked(tag + "-" + name, info)
        after, detail, sync_error = _poll_server(
            tag, first_name, seconds, info, sync_error)
        return after == seed_mod.RIGHT

    # (a) Back to the TEI dashboard and tap its Sync control
    # ('Not synced' + 'Sync' [935,364][1017,413] inside a
    # clickable container, 51757790582), or a syncButton toolbar
    # icon (search-results toolbar, 51749792862) if that is the
    # screen we land on. Dialogs dismissed before every back so
    # a back never spins on the combo prompt again.
    for i in range(5):
        r = _dismiss_post_complete_dialogs(tag + f"-dash{i}", info)
        if _sync_sheet(r):
            # Sheet already open (dashboard Sync tapped earlier /
            # re-asked): Send is the force, not another trigger.
            if triggered("dashboard-send", 120):
                return after, detail, sync_error
            break
        sync_node = _exact_rid_node(r, "syncButton") or \
            _exact_rid_node(r, "sync_button")
        if sync_node is not None:
            tap_node(sync_node)
            step("tap sync (syncButton)")
            if triggered("syncbutton", 120):
                return after, detail, sync_error
            break
        lab, node = _exact_action(r, ("Sync now", "Sync"))
        if node is not None and (_is_dashboard(r)
                                 or "Not synced" in ui_text(r)):
            print("DASHBOARD SYNC TAP", lab, node.get("bounds"),
                  flush=True)
            tap_node(node)
            step("tap sync (dashboard)")
            if triggered("dashboard", 120):
                return after, detail, sync_error
            break
        if not _in_app(r):
            print("SYNC NAV left app; no dashboard back",
                  texts(r), flush=True)
            break
        print("SYNC NAV back toward dashboard", i, texts(r)[:12],
              flush=True)
        back()
        time.sleep(2)

    # (b) Overflow (moreOptions) -> Sync now, on whatever
    # in-app screen the dashboard attempt left us.
    r = _dismiss_post_complete_dialogs(tag + "-overflow", info)
    if _sync_sheet(r):
        # 51767251377: sheet still up = upload never sent; force
        # it here instead of hunting overflow behind the sheet.
        if triggered("overflow-send", 120):
            return after, detail, sync_error
    elif _in_app(r):
        overflow = _exact_rid_node(r, "moreOptions") or \
            _exact_action(r, ("More options",))[1]
        if overflow is not None:
            tap_node(overflow)
            step("open overflow menu (sync)")
            time.sleep(2)
            r = dump(tag + "-overflow-menu")
            print("OVERFLOW MENU UI", texts(r), _clickables(r),
                  flush=True)
            lab, node = _exact_action(
                r, ("Sync now", "Synchronize", "Sync"))
            if node is not None:
                tap_node(node)
                step("tap sync (overflow)")
                if triggered("overflow", 120):
                    return after, detail, sync_error
            else:
                print("OVERFLOW no sync item; closing menu",
                      flush=True)
                back()
                time.sleep(2)
        else:
            print("OVERFLOW no moreOptions on screen", texts(r),
                  flush=True)

    # (c) Home / settings Sync now: back toward the program
    # list, open menu/Settings, tap exact Sync now /
    # Synchronize / Manual sync (a bare 'Sync' row is tapped
    # once to open its section, then Sync now hunted again).
    # Every screen logged; absence gates only if no earlier
    # trigger fired either (below).
    for i in range(6):
        r = _dismiss_post_complete_dialogs(tag + f"-home{i}", info)
        print("SETTINGS SYNC UI", i, texts(r), _clickables(r),
              flush=True)
        print("SYNC STATUS", tag, _sync_status_texts(r),
              flush=True)
        if _sync_sheet(r):
            # Never tap the sheet's 'sync' icon as a settings row
            # (51767251377 fake steps 27-31): Send forces upload.
            if triggered("settings-send", 120):
                return after, detail, sync_error
            break
        lab, node = _exact_action(
            r, ("Sync now", "Synchronize", "Manual sync"))
        if node is not None:
            tap_node(node)
            step("tap sync (settings)")
            if triggered("settings", 120):
                return after, detail, sync_error
            break
        lab, node = _exact_action(r, ("Settings",))
        if node is not None:
            tap_node(node)
            step("tap Settings (sync)")
            time.sleep(3)
            continue
        if "sync" in ui_text(r).lower() and not _is_dashboard(r) \
                and not _sync_sheet(r) \
                and "Not synced" not in ui_text(r):
            # Settings-section Sync row only: on the TEI dashboard
            # the same exact 'Sync' is trigger (a), already tried;
            # re-tapping it here would count fake steps and never
            # back out toward home/settings.
            lab, node = _exact_action(r, ("Sync",))
            if node is not None and i < 5:
                tap_node(node)
                step("tap Sync (settings section)")
                time.sleep(3)
                continue
        menu = _exact_rid_node(r, "menu")
        if menu is not None and seed_mod.PROGRAM_NAME in ui_text(r):
            tap_node(menu)
            step("open menu (settings sync)")
            time.sleep(2)
            continue
        if not _in_app(r):
            print("SETTINGS SYNC left app", texts(r), flush=True)
            break
        back()
        time.sleep(2)

    if not info["sync_triggered"]:
        r = dump(tag + "-sync-gate")
        raise RuntimeError(
            f"sync gate: no sync trigger tapped (dashboard/"
            f"overflow/settings all absent) ui={texts(r)} "
            f"clickables={_clickables(r)} info={info}")
    after, detail, sync_error = _poll_server(
        tag, first_name, 60, info, sync_error)
    print("SYNC DONE", tag, after, info, flush=True)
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
                       "sync_triggered": detail.get("sync_triggered"),
                       "sync_triggers": detail.get("sync_triggers"),
                       "sync_confirmed":
                           detail.get("sync_confirmed"),
                       "sync_confirm_labels":
                           detail.get("sync_confirm_labels"),
                       "sync_status_texts":
                           detail.get("sync_status_texts"),
                       "server_counts":
                           detail.get("server_counts"),
                       "combo_prompt_seen":
                           detail.get("combo_prompt_seen"),
                       "generate_dialog_seen":
                           detail.get("generate_dialog_seen"),
                       "aoc_selected_at": selected_at,
                       "steps": list(STEPS), "step_count": len(STEPS)}}


if __name__ == "__main__":
    run_main(arm)
