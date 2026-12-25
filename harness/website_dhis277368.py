#!/usr/bin/env python3
"""dhis2-77368 website arm (NOT PROVEN).
RUN FIRST (mode=website) as kill-check: web Capture must block
completing the X=No event without mandatory Y, then save Y=BETA.
If web saves completed-without-Y, the oracle is dead and the case
has no valid diff on this shape - stop, do not burn app arms.
Same goal as app: X=No + T/U/V/W/A1/A2, complete; fill Y=Beta only
if blocked.

CI 51720771577 post-mortem: seed + admin OU assignment were OK
(TEI Par77368TI1 / enrollment Par77368EN1 verified), but every DOM
dump after login showed ONLY the DHIS2 header ("DHIS 2 - Capture /
Online / 1 / AA", shell buttons, inputs=[]) for ~70s of click
timeouts, ending "web gate: event form (X trigger) not reached".
Root cause: server is dhis2/core:2.42.4, and v42's Global Shell
loads each app inside an IFRAME under /apps/<appName> (the log URL
is /apps/capture#/?orgUnitId=..&programId=..). dump_dom/click_text
operated on the main frame, i.e. the shell header, so Capture
itself was never seen or clicked -- not a seed/OU/program failure
(sibling dhis2-58142 on 2.40.3 has no shell and renders in the
main frame). Fixes:
  * ?shell=false bypass (documented v42 escape hatch:
    /dhis-web-capture/?shell=false) so Capture renders top-level;
  * deep-link straight to the seeded enrollment's new-event form
    (#/enrollmentEventNew?enrollmentId&orgUnitId&programId&
    stageId&teiId, the route sibling 58142 reached by clicking),
    skipping OU/program pickers and TEI search entirely;
  * frame-aware fallback: if a shell iframe is present anyway,
    resolve the Capture frame and run every dump/click/fill in it;
  * poll for the X-trigger field (with per-frame DOM dumps and
    console/pageerror/requestfailed logging) instead of fixed
    sleeps + blind substring clicks burning 4-6s timeouts each;
  * enrollment-dashboard deep link + exact "New <stage> event"
    button as the second route if event-new does not render.
CI 51721961255: form reached (body "X trigger Yes/No, Y choice *")
but click_exact(["No"]) gated out -- Yes/No are radio labels.
select_x_no() clicks the No label/radio anchored to X trigger and
gates on No checked + Y visible/mandatory before proceeding.
Form fills use the sibling-proven mark-then-real-fill pattern
(Capture React inputs have no id/name/label association; setting
.value via JS does not update React state).
CI 51722875438: X=No verified, Y mandatory, Complete without Y
blocked ("This field is required", no event on server) -- the
kill-check half PASSED. Then Y=Beta was not pickable: clicking
input#Par77368YD1 timed out (only the first error line was logged,
hiding the intercepting/hidden element), the Y label is not an
exact clickable, no Beta option ever rendered, and there is no
native <select>. The DHIS2 UI option field is a custom select
whose text input may be readonly/hidden/covered by its wrapper.
Fix7: log the DOM around Y (input attrs/rect/computed style,
ancestors, siblings, elementsFromPoint hit stack, open-menu
options) and full click errors; open the menu via wrapper-ancestor
click, force-click, focus+ArrowDown/Space, typing "Beta" as a
filter (if editable), and DOM click, in that order; pick Beta by
role=option / exact text; gate on Y actually reading Beta before
completing again -- a click that did not throw is not a pick.
Fix8 CI 51724055076: Beta chip WAS picked on the first click but
y_is_beta vetoed it (lingering [role=option] Beta), extra Beta
clicks toggled/cleared it, typed filter text then false-verified,
Complete stayed blocked on "This field is required", nothing was
POSTed, and the program-only events readback polled 200 [] to an
all-null result. Fix: chip-based y_is_beta (typed text/menu !=
pick, lingering option != veto), menu-scoped option click, stop
on first verified pick, proven openers first (wrap2/arrow-down;
wrap3/4 demoted, focus-space dropped), Escape+blur settle polling
the required error, complete_until_saved (judge Complete by
server COMPLETED + validation lines, clear+repick+retry x3,
raise instead of all-null), tracker POST response logging, and
scoped+fallback readback in prove_dhis277368.events().
Fix9 CI 51725388624: Beta chip verified 3/3 (wrap2-click, then
focus-arrowdown x2; chips=[Beta x3], menu closed), but every
settle_y (Escape, Tab, poll) ended wrapText='' chips=[] with
'This field is required' back, so Complete never saved and
y_state stayed empty; X/T/U/V/W/A1/A2 all persisted, only Y
cleared. The menu-click chip never survived settle's keys (and
requiredError never cleared beside the chip), so it was either
Escape/Tab clearing an uncommitted react-select value or the
click never committing to form state. Fix: settle_y presses NO
keys (menu is already closed after a pick) and idle-polls with
per-poll logging so a time/rule-engine clear is distinguishable
from a key clear; pick_y_beta tries the keyboard commit first
(type Beta filter + Enter, never yet reached because menu click
chip-verified first) and only returns a pick that still reads
Beta AFTER settle, else falls through to the next opener;
Escape-reset only when no live chip; complete_until_saved
repicks before clicking Complete if Y is empty at pre-state
instead of burning an attempt on a known-empty mandatory field."""
import datetime
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))
from prove_dhis277368 import (seed, get, client, wait_event, BASE,  # noqa: E402
                              FILL, OU, PRG, STG, TEI, ENR, DE_Y)
from web_common import *  # noqa: F401,F403,E402
from playwright.sync_api import sync_playwright  # noqa: E402

before = seed()
print("website before", before, flush=True)
code, apps = client().json("GET", "/api/apps")
for a in apps if isinstance(apps, list) else []:
    if "capture" in (a.get("name") or "").lower():
        print("capture app", a.get("name"), a.get("launchUrl"),
              flush=True)

CTX = (f"enrollmentId={ENR}&orgUnitId={OU}&programId={PRG}"
       f"&teiId={TEI}")
EVENT_NEW = f"#/enrollmentEventNew?{CTX}&stageId={STG}"
DASHBOARD = f"#/enrollment?{CTX}"
HOME = f"#/?orgUnitId={OU}&programId={PRG}"
# shell=false must sit in the query string, before the hash route.
ROUTES = [
    ("event-new-shellfalse",
     f"{BASE}/dhis-web-capture/index.html?shell=false{EVENT_NEW}"),
    ("event-new-apps-shellfalse",
     f"{BASE}/apps/capture?shell=false{EVENT_NEW}"),
    ("dashboard-shellfalse",
     f"{BASE}/dhis-web-capture/index.html?shell=false{DASHBOARD}"),
    ("home-shellfalse",
     f"{BASE}/dhis-web-capture/index.html?shell=false{HOME}"),
]


def frame_body(fr):
    try:
        return fr.evaluate(
            "() => document.body ? document.body.innerText : ''") or ""
    except Exception:
        return ""


def app_frame(pg):
    """The frame actually running Capture: a child frame whose URL
    names capture, else the main frame (shell=false / pre-v42)."""
    for fr in pg.frames:
        if fr is not pg.main_frame and "capture" in (fr.url or ""):
            return fr
    for fr in pg.frames:
        if fr is not pg.main_frame and "Parity77368" in frame_body(fr):
            return fr
    return pg.main_frame


def dump_app(pg, tag):
    """DOM dump of EVERY frame (the CI dumps hid the iframe)."""
    for i, fr in enumerate(pg.frames):
        try:
            info = fr.evaluate("""() => ({
              title: document.title, url: location.href,
              buttons: [...document.querySelectorAll(
                  'button,a,[role=button]')]
                .map(e => (e.textContent || '').replace(/\\s+/g, ' ')
                     .trim().slice(0, 80)).filter(t => t).slice(0, 40),
              inputs: [...document.querySelectorAll(
                  'input,textarea,select')]
                .map(e => ({id: e.id, type: e.type || e.tagName,
                            name: e.name || '',
                            checked: e.type === 'radio'
                              || e.type === 'checkbox'
                              ? !!e.checked : undefined,
                            ph: e.placeholder || '',
                            value: (e.value || '').slice(0, 40)}))
                .slice(0, 40),
              body: document.body.innerText.slice(0, 2500)})""")
        except Exception as e:
            info = {"dom_error": str(e)[:200], "url": fr.url}
        print("DOM", tag, f"frame{i}", json.dumps(info)[:7000],
              flush=True)
    try:
        pg.screenshot(path=f"{EVID}/web-{tag}.png")
    except Exception as e:
        print("screenshot fail", tag, e, flush=True)


def wait_form(pg, tag, timeout_s=60):
    """Poll all frames for the event form; return its frame/None."""
    t0 = time.time()
    while time.time() - t0 < timeout_s:
        for fr in pg.frames:
            if "X trigger" in frame_body(fr):
                print("event form reached", tag, "frame", fr.url,
                      flush=True)
                dump_app(pg, tag + "-form")
                return fr
        pg.wait_for_timeout(2000)
    print("event form NOT reached", tag, "frames",
          [fr.url for fr in pg.frames], flush=True)
    dump_app(pg, tag + "-miss")
    return None


def click_exact(fr, labels, tag, timeout=4000):
    """Exact button/link/text clicks only. Substring clicks on
    Capture land on composite buttons/headings (sibling traps:
    "Registering unit...", stage heading) and report fake success."""
    for lab in labels:
        for desc, loc in (
                ("role=button", fr.get_by_role("button", name=lab,
                                               exact=True)),
                ("role=link", fr.get_by_role("link", name=lab,
                                             exact=True)),
                ("text", fr.get_by_text(lab, exact=True))):
            try:
                if loc.count() == 0:
                    continue
                loc.first.click(timeout=timeout)
                print("clicked", tag, desc, repr(lab), flush=True)
                fr.page.wait_for_timeout(2000)
                return lab
            except Exception as e:
                print("click fail", tag, desc, repr(lab),
                      str(e).splitlines()[0][:200], flush=True)
    print("click_exact miss", tag, labels, flush=True)
    return None


def x_no_state(fr):
    """Mark + probe the X Yes/No radios and Y's mandatory marker.

    CI 51721961255: the event form DID render ("X trigger Yes/No,
    Y choice *") but click_exact(["No"]) found no exact control --
    Yes/No are <label>s wrapping radio inputs, not buttons/links,
    and the bare text node is not reliably clickable. So anchor on
    the X-trigger label, take the smallest ancestor that contains
    Yes/No radios (association via input.labels / wrapping label /
    label[for] / aria-label / boolean value), and mark the No
    input + its label for a real Playwright click. Re-marked on
    every call: React re-renders can drop the attributes.
    Y mandatory = "Y choice *" marker (as rendered in that CI
    body) or required/aria-required on the Y input."""
    return fr.evaluate("""(deY) => {
      document.querySelectorAll(
          '[data-parity-x-no],[data-parity-x-no-label],'
          + '[data-parity-x-yes]')
        .forEach(e => { e.removeAttribute('data-parity-x-no');
                        e.removeAttribute('data-parity-x-no-label');
                        e.removeAttribute('data-parity-x-yes'); });
      const norm = s => (s || '').replace(/\\s+/g, ' ').trim();
      const labelOf = inp => (inp.labels && inp.labels[0])
        || inp.closest('label')
        || (inp.id && document.querySelector(
              'label[for="' + CSS.escape(inp.id) + '"]')) || null;
      const kindOf = inp => {
        const lab = labelOf(inp);
        const t = norm(lab ? lab.textContent : '')
          || norm(inp.getAttribute('aria-label'));
        if (t === 'No' || /^(false|no)$/i.test(inp.value || '')
            && t !== 'Yes') return 'no';
        if (t === 'Yes' || /^(true|yes)$/i.test(inp.value || '')
            && t !== 'No') return 'yes';
        return null;
      };
      const radiosIn = box => [...box.querySelectorAll(
        'input[type=radio]')].filter(r => kindOf(r));
      let pair = null;
      const xCands = [...document.querySelectorAll(
          'label,div,span,p,td,th')]
        .filter(e => norm(e.textContent)
          .startsWith('Parity77368 X trigger'))
        .sort((a, b) => a.querySelectorAll('*').length
                        - b.querySelectorAll('*').length);
      for (const cand of xCands) {
        let box = cand;
        for (let i = 0; i < 8 && box && !pair;
             i++, box = box.parentElement) {
          const rs = radiosIn(box);
          const no = rs.find(r => kindOf(r) === 'no');
          if (no) pair = {no, yes: rs.find(r => kindOf(r) === 'yes')
                                  || null, anchored: true};
        }
        if (pair) break;
      }
      if (!pair) {  // fallback only if globally unambiguous
        const nos = radiosIn(document)
          .filter(r => kindOf(r) === 'no');
        if (nos.length === 1) pair = {no: nos[0], yes: null,
                                      anchored: false};
      }
      // Y mandatory marker: label text "Parity77368 Y choice *"
      // (search the label + 2 ancestors, not the whole form, so
      // another field's * cannot fake it), or required attrs.
      const yInput = document.getElementById(deY);
      const yCands = [...document.querySelectorAll(
          'label,div,span,p,td,th')]
        .filter(e => norm(e.textContent)
          .startsWith('Parity77368 Y choice'))
        .sort((a, b) => a.querySelectorAll('*').length
                        - b.querySelectorAll('*').length);
      let yMandatory = !!(yInput && (yInput.required
        || yInput.getAttribute('aria-required') === 'true'));
      let yText = '';
      if (yCands.length) {
        let box = yCands[0];
        for (let i = 0; i < 3 && box; i++, box = box.parentElement) {
          if (/Parity77368 Y choice\\s*\\*/.test(norm(box.textContent))) {
            yMandatory = true;
            yText = norm(box.textContent).slice(0, 120);
            break;
          }
        }
        if (!yText) yText = norm(yCands[0].textContent).slice(0, 120);
      }
      const yVisible = !!((yCands.length
          && yCands[0].getClientRects().length)
        || (yInput && yInput.getClientRects().length));
      if (!pair) return {found: false, yMandatory, yVisible, yText,
                         radios: radiosIn(document).length};
      pair.no.setAttribute('data-parity-x-no', '1');
      const noLabel = labelOf(pair.no);
      if (noLabel) noLabel.setAttribute('data-parity-x-no-label', '1');
      if (pair.yes) pair.yes.setAttribute('data-parity-x-yes', '1');
      return {found: true, anchored: pair.anchored,
              noChecked: !!pair.no.checked,
              yesChecked: pair.yes ? !!pair.yes.checked : null,
              noId: pair.no.id || '', noName: pair.no.name || '',
              noValue: pair.no.value || '',
              noLabel: noLabel ? norm(noLabel.textContent) : '',
              yMandatory, yVisible, yText};
    }""", DE_Y)


def select_x_no(pg, fr):
    """Answer X=No by clicking its radio LABEL (real click, so
    React state updates), then gate on: No radio actually checked
    (Yes unchecked) AND Y still visible + mandatory ("Y choice *",
    the !X SETMANDATORYFIELD rule). Never proceed on a click that
    merely did not throw."""
    state = x_no_state(fr)
    print("x-no probe", state, flush=True)
    if not state.get("found"):
        dump_app(pg, "x-miss")
        raise RuntimeError("web gate: no X Yes/No radio pair found "
                           f"near X trigger: {state}")
    if not state.get("noChecked"):
        clicked = False
        # 1) label click (the visible control), 2) radio check
        # (force: Capture radios are often visually hidden),
        # 3) DOM label.click() as last resort. Verified after each.
        for desc, sel, act in (
                ("label", "[data-parity-x-no-label='1']", "click"),
                ("radio", "[data-parity-x-no='1']", "check"),
                ("label-dom", "[data-parity-x-no-label='1']", "dom")):
            x_no_state(fr)  # re-mark; a prior attempt may re-render
            loc = fr.locator(sel)
            try:
                if loc.count() == 0:
                    continue
                loc.first.scroll_into_view_if_needed(timeout=3000)
                if act == "click":
                    loc.first.click(timeout=4000)
                elif act == "check":
                    loc.first.check(timeout=4000, force=True)
                else:
                    loc.first.evaluate("e => e.click()")
                clicked = True
                print("x-no clicked via", desc, flush=True)
            except Exception as e:
                print("x-no click fail", desc,
                      str(e).splitlines()[0][:200], flush=True)
                continue
            pg.wait_for_timeout(1000)
            if x_no_state(fr).get("noChecked"):
                break
        if not clicked:
            dump_app(pg, "x-miss")
            raise RuntimeError("web gate: X No label/radio not "
                               "clickable")
    # Rules re-evaluate async: poll for checked + Y mandatory.
    for _ in range(15):
        state = x_no_state(fr)
        if state.get("noChecked") and state.get("yesChecked") is not True \
                and state.get("yMandatory") and state.get("yVisible"):
            print("x-no verified (No checked, Y mandatory):", state,
                  flush=True)
            return state
        pg.wait_for_timeout(1000)
    dump_app(pg, "x-unverified")
    raise RuntimeError("web gate: X=No not verified (need No radio "
                       f"checked + Y visible/mandatory): {state}")


def fill_field(fr, label, val, tag):
    """Mark the input beside the exact label, then real-fill it so
    React state updates (sibling dhis2-58142 fill_label pattern)."""
    marked = fr.evaluate("""(label) => {
      document.querySelectorAll('[data-parity-fill]')
        .forEach(e => e.removeAttribute('data-parity-fill'));
      const norm = s => (s || '').replace(/\\s+/g, ' ').trim()
        .replace(/\\s*[*:]$/, '');
      const cands = [...document.querySelectorAll(
          'label,div,span,p,td,th')]
        .filter(e => norm(e.textContent) === label)
        .sort((a, b) => a.querySelectorAll('*').length
                        - b.querySelectorAll('*').length);
      const eligible = e => e.offsetParent !== null
        && !['hidden','checkbox','radio','file','submit','button']
             .includes(e.type);
      for (const lab of cands) {
        let box = lab;
        for (let i = 0; i < 7 && box; i++, box = box.parentElement) {
          const inps = [...box.querySelectorAll('input,textarea')]
            .filter(eligible);
          if (!inps.length) continue;
          const after = inps.filter(e =>
            lab.compareDocumentPosition(e)
            & Node.DOCUMENT_POSITION_FOLLOWING);
          const el = after[0] || inps[0];
          el.setAttribute('data-parity-fill', '1');
          return {label, id: el.id, type: el.type || el.tagName,
                  value: el.value || ''};
        }
      }
      return null;
    }""", label)
    print("fill_field mark", tag, label, marked, flush=True)
    if not marked:
        raise RuntimeError(f"web field not found {label}")
    loc = fr.locator("[data-parity-fill='1']")
    loc.scroll_into_view_if_needed(timeout=3000)
    loc.fill(val, timeout=4000)
    loc.press("Tab", timeout=2000)  # blur commits/validates in Capture
    fr.page.wait_for_timeout(600)
    got = loc.input_value(timeout=2000)
    print("filled", tag, label, "readback", repr(got), flush=True)
    if got != val:
        raise RuntimeError(f"web field {label} readback {got!r} "
                           f"!= {val!r}")


def fill_date_if_empty(fr, tag):
    """Event/report date: leave a prefilled date, fill today only
    if the yyyy-mm-dd input is present and empty."""
    today = datetime.date.today().isoformat()
    marked = fr.evaluate("""() => {
      document.querySelectorAll('[data-parity-fill]')
        .forEach(e => e.removeAttribute('data-parity-fill'));
      const el = [...document.querySelectorAll('input')]
        .find(e => e.offsetParent !== null
          && /yyyy-mm-dd/i.test(e.placeholder || ''));
      if (!el) return null;
      el.setAttribute('data-parity-fill', '1');
      return {value: el.value || ''};
    }""")
    print("date probe", tag, marked, flush=True)
    if marked and not marked.get("value"):
        loc = fr.locator("[data-parity-fill='1']")
        loc.fill(today, timeout=4000)
        loc.press("Tab", timeout=2000)
        fr.page.wait_for_timeout(600)
        print("date filled", tag, today, flush=True)


def complete_attempt(pg, fr, tag):
    """Click a complete-type action (never plain Save first: that
    can save ACTIVE and exit, making the mandatory-Y kill-check
    inconclusive). Confirm any completion modal."""
    clicked = click_exact(
        fr, ["Save and complete", "Complete event",
             "Complete and save", "Complete and exit", "Complete",
             "Save and exit", "Save"], tag)
    if not clicked:
        dump_app(pg, tag + "-miss")
        raise RuntimeError(f"web gate: no complete/save action ({tag})")
    pg.wait_for_timeout(4000)
    dump_app(pg, tag + "-after")
    body = frame_body(app_frame(pg)).lower()
    if "are you sure" in body or "complete this event" in body \
            or "complete the event" in body:
        click_exact(app_frame(pg), ["Complete", "Yes", "OK",
                                    "Confirm"], tag + "-confirm")
        pg.wait_for_timeout(4000)
        dump_app(pg, tag + "-after-confirm")
    return clicked


def log_y_dom(fr, tag):
    """DOM around the Y option field (CI 51722875438: the generic
    dump showed only input#Par77368YD1 type=text value='' and the
    click error was truncated to its first line, so why the click
    timed out -- hidden input? readonly? wrapper/sticky footer
    intercepting? -- was unknowable). Log input attrs, rect,
    computed style, ancestors + siblings, the hit stack at the
    input centre, and any open-menu options. Also (re)marks the
    input and its ancestors for real Playwright clicks; React
    re-renders can drop the marks, so call before every attempt."""
    info = fr.evaluate("""(deY) => {
      document.querySelectorAll('[data-parity-y]')
        .forEach(e => e.removeAttribute('data-parity-y'));
      const norm = s => (s || '').replace(/\\s+/g, ' ').trim();
      const desc = e => {
        if (!e) return null;
        const r = e.getBoundingClientRect();
        const cs = getComputedStyle(e);
        return {tag: e.tagName, id: e.id || '',
          cls: norm(e.className && e.className.baseVal !== undefined
                    ? e.className.baseVal : e.className).slice(0, 120),
          dataTest: e.getAttribute('data-test') || '',
          role: e.getAttribute('role') || '',
          ariaExpanded: e.getAttribute('aria-expanded'),
          ariaHaspopup: e.getAttribute('aria-haspopup'),
          text: norm(e.textContent).slice(0, 120),
          rect: [r.x, r.y, r.width, r.height].map(Math.round),
          display: cs.display, visibility: cs.visibility,
          opacity: cs.opacity, pointerEvents: cs.pointerEvents,
          position: cs.position, zIndex: cs.zIndex};
      };
      const inp = document.getElementById(deY);
      const opts = [...document.querySelectorAll(
          '[role=option],[role=menuitem],[role=listbox] li,'
          + '[data-test*="option" i],[data-test*="menu" i] li')]
        .map(e => ({...desc(e),
                    ariaSelected: e.getAttribute('aria-selected')}))
        .slice(0, 20);
      const out = {found: !!inp, options: opts,
        bodyHasAlpha: /\\bAlpha\\b/.test(document.body.innerText),
        bodyHasBeta: /\\bBeta\\b/.test(document.body.innerText),
        bodyHasGamma: /\\bGamma\\b/.test(document.body.innerText)};
      if (!inp) return out;
      inp.setAttribute('data-parity-y', 'input');
      const r = inp.getBoundingClientRect();
      out.input = {...desc(inp), type: inp.type,
        value: inp.value || '', readOnly: !!inp.readOnly,
        disabled: !!inp.disabled, placeholder: inp.placeholder || '',
        ariaLabel: inp.getAttribute('aria-label'),
        ariaControls: inp.getAttribute('aria-controls'),
        ariaAutocomplete: inp.getAttribute('aria-autocomplete'),
        outer: inp.outerHTML.slice(0, 500)};
      out.ancestors = [];
      let box = inp.parentElement;
      for (let i = 1; i <= 6 && box; i++, box = box.parentElement) {
        box.setAttribute('data-parity-y', 'wrap' + i);
        out.ancestors.push({level: i, ...desc(box),
          outer: box.outerHTML.slice(0, 700)});
      }
      out.siblings = inp.parentElement
        ? [...inp.parentElement.children].map(desc) : [];
      const cx = r.x + r.width / 2, cy = r.y + r.height / 2;
      out.hitStack = (r.width && r.height)
        ? document.elementsFromPoint(cx, cy).slice(0, 8).map(desc)
        : [];
      return out;
    }""", DE_Y)
    print("Y-DOM", tag, json.dumps(info)[:9000], flush=True)
    return info


def y_state(fr):
    """Y's current reading: selected-value chip(s), input value,
    nearest wrapper text, open-menu options, required error.

    Fix8 (CI 51724055076): the first Beta click DID select Beta
    (wrapText='Beta', body 'Y choice * Beta x'), but the old
    y_is_beta rejected it because a [role=option] 'Beta' remained
    (the selected value / still-open menu), so try_pick_beta kept
    clicking every other Beta locator -- reopening the menu,
    toggling, and eventually clearing the pick (wrapText='') --
    then 'verified' via typed filter text value='Beta', which is
    not a selection at all. Complete stayed blocked on 'This
    field is required', no event was POSTed, and every readback
    poll was 200 []. So: chip = selection, typed input = filter
    text only, menu options are reported separately from chips."""
    return fr.evaluate("""(deY) => {
      const norm = s => (s || '').replace(/\\s+/g, ' ').trim();
      const inp = document.getElementById(deY);
      let wrapText = '';
      if (inp) {
        let box = inp.parentElement;
        for (let i = 0; i < 4 && box; i++, box = box.parentElement)
          if (norm(box.textContent)) {
            wrapText = norm(box.textContent).slice(0, 160);
            if (/Beta|Alpha|Gamma/.test(wrapText)) break;
          }
      }
      // Selected value chip(s) of the react-select control,
      // scoped to Y's own select container when identifiable.
      let scope = document;
      if (inp) {
        let box = inp.parentElement;
        for (let i = 0; i < 6 && box; i++, box = box.parentElement)
          if (/Select/.test(box.className || '')) scope = box;
      }
      const chips = [...scope.querySelectorAll(
          '.Select-value, .Select-multi-value,'
          + '[class*="Select-value-label"],'
          + '[class*="multi-value"]')]
        .map(e => norm(e.textContent).replace(/\\s*×\\s*$/, ''))
        .filter(t => t).slice(0, 10);
      const menuOptions = [...document.querySelectorAll(
          '.Select-menu-outer [role=option],'
          + '.Select-menu [role=option],'
          + '[class*="Select-menu"] [class*="Select-option"]')]
        .map(e => norm(e.textContent)).filter(t => t).slice(0, 20);
      return {value: inp ? inp.value || '' : null,
              readOnly: inp ? !!inp.readOnly : null,
              disabled: inp ? !!inp.disabled : null,
              wrapText, chips, menuOptions,
              options: [...document.querySelectorAll(
                  '[role=option],[role=menuitem]')]
                .map(e => norm(e.textContent)).filter(t => t)
                .slice(0, 20),
              requiredError: document.body.innerText
                .includes('This field is required')};
    }""", DE_Y)


def y_is_beta(state):
    """True only on a real selection: a Beta value chip, or the
    wrapper reading exactly Beta(+clear x) with no Alpha/Gamma
    menu open. Typed filter text (value='Beta', no chip) and an
    open Alpha/Beta menu are NOT a pick; a lingering
    [role=option] Beta beside the chip does not veto one."""
    chips = [c.strip() for c in state.get("chips") or []]
    if any(c in ("Beta", "BETA", "Beta×", "×Beta") for c in chips):
        return True
    if (state.get("value") or "").strip():
        return False  # filter text typed, nothing selected yet
    wrap = (state.get("wrapText") or "").strip()
    menu = state.get("menuOptions") or []
    return wrap in ("Beta", "Beta×", "×Beta") \
        and "Alpha" not in menu and "Gamma" not in menu


def try_pick_beta(pg, fr, tag, allow_enter=False):
    """Pick Beta from an opened menu; verify Y reads Beta after.
    allow_enter: only after typing the Beta filter, where Enter
    cannot land on Alpha."""
    pg.wait_for_timeout(1200)
    state = y_state(fr)
    print("y menu probe", tag, state, flush=True)
    if y_is_beta(state):
        return True
    if allow_enter:
        # Fix9: keyboard commit FIRST. Menu-click produced a Beta
        # chip that settle's Escape/Tab then cleared 3/3
        # (CI 51725388624) and requiredError never cleared beside
        # it -- possibly an uncommitted internal select value.
        # With the Beta filter typed the menu holds only Beta, so
        # Enter cannot land on Alpha; it is the canonical
        # react-select commit path and was never reached before
        # because menu click chip-verified first.
        for key in ("Enter", "ArrowDown", "Enter"):
            try:
                pg.keyboard.press(key)
                pg.wait_for_timeout(900)
                state = y_state(fr)
                print("y after filter key", tag, key, state,
                      flush=True)
                if y_is_beta(state):
                    return True
            except Exception as e:
                print("y filter key fail", tag, key,
                      str(e)[:500], flush=True)
    # Menu-scoped option first: a bare Beta text/role match can
    # be the already-selected chip, and clicking that reopens or
    # clears the selection (CI 51724055076 toggle loop). Return
    # on the first click that yields a Beta chip; never click a
    # second Beta locator after a verified pick.
    for desc, loc in (
            ("menu-option", fr.locator(
                ".Select-menu-outer [role='option'],"
                ".Select-menu [role='option'],"
                "[class*='Select-menu'] "
                "[class*='Select-option']").filter(
                    has_text="Beta")),
            ("role=option", fr.get_by_role("option", name="Beta",
                                           exact=True)),
            ("role=menuitem", fr.get_by_role("menuitem",
                                             name="Beta",
                                             exact=True)),
            ("text-exact", fr.get_by_text("Beta", exact=True)),
            ("option-css", fr.locator(
                "[role='option'],[role='menuitem'],"
                "[data-test*='option' i]").filter(
                    has_text="Beta"))):
        try:
            n = loc.count()
        except Exception:
            continue
        for i in range(min(n, 6)):
            try:
                if not loc.nth(i).is_visible():
                    continue
                loc.nth(i).click(timeout=4000)
                print("y Beta clicked via", tag, desc, i,
                      flush=True)
            except Exception as e:
                print("y Beta click fail", tag, desc, i,
                      str(e)[:1500], flush=True)
                continue
            pg.wait_for_timeout(1000)
            state = y_state(fr)
            print("y after Beta click", tag, state, flush=True)
            if y_is_beta(state):
                return True
    return False


def settle_y(pg, fr, tag):
    """After a Beta chip appears: press NO keys, idle-poll.

    Fix9 (CI 51725388624): settle used to press Escape then Tab;
    the verified Beta chip (menu already closed, menuOptions=[])
    was gone by the settled log 3/3, validation 'This field is
    required' back, y_state empty at every Complete. Only Y
    cleared; X/T/U/V/W/A1/A2 persisted. So no Escape (react-select
    cancel/revert on an uncommitted value) and no Tab/blur here:
    the Complete click is the natural blur+submit revalidation.
    Idle-poll ~5s logging every state, so if the pick still
    vanishes with no keys pressed the log proves a time/rule-
    engine clear instead of a key clear. requiredError may lag
    the pick until submit revalidation, so a persisting chip +
    stale error still counts as settled; a lost chip does not,
    and the caller must fall through to another opener."""
    state = y_state(fr)
    print("y settle poll", tag, 0, state, flush=True)
    for i in range(1, 7):
        if y_is_beta(state) and not state.get("requiredError"):
            break
        pg.wait_for_timeout(800)
        state = y_state(fr)
        print("y settle poll", tag, i, state, flush=True)
        if not y_is_beta(state):
            print("y settle LOST pick idle (no keys pressed)",
                  tag, state, flush=True)
            break
    print("y settled", tag, state, flush=True)
    return state


def clear_y(pg, fr):
    """Clear a Beta chip whose required error will not clear
    (form state and react-select chip disagree), so the next
    pick starts from empty instead of toggling the chip."""
    for desc, loc in (
            ("value-icon", fr.locator(
                ".Select-value-icon, .Select-clear,"
                "[class*='Select-clear']")),
            ("chip-x", fr.get_by_text("×", exact=True))):
        try:
            if loc.count() and loc.first.is_visible():
                loc.first.click(timeout=3000)
                pg.wait_for_timeout(800)
                print("y cleared via", desc, y_state(fr),
                      flush=True)
                return
        except Exception as e:
            print("y clear fail", desc, str(e)[:500], flush=True)
    print("y clear: no clear control found", y_state(fr),
          flush=True)


def pick_y_beta(pg, fr):
    """Open Y's custom option select and pick Beta, verified.

    CI 51722875438: plain click on input#Par77368YD1 timed out and
    no menu ever opened. Try, in order, re-marking + logging the
    Y DOM before each and Escape-resetting between attempts:
    wrapper-ancestor clicks (the visible DHIS2 select control is
    usually the wrapper, the input hidden/readonly inside it),
    force-click on the input, focus + ArrowDown/Space, typing
    "Beta" as a filter if the input is editable, DOM click on
    wrapper/input. Gate: Y must read Beta; otherwise raise with
    the last Y-DOM dump in the log."""
    log_y_dom(fr, "y-before-pick")
    if y_is_beta(y_state(fr)):
        print("y already Beta", flush=True)
        state = settle_y(pg, fr, "already-beta")
        if y_is_beta(state):
            return state
        print("y already-Beta chip did not persist; repicking",
              flush=True)

    def opener(desc, fn):
        log_y_dom(fr, "y-open-" + desc)
        try:
            fn()
            print("y opener done", desc, flush=True)
        except Exception as e:
            # Full error: Playwright names the intercepting element.
            print("y opener fail", desc, str(e)[:2000], flush=True)
            return False
        return try_pick_beta(pg, fr, desc,
                             allow_enter=(desc == "type-filter"))

    def click_marked(mark, force=False):
        loc = fr.locator(f"[data-parity-y='{mark}']")
        try:
            loc.first.scroll_into_view_if_needed(timeout=3000)
        except Exception as e:
            if not force:
                raise
            print("y scroll fail (force-clicking anyway)", mark,
                  str(e)[:500], flush=True)
        loc.first.click(timeout=4000, force=force)

    def type_filter():
        state = y_state(fr)
        if state.get("readOnly") or state.get("disabled"):
            raise RuntimeError(f"Y input not editable: {state}")
        loc = fr.locator("[data-parity-y='input']").first
        loc.scroll_into_view_if_needed(timeout=3000)
        loc.click(timeout=4000, force=True)
        # Clear any stale filter text (CI focus-space left ' ')
        # so the filter is exactly Beta; Enter then picks it.
        loc.fill("", timeout=3000)
        loc.press_sequentially("Beta", delay=90, timeout=5000)

    # Fix9: type-filter (Enter commit) first -- wrap2/focus-
    # arrowdown menu clicks chip-verified but the pick never
    # persisted through settle (CI 51725388624), while the
    # keyboard commit was never reached. wrap2-click and
    # focus-arrowdown remain proven menu openers
    # (CI 51724055076); wrap1 timed out on the 5px input,
    # wrap3/wrap4 clicks cleared a live pick, focus-space typed
    # a filter space -> 'No results', so those stay demoted/
    # dropped. type-filter must end in a chip via Enter or menu
    # click, never typed text alone.
    attempts = [
        ("type-filter", type_filter),
        ("wrap2-click", lambda: click_marked("wrap2")),
        ("focus-arrowdown", lambda: (
            fr.locator("[data-parity-y='input']").first.focus(
                timeout=3000),
            pg.keyboard.press("ArrowDown"))),
        ("input-force-click",
         lambda: click_marked("input", force=True)),
        ("wrap3-click", lambda: click_marked("wrap3")),
        ("wrap4-click", lambda: click_marked("wrap4")),
        ("wrap1-click", lambda: click_marked("wrap1")),
        ("wrap-dom-click", lambda: fr.evaluate(
            "() => { const w = document.querySelector("
            "\"[data-parity-y='wrap2']\")"
            " || document.querySelector("
            "\"[data-parity-y='wrap1']\"); w.click(); }")),
        ("input-dom-click", lambda: fr.evaluate(
            "id => document.getElementById(id).click()", DE_Y)),
    ]
    for desc, fn in attempts:
        if opener(desc, fn):
            print("y Beta verified via", desc, y_state(fr),
                  flush=True)
            state = settle_y(pg, fr, desc)
            if y_is_beta(state):
                print("y Beta persisted via", desc, state,
                      flush=True)
                return state
            # Chip verified then lost in key-free settle: this
            # opener's pick does not commit/persist. Do not
            # return it (CI 51725388624 returned exactly that and
            # Complete burned 3 attempts on empty Y); try the
            # next opener from the now-empty field.
            print("y Beta via", desc, "did not persist;",
                  "next opener", flush=True)
            continue
        if y_is_beta(y_state(fr)):
            print("y Beta verified (opener reported miss)", desc,
                  y_state(fr), flush=True)
            state = settle_y(pg, fr, desc + "-late")
            if y_is_beta(state):
                return state
            continue
        # Escape-reset only with no live chip to clear.
        try:
            pg.keyboard.press("Escape")
            pg.wait_for_timeout(600)
        except Exception:
            pass
    # Native <select> last resort (none seen in CI, cheap to try).
    out = select_by_option(fr, "Beta", "y-select")
    if out and out.get("chosen") and y_is_beta(y_state(fr)):
        print("y Beta verified via native select", y_state(fr),
              flush=True)
        state = settle_y(pg, fr, "native-select")
        if y_is_beta(state):
            return state
    log_y_dom(fr, "y-miss")
    dump_app(pg, "y-miss")
    raise RuntimeError("web gate: Y=Beta not pickable (see Y-DOM "
                       f"dumps); last state {y_state(fr)}")


def validation_lines(pg):
    body = frame_body(app_frame(pg))
    return [ln.strip() for ln in body.splitlines()
            if any(s in ln.lower() for s in
                   ("required", "error", "mandatory",
                    "must be", "invalid"))][:20]


def complete_until_saved(pg):
    """Complete with Y=Beta and prove it saved (Fix8).

    CI 51724055076 clicked Complete once, never checked whether
    it took, closed the browser, and polled an empty readback
    for 180s: the form was still open with 'This field is
    required' under Y, so nothing was ever POSTed. Now each
    attempt is judged by server state (COMPLETED via the scoped
    readback) plus the form's own validation lines; if Complete
    blocks again on mandatory Y, clear the chip and repick Beta
    from empty, then complete again (max 3 attempts, then raise
    with the validation + Y state + server state in the log --
    a harness gate, never a silent all-null result)."""
    last = None
    for attempt in (1, 2, 3):
        fr = app_frame(pg)
        print(f"complete2 attempt {attempt} pre-state",
              y_state(fr), "validation", validation_lines(pg),
              flush=True)
        if "X trigger" in frame_body(fr) \
                and not y_is_beta(y_state(fr)):
            # Fix9: never burn a Complete attempt on a known-
            # empty mandatory Y (CI 51725388624 clicked Complete
            # 3x with y_state empty). Repick first; pick_y_beta
            # itself now only returns a persisted Beta.
            print(f"complete2 attempt {attempt} Y empty at",
                  "pre-state; repicking before Complete",
                  flush=True)
            pick_y_beta(pg, fr)
            fr = app_frame(pg)
            print(f"complete2 attempt {attempt} post-repick",
                  y_state(fr), flush=True)
        complete_attempt(pg, fr, f"complete2-{attempt}")
        for _ in range(6):  # ~30s for the tracker POST to land
            last = get()
            print(f"complete2 attempt {attempt} server", last,
                  flush=True)
            if last["status"] == "COMPLETED":
                return last
            pg.wait_for_timeout(5000)
        body = frame_body(app_frame(pg))
        print(f"complete2 attempt {attempt} not saved; "
              "form_still_open", "X trigger" in body,
              "validation", validation_lines(pg),
              "y_state", y_state(app_frame(pg))
              if "X trigger" in body else None, flush=True)
        dump_app(pg, f"complete2-{attempt}-unsaved")
        if "X trigger" not in body:
            # Form exited but server not COMPLETED yet (async
            # save / ACTIVE): outer wait_event keeps polling.
            return last
        if attempt < 3:
            fr = app_frame(pg)
            if y_state(fr).get("requiredError"):
                clear_y(pg, fr)
            pick_y_beta(pg, app_frame(pg))
            pg.wait_for_timeout(1500)
            dump_app(pg, f"y-refilled-{attempt}")
    raise RuntimeError(
        "web gate: Complete with Y=Beta never saved after 3 "
        f"attempts; validation={validation_lines(pg)} "
        f"y_state={y_state(app_frame(pg))} server={last}")


def open_event_form(pg):
    """Routes in order; each is judged only by the X field actually
    rendering in some frame. Dashboard/home routes click through
    with exact buttons, then re-poll."""
    for name, url in ROUTES:
        print("route", name, url, flush=True)
        try:
            pg.goto(url, wait_until="domcontentloaded",
                    timeout=120000)
        except Exception as e:
            print("goto fail", name, str(e).splitlines()[0][:200],
                  flush=True)
            continue
        fr = wait_form(pg, name, timeout_s=45)
        if fr is not None:
            return fr
        fr = app_frame(pg)
        if name.startswith("dashboard"):
            # Sibling-proven dashboard buttons; stage name alone is
            # a heading there, never click it as the action.
            if click_exact(fr, ["New ParityStage77368 event",
                                "New Event", "Add event",
                                "New event", "Create new event"],
                           "dashboard-add-event"):
                fr2 = wait_form(pg, name + "-add", timeout_s=45)
                if fr2 is not None:
                    return fr2
                # Stage picker may intervene after "New Event".
                if click_exact(app_frame(pg),
                               ["ParityStage77368"],
                               "dashboard-stage-pick"):
                    fr2 = wait_form(pg, name + "-stage",
                                    timeout_s=45)
                    if fr2 is not None:
                        return fr2
        elif name.startswith("home"):
            # Last resort: TEI search on the working list. Exact
            # clicks only; Escape-close anything unresolved so a
            # popover cannot intercept later clicks.
            if click_exact(fr, ["Parity Person 77368"], "home-tei"):
                fr2 = wait_form(pg, name + "-tei", timeout_s=20)
                if fr2 is not None:
                    return fr2
                fr = app_frame(pg)
                if click_exact(fr, ["New ParityStage77368 event",
                                    "New Event", "Add event"],
                               "home-add-event"):
                    fr2 = wait_form(pg, name + "-add",
                                    timeout_s=45)
                    if fr2 is not None:
                        return fr2
    return None


with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1400, "height": 1000})
    # The blank-shell CI log had no browser diagnostics at all.
    pg.on("console", lambda m: print("console", m.type,
                                     m.text[:300], flush=True))
    pg.on("pageerror", lambda e: print("pageerror", str(e)[:300],
                                        flush=True))
    pg.on("requestfailed",
          lambda r: print("requestfailed", r.url[:200],
                          r.failure, flush=True))

    def _tracker_response(r):
        # Fix8: prove whether Complete actually POSTed the event
        # (CI 51724055076 had no network log, so 'events []' could
        # not be split into never-saved vs readback-filtered).
        try:
            if "/api/tracker" in r.url and r.request.method != "GET":
                print("tracker POST", r.request.method,
                      r.url[:200], r.status,
                      r.text()[:1500], flush=True)
        except Exception as e:
            print("tracker response log fail", str(e)[:200],
                  flush=True)
    pg.on("response", _tracker_response)
    pg.goto(BASE + "/", wait_until="domcontentloaded", timeout=120000)
    pg.wait_for_timeout(3000)
    dump_dom(pg, "login")
    fill_any(pg, ["#j_username", "input[name=j_username]",
                  "input[name=username]", "#username",
                  "input[type=text]"],
             "admin", "web-user")
    fill_any(pg, ["#j_password", "input[name=j_password]",
                  "#password", "input[type=password]"],
             "district", "web-pass")
    click_any(pg, ["#submit", "button:has-text('Log in')",
                   "button:has-text('Login')",
                   "button:has-text('Sign in')",
                   "input[type=submit]", "button[type=submit]"],
              "web-login-submit")
    pg.wait_for_timeout(5000)
    dump_app(pg, "after-login")
    fr = open_event_form(pg)
    if fr is None:
        raise RuntimeError(
            "web gate: event form (X trigger) not reached via "
            "shell=false event-new/dashboard/home routes; see "
            "per-frame DOM dumps + console log")
    if MODE != "explore":
        fill_date_if_empty(fr, "event-date")
        # X = No: Yes/No are radio labels, not buttons (CI
        # 51721961255: form reached, "no exact No control").
        # Click the No label/radio anchored to X trigger, gate on
        # No checked + Y mandatory ("Y choice *").
        select_x_no(pg, fr)
        pg.wait_for_timeout(2000)
        dump_app(pg, "x-answered")
        for _k, lab, val in FILL:
            fill_field(fr, lab, val, lab)
        dump_app(pg, "before-complete")
        # Complete attempt WITHOUT Y: web must block (kill-check).
        complete_attempt(pg, fr, "complete")
        mid = get()
        print("website after attempt without Y (must NOT be "
              "COMPLETED with y=null):", mid, flush=True)
        json.dump({"mid": mid},
                  open(f"{EVID}/website-mid.json", "w"), indent=2)
        if mid["status"] == "COMPLETED" and mid["y"] is None:
            raise RuntimeError("WEBSITE KILL-CHECK FAILED: web Capture "
                               "saved completed without mandatory Y; "
                               "no valid oracle on this shape")
        fr = app_frame(pg)
        if "X trigger" not in frame_body(fr):
            # Form exited without completing (e.g. saved ACTIVE):
            # reopen via the dashboard route before filling Y.
            print("form exited uncompleted; reopening", flush=True)
            fr = open_event_form(pg)
            if fr is None:
                raise RuntimeError("web gate: could not reopen event "
                                   "form after complete attempt")
        # Blocked as expected: fill Y=Beta, complete again.
        # CI 51722875438: plain click on input#DE_Y timed out, no
        # Beta option ever rendered. pick_y_beta logs the DOM
        # around Y, opens the custom select via wrapper/force/
        # focus-keyboard/filter-type/DOM-click, picks Beta, and
        # gates on Y actually reading Beta before completing.
        fr = app_frame(pg)
        pick_y_beta(pg, fr)
        pg.wait_for_timeout(2000)
        dump_app(pg, "y-filled")
        # Fix8: judge Complete by server COMPLETED + validation
        # lines, clear+repick+retry if mandatory-Y still blocks;
        # never close the browser on an unsaved form and poll an
        # empty readback (CI 51724055076).
        complete_until_saved(pg)
    b.close()

after = wait_event("website", timeout=180) if MODE != "explore" else get()
write_result(before, after)
