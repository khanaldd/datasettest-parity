#!/usr/bin/env python3
"""connectyou-104 website arm (run FIRST, mode=website): NC Contacts
web create the same contact in the default address book, then judge
by CardDAV readback (prove_connectyou104.get). Expect after == right
in case.json. If the website cannot produce FN/TEL/EMAIL/ORG/NOTE,
the case is killed here before any app arm is spent.

NC 26 Contacts UI strings are explore-lock candidates: every step
dumps DOM; MODE=explore stops after opening the new-contact editor.
Made-up account/contact only."""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from prove_connectyou104 import (seed, get, PORT, FIRST, LAST, FN,
                                 PHONE, EMAIL, ORG, NOTE)
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from nc_cal_b2 import close_wizard, editor_dump, click_button, close_toasts
from playwright.sync_api import sync_playwright

BASE = f"http://127.0.0.1:{PORT}"


def inputs_info(pg, tag):
    info = pg.evaluate("""() => [...document.querySelectorAll(
        'input,textarea,select')]
      .map((e,i)=>{const r=e.getBoundingClientRect();
        return {i, tag:e.tagName, type:e.type||'', value:e.value||'',
          ph:e.placeholder||'', aria:e.getAttribute('aria-label')||'',
          name:e.name||'', id:e.id||'',
          label:(e.labels&&e.labels[0]?e.labels[0].textContent.trim():''),
          x:Math.round(r.x), y:Math.round(r.y),
          w:Math.round(r.width), h:Math.round(r.height)};})
      .filter(e=>e.w>0 && e.h>0)""")
    print("INPUTS", tag, json.dumps(info)[:4000], flush=True)
    return info


def fill_matching(pg, patterns, val, tag):
    """Fill first visible input whose placeholder/aria/label/id/name
    matches any pattern; real keyboard typing so Vue state updates."""
    info = inputs_info(pg, tag)
    for pat in patterns:
        for e in info:
            hay = " ".join([e["ph"], e["aria"], e["label"], e["id"],
                            e["name"]]).lower()
            if pat in hay and e["tag"] in ("INPUT", "TEXTAREA"):
                loc = pg.locator("input, textarea").nth(e["i"])
                loc.click(timeout=5000)
                pg.keyboard.press("Control+A")
                pg.keyboard.type(val, delay=30)
                pg.keyboard.press("Tab")
                pg.wait_for_timeout(800)
                print("filled", tag, pat, e, flush=True)
                return True
    print("fill miss", tag, patterns, flush=True)
    return False


def add_property(pg, names, tag):
    """NC Contacts: extra fields hide behind an 'Add property'-style
    selector. Try clicking it, then the named property entry."""
    clicked = try_click(pg, [
        "button:has-text('Add property')",
        "button:has-text('Add new property')",
        "[aria-label*='dd property']",
        "button:has-text('Add field')",
        "select[aria-label*='roperty']",
    ], tag + "-add-prop")
    pg.wait_for_timeout(1200); editor_dump(pg, tag + "-prop-menu")
    for name in names:
        if try_click(pg, [f"text='{name}'",
                          f"[role=option]:has-text('{name}')",
                          f"li:has-text('{name}')",
                          f"button:has-text('{name}')"],
                     tag + "-prop-" + name.lower()):
            pg.wait_for_timeout(1200)
            return True
    print("add_property miss", tag, names, "clicked", clicked,
          flush=True)
    return False


def ensure_field(pg, patterns, val, prop_names, tag):
    if fill_matching(pg, patterns, val, tag):
        return
    if add_property(pg, prop_names, tag) and \
            fill_matching(pg, patterns, val, tag + "-2"):
        return
    editor_dump(pg, tag + "-gate")
    raise RuntimeError(f"website gate: cannot set {tag}={val!r} "
                       f"(patterns={patterns}); see DOM dump")


NEW_CONTACT_SELS = ["button:has-text('New contact')",
                    "[aria-label='New contact']",
                    "[aria-label*='ew contact']",
                    "button:has-text('Create contact')",
                    "button:has-text('Create new contact')",
                    "a:has-text('New contact')",
                    "text='New contact'"]


def open_contacts(pg):
    """Load /apps/contacts/ and wait for the New-contact control.

    51715853152: contacts app was not installed, so this URL served
    NC 'Page not found' (buttons only Back to Nextcloud/Nextcloud)
    and click_any burned 4x5s timeouts before dying unnamed. Wait
    for the control, reload a few times (first load after a fresh
    app install can lag), then raise a named gate with DOM dumps."""
    for attempt in range(3):
        pg.goto(BASE + "/apps/contacts/", wait_until="networkidle",
                timeout=90000)
        # Poll each selector separately, never as one joined
        # wait_for_selector union: 51717238489 the Contacts UI
        # actually loaded (title 'Contacts - Nextcloud', url
        # /apps/contacts/All%20contacts) but the joined selector
        # threw 'Unexpected token "=" while parsing css selector'
        # (mixed :has-text / [aria-label*=... i] / text= engines)
        # on all 3 loads and the gate raised anyway.
        deadline = time.time() + 30
        found = None
        while time.time() < deadline and not found:
            for sel in NEW_CONTACT_SELS:
                try:
                    if pg.locator(sel).first.is_visible():
                        found = sel
                        break
                except Exception as e:
                    print("contacts selector error", sel,
                          str(e)[:160], flush=True)
            if not found:
                pg.wait_for_timeout(1000)
        if found:
            print("contacts loaded attempt", attempt, pg.url,
                  "via", found, flush=True)
            return
        info = dump_dom(pg, f"contacts-load{attempt}")
        body = info.get("body") or "" if isinstance(info, dict) \
            else ""
        print("contacts load miss", attempt,
              "page_not_found=", "Page not found" in body,
              flush=True)
        pg.wait_for_timeout(3000)
    raise RuntimeError(
        "website gate: NC Contacts UI did not load (no New contact "
        "control after 3 loads; 'Page not found' = contacts app not "
        "installed/enabled, see seed enable_app/occ log)")


# require_contacts: fail at seed, not on a 404 page, if the
# Contacts app cannot be installed/enabled (51715853152).
before = seed(require_contacts=True)
print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/login", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); login_generic(pg, USER, PASS, "web-login")
    open_contacts(pg)
    dump_dom(pg, "contacts")
    close_wizard(pg)
    dump_dom(pg, "contacts2")
    close_toasts(pg)
    click_any(pg, NEW_CONTACT_SELS, "new-contact")
    pg.wait_for_timeout(3000); editor_dump(pg, "contact-form")
    inputs_info(pg, "contact-form")
    if MODE != "explore":
        ensure_field(pg, ["first name", "firstname", "given"],
                     FIRST, ["Name"], "first-name")
        ensure_field(pg, ["last name", "lastname", "surname", "family"],
                     LAST, ["Name"], "last-name")
        ensure_field(pg, ["phone", "telephone", "mobile", "tel"],
                     PHONE, ["Phone", "Telephone"], "phone")
        ensure_field(pg, ["email", "e-mail"],
                     EMAIL, ["Email", "E-mail"], "email")
        ensure_field(pg, ["organization", "organisation", "company",
                          "org"],
                     ORG, ["Organization", "Organisation", "Company"],
                     "org")
        ensure_field(pg, ["note", "notes"],
                     NOTE, ["Note", "Notes"], "note")
        editor_dump(pg, "before-save")
        # NC Contacts may autosave on blur; click Save if offered.
        try:
            click_button(pg, ["Save", "Create", "Done"], "save-contact",
                         min_x=0)
        except Exception as e:
            print("no Save button (autosave assumed)", e, flush=True)
        pg.wait_for_timeout(4000); dump_dom(pg, "after-save")
        print("after save get", get(), flush=True)
    b.close()
after = get()
for _ in range(6):
    if after.get("present"):
        break
    time.sleep(3); after = get()
print("website after", after, flush=True)
write_result(before, after)
