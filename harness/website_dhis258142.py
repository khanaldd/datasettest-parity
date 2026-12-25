#!/usr/bin/env python3
"""dhis2-58142 website arm (LOCAL PREP, NOT RUN, NOT PROVEN).

Web Capture (bundled in dhis2/core:2.40.3) same task: register +
enroll with Implementing partner = Parity Partner A, add + complete
the Parity Visit event with the same 4 data elements. Expect the
server event to carry the Partner A attribute option combo.

WEBSITE-FIRST KILL-CHECK: dispatch mode=website before any APK arm.
Tracker-program AOC support landed in web Capture 100.30+ (v40);
the bundled Capture version in 2.40.3 is unverified offline. If the
partner selector never appears, or the final server state != right,
this script writes evidence/kill-check.json and exits nonzero with
KILL-CHECK FAILED. No API-oracle substitution: an API-created event
would not prove the website can do the task. (Tracker Capture, also
bundled in 2.40 and AOC-capable, is a parent-ruling fallback only.)
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from prove_dhis258142 import seed_mod
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright

FIRST = "Paritywebsite58142"
EVID = os.environ.get("EVIDENCE_DIR", "evidence")
os.makedirs(EVID, exist_ok=True)
partner_seen = []


def kill(reason, after=None):
    out = {"case": "dhis2-58142", "kill_check": "FAILED",
           "reason": reason, "after": after,
           "partner_selector_seen_at": partner_seen}
    json.dump(out, open(f"{EVID}/kill-check.json", "w"), indent=2)
    print("KILL-CHECK FAILED", json.dumps(out), flush=True)
    raise SystemExit(1)


def click_text(pg, labels, tag, timeout=4000):
    for lab in labels:
        for sel in (f"button:has-text('{lab}')",
                    f"a:has-text('{lab}')",
                    f"[role=button]:has-text('{lab}')",
                    f"text={lab}"):
            try:
                pg.locator(sel).first.click(timeout=timeout)
                print("clicked", tag, sel, flush=True)
                pg.wait_for_timeout(2000)
                dump_dom(pg, tag)
                return True
            except Exception:
                continue
    print("click_text miss", tag, labels, flush=True)
    dump_dom(pg, tag + "-miss")
    return False


def fill_label(pg, label, value, tag):
    for sel in (f"input[placeholder*='{label}' i]",):
        try:
            pg.fill(sel, value, timeout=3000)
            print("filled", tag, sel, flush=True)
            return True
        except Exception:
            pass
    try:
        return bool(fill_by_label(pg, label.replace(" ", r"\s+"),
                                  value, tag))
    except Exception as e:
        print("fill miss", tag, label, e, flush=True)
        return False


def select_partner(pg, where):
    """Partner selector in web Capture may be a <select>, a dropdown
    button, or radio/option list. Try select-by-option, then click
    category label -> Partner A, then direct Partner A click."""
    info = dump_dom(pg, f"aoc-probe-{where}")
    body = (info.get("body") or "")
    out = select_by_option(pg, seed_mod.PARTNER_A, f"aoc-select-{where}")
    if out and out.get("chosen"):
        partner_seen.append(where)
        pg.wait_for_timeout(1500)
        dump_dom(pg, f"aoc-picked-{where}")
        return True
    if seed_mod.CATEGORY_NAME in body:
        click_text(pg, [seed_mod.CATEGORY_NAME], f"aoc-open-{where}")
        if click_text(pg, [seed_mod.PARTNER_A], f"aoc-pick-{where}"):
            partner_seen.append(where)
            return True
    if seed_mod.PARTNER_A in body:
        if click_text(pg, [seed_mod.PARTNER_A], f"aoc-direct-{where}"):
            partner_seen.append(where)
            return True
    print("partner selector absent at", where, flush=True)
    return False


before = seed_mod.seed(FIRST)
print("website before", before, flush=True)

with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1400, "height": 1000})
    pg.goto(seed_mod.BASE + "/", wait_until="networkidle", timeout=120000)
    pg.wait_for_timeout(3000)
    dump_dom(pg, "login")
    # DHIS2 2.40 login form: j_username / j_password.
    filled = False
    for user_sel, pass_sel in (("input[name=j_username]",
                                "input[name=j_password]"),
                               ("input#username", "input#password"),
                               ("input[type=text]", "input[type=password]")):
        try:
            pg.fill(user_sel, seed_mod.USER, timeout=4000)
            pg.fill(pass_sel, seed_mod.PASS, timeout=4000)
            filled = True
            break
        except Exception as e:
            print("login fill miss", user_sel, str(e)[:160], flush=True)
    if not filled:
        kill("DHIS2 login form fields not found")
    click_any(pg, ["button:has-text('Log in')", "button:has-text('Login')",
                   "input[type=submit]", "button[type=submit]"],
              "login-submit")
    pg.wait_for_timeout(5000)
    dump_dom(pg, "after-login")
    capture_url = (seed_mod.BASE + "/dhis-web-capture/index.html#/"
                   f"?orgUnitId={seed_mod.OU}&programId={seed_mod.PROGRAM}")
    pg.goto(capture_url, wait_until="networkidle", timeout=120000)
    pg.wait_for_timeout(8000)
    dump_dom(pg, "capture-home")
    # Org unit / program pickers if the deep link did not preselect.
    click_text(pg, [seed_mod.OU_NAME], "ou")
    select_by_option(pg, seed_mod.PROGRAM_NAME, "program-select")
    click_text(pg, [seed_mod.PROGRAM_NAME], "program")
    pg.wait_for_timeout(3000)
    dump_dom(pg, "capture-program")
    if MODE != "explore":
        # Search-first, then register (Capture tracker flow).
        fill_label(pg, "First name", FIRST, "search-first")
        click_text(pg, ["Search"], "search")
        pg.wait_for_timeout(3000)
        dump_dom(pg, "search-results")
        if not click_text(pg, ["Create new", "Register", "New",
                               "Add new", "Create"], "register"):
            kill("no register/create action in web Capture")
        pg.wait_for_timeout(3000)
        dump_dom(pg, "reg-form")
        select_partner(pg, "registration")
        for label, value in (("First name", FIRST),
                             ("Last name", seed_mod.LAST_NAME),
                             ("Age years", seed_mod.AGE),
                             ("Village", seed_mod.VILLAGE)):
            fill_label(pg, label, value, "attr-" + label.split()[0])
        dump_dom(pg, "reg-filled")
        if not click_text(pg, ["Save and enroll", "Enroll", "Save",
                               "Submit", "Create"], "enroll-save"):
            kill("no enrollment save action in web Capture")
        pg.wait_for_timeout(5000)
        dump_dom(pg, "dashboard")
        # Add + complete the stage event.
        if not click_text(pg, ["Add event", "New event", "Create new event",
                               seed_mod.STAGE_NAME, "Add"], "add-event"):
            kill("no add-event action on enrollment dashboard")
        pg.wait_for_timeout(3000)
        dump_dom(pg, "event-form")
        select_partner(pg, "event")
        for label, value in seed_mod.DE_VALUES.items():
            fill_label(pg, label, value, "de-" + label.split()[0])
        dump_dom(pg, "before-save")
        if not click_text(pg, ["Save and complete", "Complete and save",
                               "Complete", "Save"], "event-complete"):
            kill("no event complete/save action in web Capture")
        pg.wait_for_timeout(3000)
        dump_dom(pg, "after-save")
        click_text(pg, ["Complete", "Yes", "OK"], "complete-confirm")
        pg.wait_for_timeout(4000)
        dump_dom(pg, "after-complete")
    b.close()

after, detail = seed_mod.get_state(FIRST)
print("website after", after, "detail", detail,
      "partner_seen", partner_seen, flush=True)
write_result(before, after)
if MODE != "explore":
    if not partner_seen:
        kill("Implementing partner selector never appeared in web "
             "Capture registration or event form (bundled Capture "
             "may predate tracker AOC support 100.30)", after)
    if after != seed_mod.RIGHT:
        kill(f"web Capture final state {after} != right "
             f"{seed_mod.RIGHT} detail={detail}", after)
    print("KILL-CHECK PASSED website right", after, flush=True)
