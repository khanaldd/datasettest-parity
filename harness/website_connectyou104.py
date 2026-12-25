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
from nc_cal_b2 import editor_dump, click_button, close_toasts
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


def _wizard_modal_state(pg):
    """Visible first-run-wizard controls, by exact aria-label.

    51719696117: Contacts loaded and the exact 'New contact' button
    existed, but every click_any selector timed out. The DOM dumps
    show why: the firstrunwizard modal was up over Contacts with
    buttons aria-label 'Previous' / 'Close modal' / 'Next'.
    nc_cal_b2.close_wizard missed it -- it only looks for
    aria-label='Close' and the slide text 'A collaboration
    platform|Introducing the new', neither of which this NC 26
    wizard exposes -- so it printed 'wizard present 0 False' and
    returned with the modal still intercepting clicks."""
    return pg.evaluate("""() => {
      const vis = e => { const r = e.getBoundingClientRect();
        const s = getComputedStyle(e);
        return r.width > 0 && r.height > 0 &&
          s.display !== 'none' && s.visibility !== 'hidden'; };
      const btns = [...document.querySelectorAll('button')]
        .map((b, i) => { const r = b.getBoundingClientRect();
          return {i, aria: b.getAttribute('aria-label') || '',
            t: (b.textContent || '').trim().slice(0, 40),
            x: r.x + r.width / 2, y: r.y + r.height / 2,
            w: r.width, h: r.height, vis: vis(b),
            cls: (b.className || '').toString().slice(0, 80)}; })
        .filter(b => b.vis);
      const closeModal = btns.filter(b => b.aria === 'Close modal');
      const close = btns.filter(b => b.aria === 'Close');
      const next = btns.filter(b => b.aria === 'Next');
      const prev = btns.filter(b => b.aria === 'Previous');
      // A lone aria 'Close' may be a toast (close_toasts' job);
      // it is the wizard only alongside Next/Previous. A visible
      // 'Close modal' before New contact is a blocking modal
      // either way.
      const present = closeModal.length > 0 ||
        (close.length > 0 && (next.length > 0 || prev.length > 0));
      return {present, closeModal, close, next, prev};
    }""")


def dismiss_wizard_modal(pg, tag="wizard-modal", wait_s=6):
    """Close the first-run wizard/modal and verify it is gone.

    Polls briefly first (the wizard renders delayed), then tries,
    in order: real mouse click on the visible Close-modal button,
    Playwright force-click on that exact button, Escape, JS
    el.click(), and finally removing the modal overlay ancestor
    (same last resort as nc_cal_b2.close_wizard). Raises a named
    gate instead of letting click_any burn 7x5s timeouts against
    an intercepting overlay."""
    state = _wizard_modal_state(pg)
    deadline = time.time() + wait_s
    while not state["present"] and time.time() < deadline:
        pg.wait_for_timeout(500)
        state = _wizard_modal_state(pg)
    if not state["present"]:
        print(tag, "no wizard/modal present", flush=True)
        return True
    for attempt in range(4):
        state = _wizard_modal_state(pg)
        print(tag, "attempt", attempt, state, flush=True)
        if not state["present"]:
            print(tag, "dismissed", flush=True)
            return True
        # Wizard is appended last in the DOM (51719696117 dumps);
        # its close control is the last visible candidate.
        target = (state["closeModal"] or state["close"])[-1]
        try:
            pg.mouse.click(target["x"], target["y"])
            print(tag, "mouse-clicked close", target, flush=True)
        except Exception as e:
            print(tag, "mouse click fail", str(e)[:160], flush=True)
        pg.wait_for_timeout(1200)
        if not _wizard_modal_state(pg)["present"]:
            print(tag, "dismissed via mouse click", flush=True)
            return True
        try:
            # target['i'] indexes all <button>s, as does nth().
            pg.locator("button").nth(target["i"]).click(
                force=True, timeout=3000)
            print(tag, "force-clicked close", target, flush=True)
        except Exception as e:
            print(tag, "force click fail", str(e)[:160], flush=True)
        pg.wait_for_timeout(1200)
        if not _wizard_modal_state(pg)["present"]:
            print(tag, "dismissed via force click", flush=True)
            return True
        pg.keyboard.press("Escape")
        pg.wait_for_timeout(1000)
        if not _wizard_modal_state(pg)["present"]:
            print(tag, "dismissed via Escape", flush=True)
            return True
        removed = pg.evaluate("""() => {
          const vis = e => { const r = e.getBoundingClientRect();
            return r.width > 0 && r.height > 0; };
          const btns = [...document.querySelectorAll('button')]
            .filter(vis);
          const hasNext = btns.some(
            b => b.getAttribute('aria-label') === 'Next');
          const closes = btns.filter(b => {
            const a = b.getAttribute('aria-label') || '';
            return a === 'Close modal' || (a === 'Close' && hasNext);
          });
          if (!closes.length) return 'no-close-button';
          const btn = closes[closes.length - 1];
          btn.click();
          if (!vis(btn)) return 'js-click';
          let n = btn, top = null;
          for (let d = 0; d < 15 && n; d++, n = n.parentElement) {
            if (/modal/i.test((n.className || '').toString()) ||
                n.getAttribute('role') === 'dialog') top = n;
          }
          if (top) { top.remove(); return 'overlay-removed'; }
          return 'js-click-only';
        }""")
        print(tag, "JS fallback", removed, flush=True)
        pg.wait_for_timeout(1000)
    state = _wizard_modal_state(pg)
    if not state["present"]:
        print(tag, "dismissed", flush=True)
        return True
    dump_dom(pg, tag + "-stuck")
    raise RuntimeError(
        f"website gate: wizard/modal still present before "
        f"New contact after close attempts: {state}")


def click_new_contact(pg):
    """Dismiss wizard/modal, then click the exact New-contact
    button (role + exact name, never a substring selector that
    can resolve to the inner span). Fallbacks, re-dismissing
    between tries in case the wizard rendered late: exact click
    again, exact force-click, JS click on the exact-text button.
    Raises a named gate with a DOM dump if all fail."""
    dismiss_wizard_modal(pg)
    close_toasts(pg)
    btn = pg.get_by_role("button", name="New contact", exact=True)
    for how in ("click", "click-after-redismiss", "force"):
        if how == "click-after-redismiss":
            dismiss_wizard_modal(pg, tag="wizard-modal-retry",
                                 wait_s=2)
            close_toasts(pg)
        try:
            if how == "force":
                btn.first.click(force=True, timeout=5000)
            else:
                btn.first.click(timeout=5000)
            print("clicked new-contact exact button via", how,
                  flush=True)
            pg.wait_for_timeout(1200)
            return how
        except Exception as e:
            print("new-contact", how, "fail", str(e)[:300],
                  flush=True)
    info = pg.evaluate("""() => {
      const btns = [...document.querySelectorAll('button')]
        .filter(b => (b.textContent || '').trim() === 'New contact')
        .map(b => { const r = b.getBoundingClientRect();
          return {b, x: r.x, y: r.y, w: r.width, h: r.height,
            cls: (b.className || '').toString().slice(0, 80)}; })
        .filter(c => c.w > 0 && c.h > 0);
      if (!btns.length) return null;
      const c = btns[btns.length - 1];
      c.b.scrollIntoView({block: 'center'});
      c.b.click();
      return {x: c.x, y: c.y, w: c.w, h: c.h, cls: c.cls,
              count: btns.length};
    }""")
    print("new-contact JS exact-button click", info, flush=True)
    if info:
        pg.wait_for_timeout(1200)
        return "js-click"
    dump_dom(pg, "new-contact-stuck")
    raise RuntimeError(
        "website gate: exact 'New contact' button not clickable "
        "after wizard/modal dismissal, exact click, force click "
        "and JS click (see DOM dump)")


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
    # 51719696117: close_wizard missed the Close-modal/Next
    # wizard and click_any timed out on every selector against
    # the intercepting modal. click_new_contact dismisses the
    # wizard/modal first (verified gone), then exact-button
    # click with force/JS fallbacks.
    click_new_contact(pg)
    dump_dom(pg, "contacts2")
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
