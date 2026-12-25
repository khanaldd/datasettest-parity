#!/usr/bin/env python3
"""connectyou-104 website arm (run FIRST, mode=website): NC Contacts
web create the same contact in the default address book, then judge
by CardDAV readback (prove_connectyou104.get). Expect after == right
in case.json (judged fn='Connect104': fullname creates 'Connect104',
matching DAVx5 FN from family name in the fixed app arm; app fields
remain first=Parity last=Connect104). If the website cannot
produce FN/TEL/EMAIL/ADR/NOTE, the case is killed here before any app arm is spent.

NC 26 Contacts editor (51720780516): single #contact-fullname
'Name' input (no first/last), #contact-title, #contact-org
'Company', default property sections with unlabelled value
inputs, extra properties via the 'Add more info' menu, Save
button. Every step dumps DOM/headings/inputs; MODE=explore
stops after opening the new-contact editor.
Made-up account/contact only."""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from prove_connectyou104 import (seed, get, PORT, FN,
                                 PHONE, EMAIL, ADDRESS, NOTE)
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from nc_cal_b2 import editor_dump, click_button, close_toasts
from playwright.sync_api import sync_playwright

BASE = f"http://127.0.0.1:{PORT}"


def inputs_info(pg, tag):
    """Visible inputs + editor section headings (51720780516).

    That run's editor had NO first/last-name inputs: one header
    input#contact-fullname (name=fullname, value 'Name'), plus
    #contact-title and #contact-org (placeholder 'Company'), then
    stacked property sections whose value inputs carry no
    placeholder/aria/label/id/name at all (only a type combobox
    beside them). So phone/email/note can only be told apart by
    the section heading above them -- which editor_dump never
    printed (it skips h1-h4) and dump_dom truncated away. Print
    HEADINGS on its own line and tag every input with its nearest
    heading above it in the editor pane (x>=550; the contact list
    sidebar sits left of that)."""
    info = pg.evaluate("""() => {
      const vis = e => { const r = e.getBoundingClientRect();
        return r.width > 0 && r.height > 0; };
      const headings = [...document.querySelectorAll(
          'h1,h2,h3,h4,h5,[class*="property__title"]')]
        .filter(vis)
        .map(e => { const r = e.getBoundingClientRect();
          return {t: (e.textContent || '').trim().slice(0, 60),
                  x: Math.round(r.x), y: Math.round(r.y)}; })
        .filter(h => h.t && h.x >= 550);
      const inputs = [...document.querySelectorAll(
          'input,textarea,select')]
        .map((e, i) => { const r = e.getBoundingClientRect();
          const above = headings.filter(h => h.y <= r.y + 4)
            .sort((a, b) => b.y - a.y)[0];
          // Primary: nearest ancestor holding exactly one
          // heading is the property group; geometric heading
          // above is the fallback if groups are not nested so.
          let ancTitle = '';
          for (let n = e.parentElement, d = 0; n && d < 8;
               n = n.parentElement, d++) {
            const hs = n.querySelectorAll('h1,h2,h3,h4,h5');
            if (hs.length === 1) {
              ancTitle = (hs[0].textContent || '').trim()
                .slice(0, 60);
              break;
            }
            if (hs.length > 1) break;
          }
          return {i, tag: e.tagName, type: e.type || '',
            role: e.getAttribute('role') || '',
            cls: (e.className || '').toString().slice(0, 40),
            value: e.value || '', ph: e.placeholder || '',
            aria: e.getAttribute('aria-label') || '',
            name: e.name || '', id: e.id || '',
            label: (e.labels && e.labels[0]
              ? e.labels[0].textContent.trim() : ''),
            section: r.x >= 550
              ? (ancTitle || (above ? above.t : '')) : '',
            x: Math.round(r.x), y: Math.round(r.y),
            w: Math.round(r.width), h: Math.round(r.height)}; })
        .filter(e => e.w > 0 && e.h > 0);
      return {headings, inputs};
    }""")
    print("HEADINGS", tag, json.dumps(info["headings"]), flush=True)
    print("INPUTS", tag, json.dumps(info["inputs"])[:6000],
          flush=True)
    return info["inputs"]


def _type_into(pg, loc, val, tag):
    """Real keyboard typing so Vue state updates; verify readback.
    Phone compare is digits-only (NC may reformat), email
    case-insensitive, everything else exact. Falls back to
    Playwright fill() (replaces, e.g. fullname's preset 'Name')
    if typing left a wrong value."""
    loc.scroll_into_view_if_needed(timeout=5000)
    loc.click(timeout=5000)
    pg.keyboard.press("Control+A")
    pg.keyboard.type(val, delay=25)
    pg.keyboard.press("Tab")
    pg.wait_for_timeout(700)

    def ok(got):
        if tag == "phone":
            return "".join(c for c in got if c.isdigit()) == \
                "".join(c for c in val if c.isdigit())
        if tag == "email":
            return got.strip().lower() == val.lower()
        return got.strip() == val

    got = loc.input_value(timeout=3000)
    if not ok(got):
        print("type readback mismatch", tag, repr(got),
              "want", repr(val), "-- fill() retry", flush=True)
        loc.fill(val, timeout=5000)
        pg.keyboard.press("Tab")
        pg.wait_for_timeout(700)
        got = loc.input_value(timeout=3000)
    print("filled", tag, repr(got), flush=True)
    return ok(got)


def fill_named(pg, sels, val, tag):
    """Fill a header input by exact selector (fullname/org)."""
    for sel in sels:
        loc = pg.locator(sel)
        try:
            if loc.count() and loc.first.is_visible():
                if _type_into(pg, loc.first, val, tag):
                    return True
                print("fill_named readback fail", tag, sel,
                      flush=True)
        except Exception as e:
            print("fill_named fail", tag, sel, str(e)[:200],
                  flush=True)
    return False


def _section_candidate(info, patterns):
    """First empty value input under a matching section heading.
    Excludes the type comboboxes (type=search / role=combobox /
    vs__search), the header inputs, and the sidebar search box."""
    cands = []
    for e in info:
        sec = e["section"].lower()
        if not any(p in sec for p in patterns):
            continue
        if e["tag"] not in ("INPUT", "TEXTAREA"):
            continue
        if e["type"] in ("search", "hidden", "checkbox", "radio",
                         "file", "submit", "button"):
            continue
        if e["role"] == "combobox" or "vs__search" in e["cls"]:
            continue
        if e["name"] in ("fullname", "title", "org"):
            continue
        if e["x"] < 550 or e["ph"] == "Select type":
            continue
        cands.append(e)
    cands.sort(key=lambda e: (bool(e["value"]), e["y"]))
    return cands[0] if cands else None


def add_more_info(pg, names, tag):
    """Add a property section via the editor's 'Add more info'
    menu (51720780516: that exact button, x=1224 y=204).

    NEVER click '[aria-label*=dd property]': in this UI that is
    the per-section 'Add property of this type' '+' -- the old
    code clicked the first one and added a duplicate phone row
    ('Select type' combobox), then text='Name' matched nothing
    useful. Menu entries are exact-text leaves in the editor
    pane; the menu renders last in the DOM, so take the last
    candidate (a same-named section heading would come first)."""
    # Locator click first: it scrolls into view. The button's
    # left edge was x=1224 in a 1280 viewport (51720780516), so
    # click_button's raw mouse-centre click can land off-screen.
    opened = False
    for name in ("Add more info", "Add property",
                 "Add new property"):
        try:
            pg.get_by_role("button", name=name,
                           exact=True).last.click(timeout=4000)
            print("clicked", tag + "-add-more", name, flush=True)
            opened = True
            break
        except Exception as e:
            print("add-more locator fail", name, str(e)[:160],
                  flush=True)
    if not opened:
        try:
            click_button(pg, ["Add more info", "Add property",
                              "Add new property"],
                         tag + "-add-more", min_x=550)
            opened = True
        except Exception as e:
            print("add_more_info no button", tag, str(e)[:200],
                  flush=True)
            return False
    pg.wait_for_timeout(1200)

    def menu_items(label):
        editor_dump(pg, tag + label)
        items = pg.evaluate("""() => [...document.querySelectorAll(
            '[role=menuitem],.action-item,li,button')]
          .map(e => { const r = e.getBoundingClientRect();
            return {t: (e.textContent || '').trim().slice(0, 60),
                    role: e.getAttribute('role') || '',
                    x: Math.round(r.x), y: Math.round(r.y),
                    w: Math.round(r.width)}; })
          .filter(e => e.t && e.w > 0 && e.x >= 550)""")
        print("MENU" if label == "-more-menu" else "SUBMENU",
              tag, json.dumps(items)[:3000], flush=True)
        return items

    def click_entry(name):
        cands = pg.evaluate("""([text]) => {
          return [...document.querySelectorAll('*')]
            .filter(e => e.children.length == 0 &&
              e.textContent.trim() === text)
            .map(e => { const r = e.getBoundingClientRect();
              return {x: r.x + r.width / 2, y: r.y + r.height / 2,
                      rx: r.x, w: r.width, h: r.height,
                      tag: e.tagName,
                      role: e.getAttribute('role') || ''}; })
            .filter(c => c.w > 0 && c.h > 0 && c.rx >= 550);
        }""", [name])
        print("menu cands", tag, name, cands, flush=True)
        if not cands:
            return False
        c = cands[-1]
        try:
            # .last = menu entry (rendered after any
            # same-named section heading); scrolls into view
            # if the menu extends past the viewport edge.
            pg.get_by_text(name, exact=True).last.click(
                timeout=4000)
        except Exception as e:
            print("menu locator fail", tag, name,
                  str(e)[:160], "-- mouse fallback",
                  flush=True)
            pg.mouse.click(min(c["x"], 1270), c["y"])
        pg.wait_for_timeout(1500)
        print("added property", tag, name, flush=True)
        return True

    def try_names():
        return any(click_entry(name) for name in names)

    menu_items("-more-menu")
    if try_names():
        return True
    # 51721674402: FN/org/phone/email filled, then the note gate.
    # The top-level menu is exactly Phone / Email / Address /
    # Birthday / Website / Social network / Manager / More fields
    # -- no Note/Notes. Note lives under the 'More fields'
    # submenu, so click that entry (its menuitem textContent is
    # duplicated 'More fieldsMore fields', hence the startswith
    # match on the role=menuitem element, clicked by centre
    # coordinates), dump the submenu, then retry the names.
    more = pg.evaluate("""() => [...document.querySelectorAll(
        '[role=menuitem]')]
      .filter(e => (e.textContent || '').trim()
        .startsWith('More fields'))
      .map(e => { const r = e.getBoundingClientRect();
        return {t: (e.textContent || '').trim().slice(0, 60),
                x: r.x + r.width / 2, y: r.y + r.height / 2,
                rx: r.x, w: r.width, h: r.height}; })
      .filter(c => c.w > 0 && c.h > 0 && c.rx >= 550)""")
    print("more-fields cands", tag, more, flush=True)
    if more:
        c = more[-1]
        pg.mouse.click(min(c["x"], 1270), c["y"])
        print("clicked", tag + "-more-fields", flush=True)
        pg.wait_for_timeout(1200)
        menu_items("-more-fields-submenu")
        if try_names():
            return True
        # Submenu may be hover-opened and the click toggled it
        # shut: hover the trigger and retry once, dumping again
        # so the gate log shows what the submenu actually holds.
        pg.mouse.move(min(c["x"], 1270), c["y"])
        pg.wait_for_timeout(1200)
        menu_items("-more-fields-submenu-hover")
        if try_names():
            return True
    print("add_more_info miss", tag, names, flush=True)
    pg.keyboard.press("Escape")
    pg.wait_for_timeout(700)
    return False


def fill_section(pg, patterns, val, menu_names, tag):
    """Fill the value input of a named property section, adding
    the section via 'Add more info' first if it is absent (note;
    phone/email ship as default sections). The chosen element is
    tagged in the DOM so the locator cannot drift onto a
    neighbouring row (the old nth(i) indexing counted hidden
    initial-state inputs). Raises a named gate with headings/
    inputs/editor dumps if the value cannot be set+verified."""
    for attempt in range(2):
        info = inputs_info(pg, tag if attempt == 0 else tag + "-2")
        cand = _section_candidate(info, patterns)
        if cand:
            pg.evaluate("""([i, t]) => {
              const els = [...document.querySelectorAll(
                'input,textarea,select')];
              els[i].setAttribute('data-parity-fill', t);
              els[i].scrollIntoView({block: 'center'});
            }""", [cand["i"], tag])
            loc = pg.locator(f'[data-parity-fill="{tag}"]')
            print("section candidate", tag, cand, flush=True)
            if _type_into(pg, loc.first, val, tag):
                return
            print("section fill readback fail", tag, cand,
                  flush=True)
            break
        print("section miss", tag, patterns, "attempt", attempt,
              flush=True)
        if attempt == 0 and not add_more_info(pg, menu_names, tag):
            break
    editor_dump(pg, tag + "-gate")
    raise RuntimeError(f"website gate: cannot set {tag}={val!r} "
                       f"(sections={patterns}); see HEADINGS/"
                       f"INPUTS/EDITOR dump")



def _scroll_editor_to_top(pg):
    """Scroll window + every scrollable ancestor of Save back to
    the top (51723143712: adding Notes scrolled the editor pane
    down, Save sat at centre y=-294, and click_button's raw
    mouse click at those coordinates hit nothing, so the filled
    contact was never saved and CardDAV after stayed absent).
    Also scrolls fullname to the start of its scrollport."""
    info = pg.evaluate("""() => {
      const vis = e => { const r = e.getBoundingClientRect();
        return r.width > 0 && r.height > 0; };
      const saves = [...document.querySelectorAll(
          'button,[role=button]')]
        .filter(e => (e.textContent || '').trim() === 'Save' ||
          e.getAttribute('aria-label') === 'Save')
        .filter(vis);
      const save = saves[saves.length - 1] || null;
      const scrolled = [];
      window.scrollTo(0, 0);
      if (document.documentElement)
        document.documentElement.scrollTop = 0;
      if (document.body) document.body.scrollTop = 0;
      let n = save || document.querySelector('#contact-fullname');
      for (; n; n = n.parentElement) {
        if (n.scrollTop) {
          scrolled.push({
            cls: (n.className || '').toString().slice(0, 60),
            from: Math.round(n.scrollTop)});
          n.scrollTop = 0;
        }
      }
      const full = document.querySelector('#contact-fullname');
      if (full) full.scrollIntoView({block: 'start'});
      const r = save ? save.getBoundingClientRect() : null;
      return {scrolled, scrollY: Math.round(window.scrollY),
              save: r ? {x: Math.round(r.x), y: Math.round(r.y),
                         w: Math.round(r.width),
                         h: Math.round(r.height)} : null};
    }""")
    print("scroll-editor-to-top", info, flush=True)
    pg.wait_for_timeout(700)
    return info


def _save_state(pg):
    """Toast texts + Save button state for save verification."""
    return pg.evaluate("""() => {
      const vis = e => { const r = e.getBoundingClientRect();
        const s = getComputedStyle(e);
        return r.width > 0 && r.height > 0 &&
          s.display !== 'none' && s.visibility !== 'hidden'; };
      const toasts = [...new Set(
        [...document.querySelectorAll(
          '.toastify,.toast,[class*="toast"],' +
          '[role="alert"],[role="status"]')]
        .filter(vis)
        .map(e => (e.textContent || '').trim()
          .replace(/\\s+/g, ' ').slice(0, 160))
        .filter(Boolean))];
      const saves = [...document.querySelectorAll(
          'button,[role=button]')]
        .filter(e => (e.textContent || '').trim() === 'Save' ||
          e.getAttribute('aria-label') === 'Save')
        .map(e => { const r = e.getBoundingClientRect();
          return {x: Math.round(r.x), y: Math.round(r.y),
                  w: Math.round(r.width),
                  h: Math.round(r.height),
                  disabled: !!e.disabled ||
                    e.getAttribute('aria-disabled') === 'true'}; })
        .filter(c => c.w > 0 && c.h > 0);
      return {toasts, saves};
    }""")


def _poll_carddav(pg, before_url, tag, seconds=18):
    """Poll CardDAV (definitive) while logging toast/URL/Save
    state. Returns the present after-dict or None."""
    deadline = time.time() + seconds
    seen_toast, seen_url = set(), before_url
    while True:
        state = _save_state(pg)
        for t in state["toasts"]:
            if t not in seen_toast:
                seen_toast.add(t)
                print(tag, "toast", repr(t), flush=True)
        if pg.url != seen_url:
            print(tag, "url", seen_url, "->", pg.url, flush=True)
            seen_url = pg.url
        after = get()
        print(tag, "carddav poll", after, "saves",
              state["saves"], flush=True)
        if after.get("present"):
            return after
        if time.time() >= deadline:
            return None
        pg.wait_for_timeout(3000)


def save_contact(pg):
    """Scroll to top, locator-click the exact Save button, and
    verify the save actually landed (toast/URL logged, CardDAV
    present required) with retries. 51723143712 filled every
    field incl. Notes but mouse-clicked Save at y=-294
    offscreen and assumed autosave; after stayed absent. A
    click is never trusted here without CardDAV readback, and
    an unverified save raises a named gate instead of being
    judged as the website oracle failing."""
    before_url = pg.url
    for attempt in range(3):
        tag = f"save-contact-{attempt}"
        # Before the click only: closing toasts after it could
        # dismiss the success toast before it is read.
        close_toasts(pg)
        _scroll_editor_to_top(pg)
        loc = pg.get_by_role("button", name="Save", exact=True)
        count = loc.count()
        print(tag, "save locator count", count, "state",
              _save_state(pg), "url", pg.url, flush=True)
        if not count:
            # No Save offered: autosave is possible, but only
            # CardDAV presence proves it.
            after = _poll_carddav(pg, before_url, tag)
            if after:
                print(tag, "verified saved (no Save button)",
                      after, flush=True)
                return after
            continue
        target = loc.last
        try:
            target.scroll_into_view_if_needed(timeout=5000)
        except Exception as e:
            print(tag, "scroll_into_view fail", str(e)[:200],
                  flush=True)
            _scroll_editor_to_top(pg)
        pg.wait_for_timeout(500)
        box = None
        try:
            box = target.bounding_box(timeout=3000)
        except Exception as e:
            print(tag, "bounding_box fail", str(e)[:200],
                  flush=True)
        print(tag, "save bbox", box, flush=True)
        if box and not (0 <= box["y"] < 900):
            print(tag, "save still offscreen, rescrolling",
                  flush=True)
            _scroll_editor_to_top(pg)
            try:
                target.scroll_into_view_if_needed(timeout=5000)
                box = target.bounding_box(timeout=3000)
            except Exception as e:
                print(tag, "rescroll fail", str(e)[:200],
                      flush=True)
            print(tag, "save bbox after rescroll", box,
                  flush=True)
        try:
            if not target.is_enabled(timeout=3000):
                print(tag, "save disabled; polling CardDAV "
                      "before retry", flush=True)
                after = _poll_carddav(pg, before_url, tag,
                                      seconds=9)
                if after:
                    print(tag, "verified saved (disabled Save)",
                          after, flush=True)
                    return after
                continue
        except Exception as e:
            print(tag, "is_enabled fail", str(e)[:200],
                  flush=True)
        how = None
        try:
            target.click(timeout=5000)
            how = "locator"
        except Exception as e:
            print(tag, "locator click fail", str(e)[:300],
                  flush=True)
            try:
                if box and 0 <= box["y"] < 900:
                    pg.mouse.click(box["x"] + box["width"] / 2,
                                   box["y"] + box["height"] / 2)
                    how = "mouse-bbox"
                else:
                    target.click(force=True, timeout=5000)
                    how = "locator-force"
            except Exception as e2:
                print(tag, "fallback click fail",
                      str(e2)[:300], "-- polling anyway",
                      flush=True)
                how = "click-failed"
        print(tag, "clicked Save via", how, flush=True)
        after = _poll_carddav(pg, before_url, tag)
        if after:
            print(tag, "verified saved via CardDAV", after,
                  flush=True)
            return after
        print(tag, "save unverified after click; state",
              _save_state(pg), "url", pg.url, flush=True)
    editor_dump(pg, "save-gate")
    dump_dom(pg, "save-gate")
    raise RuntimeError(
        "website gate: Save clicked (scroll-to-top + locator) "
        "but contact never appeared in CardDAV after 3 "
        "attempts; see save-contact-*/toast/url logs and "
        "save-gate dumps")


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
        # 51720780516 editor: single Name field, no first/last.
        # FN is judged as 'Connect104' (DAVx5 FN from family
        # name), so fullname creates FN (=LAST), not first+last.
        # ConnectYou v2.3/v2.4 has no organization field, so the
        # judged set is FN/TEL/EMAIL/ADR/NOTE: address/phone/email
        # are default property sections; note is added via
        # 'Add more info'. Do NOT fill #contact-org/Company.
        if not fill_named(pg, ["#contact-fullname",
                               "input[name=fullname]"],
                          FN, "fullname"):
            editor_dump(pg, "fullname-gate")
            raise RuntimeError(
                f"website gate: cannot set fullname={FN!r} "
                f"in #contact-fullname; see HEADINGS/INPUTS dump")
        fill_section(pg, ["address"], ADDRESS, ["Address"], "address")
        fill_section(pg, ["phone", "telephone"], PHONE,
                     ["Phone", "Telephone"], "phone")
        fill_section(pg, ["email", "e-mail"], EMAIL,
                     ["Email", "E-mail"], "email")
        fill_section(pg, ["note", "notes"], NOTE,
                     ["Note", "Notes"], "note")
        inputs_info(pg, "before-save")
        editor_dump(pg, "before-save")
        # 51723143712: all fields incl. Notes filled, but Save
        # was at y=-294 after the editor scrolled down and the
        # old click_button mouse click missed it offscreen;
        # autosave was assumed and CardDAV after stayed absent.
        # save_contact scrolls to top, locator-clicks Save, and
        # requires CardDAV presence (toast/URL logged) with
        # retries, gating instead of judging an unsaved contact.
        print("after save get", save_contact(pg), flush=True)
        dump_dom(pg, "after-save")
    b.close()
after = get()
for _ in range(6):
    if after.get("present"):
        break
    time.sleep(3); after = get()
print("website after", after, flush=True)
write_result(before, after)
