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


def login(tag):
    r = dump(tag + "-login0")
    print("LOGIN UI", texts(r), flush=True)
    r = dismiss_dialogs(r, tag)
    set_field(["server", "url", "host"],
              ["Server URL", "Server", "URL"], seed_mod.APP_URL,
              tag + "-server")
    step("type server URL")
    set_field(["username", "user"], ["Username", "User name"],
              seed_mod.USER, tag + "-user")
    step("type username")
    set_field(["password"], ["Password"], seed_mod.PASS, tag + "-pass")
    step("type password")
    hide_kb()
    dump(tag + "-login-filled")
    tap_any(["login", "log_in", "signin"],
            ["Log in", "Login", "Sign in"], tag + "-submit")
    step("tap Log in")
    # First login downloads metadata; program card is the ready gate.
    wait_for([seed_mod.PROGRAM_NAME], tag + "-home", timeout=300)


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
