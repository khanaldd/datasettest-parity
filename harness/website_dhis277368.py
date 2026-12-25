#!/usr/bin/env python3
"""dhis2-77368 website arm (NOT PROVEN).
RUN FIRST (mode=website) as kill-check: web Capture must block
completing the X=No event without mandatory Y, then save Y=ALPHA.
If web saves completed-without-Y, the oracle is dead and the case
has no valid diff on this shape - stop, do not burn app arms.
Same goal as app: X=No + T/U/V/W/A1/A2, complete; fill Y=Alpha only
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
y_is_alpha vetoed it (lingering [role=option] Beta), extra Beta
clicks toggled/cleared it, typed filter text then false-verified,
Complete stayed blocked on "This field is required", nothing was
POSTed, and the program-only events readback polled 200 [] to an
all-null result. Fix: chip-based y_is_alpha (typed text/menu !=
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
from a key clear; pick_y_alpha tries the keyboard commit first
(type Beta filter + Enter, never yet reached because menu click
chip-verified first) and only returns a pick that still reads
Beta AFTER settle, else falls through to the next opener;
Escape-reset only when no live chip; complete_until_saved
repicks before clicking Complete if Y is empty at pre-state
instead of burning an attempt on a known-empty mandatory field.
Fix10 CI 51726750993: type-filter false-verified 3/3 -- state
value='Beta' chips=['Beta'] menuOptions=['Beta']
requiredError=True persisted through every settle poll, then
the Complete click cleared Y to empty and validation stayed
'This field is required'. Typed filter text was never committed:
try_pick_alpha returned at its first probe because y_is_alpha's
chip branch ran before its filter-text veto, and the 'chip' was
[class*="multi-value"] matching .Select-multi-value-wrapper,
whose autosize sizer div holds the typed 'Beta'. So no option
click / Enter ever happened, settle accepted chip+stale error,
and Complete's blur discarded the uncommitted filter. Fix:
chips = .Select-value-label only (wrapper/sizer excluded,
wrapText likewise), non-empty input value vetoes y_is_alpha
first, commit = click the filtered Beta menu option first
(Enter / ArrowDown+Enter / Tab only as fallbacks), then blur
outside the select (Tab, click 'Basic info' / T-note label,
refocus+Tab; never Escape, which clears a clearable
react-select), and a pick counts only when value='' + real
Beta chip + menu closed + requiredError cleared -- verified
in try_pick_alpha/settle_y and again at complete_until_saved
pre-state, which must not click Complete while requiredError
is still True or the filter text is still uncommitted.
Fix11 CI 51728209713: the commit click worked 6/6 -- every
opener (type-filter, wrap2/3/4, focus-ArrowDown-open,
input-force-click) mouse-clicked the Beta menu option and got
the same state: real Beta chip, value='', menu closed, but
requiredError=True through Tab + click-Basic-info/T-label +
refocus blur polls, so each chip was cleared and the identical
mouse-click selection retried via another opener. The opener
was never the variable; the SELECTION method was never varied
(focus-arrowdown only opened, then mouse-clicked; the
mousedown/mouseup/click dispatch fallback was never reached
because loc.click() always chipped), the open-menu option DOM
was never logged (every Y-DOM dump is pre-open, options=[]),
and Complete was never clicked with a clean chip present
(the required error only appeared after the first Complete,
so it may be a submit-time snapshot that only a Complete
revalidation clears). Fix: vary selection, not opener, in
order -- (1) keyboard: focus, ArrowDown until the focused
option reads Beta, Enter; (2) real coordinate mouse
move/down/up on the Beta option rect centre; (3) mousedown-
only dispatch on the exact Beta option (react-select v1
commits on option mousedown; the trailing mouseup/click of
loc.click() lands on the closed control and is the suspect
for an onBlur/onChange undo) -- logging the open-menu option
DOM before each, each still gated on requiredError clearing.
Last resort only: a clean chip (Beta chip, value='', menu
closed) with requiredError still up is returned to
complete_until_saved for ONE server-judged Complete test
instead of being cleared; if Complete blocks again with the
chip present that is logged as form-state-empty evidence,
never as a save.
Fix12 CI 51729622321: that Complete test DID block (server
all-null, form still open), and the DOM body text settles
whose error it is: exactly ONE 'This field is required' in
y-filled / complete2-1-after / complete2-1-unsaved, sitting
'Y choice * > Beta > x > This field is required > T note'.
The only mandatory fields are Report date * (input value
2026-12-25), Organisation unit * (ParityOrg77368) and Y
choice * -- so the error is Y's, not date/org/other, and
the old global requiredError (body.innerText.includes) was
a true positive here, not a false one. But the keyboard
selection -- the one commit path never actually exercised
-- silently never pressed Enter: focused_option_text
returned focused=None on all 6 ArrowDowns while
aria-activedescendant cycled react-select-2--option-0/1,
because the virtualized-select options have id='' (so
getElementById(activedescendant) is null) and class
'virtualized-select-option' (so .Select-option.is-focused
never matches). Every chip that run came from a mouse
method (coordinate / type-filter click / wrap2 click;
mousedown-only did not even chip). Fix: resolve the
focused option from the activedescendant option INDEX
(--option-N -> Nth menu option in DOM order, Alpha=0 /
Beta=1 in the logged menu) so ArrowDown x2 + Enter on
Beta actually runs, with Tab as a second keyboard commit
only if Enter leaves the menu open unchipped; and scope
requiredError to Y's field container (error element whose
ancestor chain reaches the Y input before any other field
label), reporting requiredErrorGlobal / requiredCount /
requiredContexts alongside, so a future other-field error
cannot masquerade as Y's (global text remains the fallback
only if no error element is found at all).
Fix13 CI 51733408479: Beta chip via keyboard Enter, coordinate
click and menu click all left Y requiredError up and Complete
blocked. Hypothesis: Beta-specific web rule state. Goal fill
value switched Beta -> Alpha everywhere (app + website + case
right value Y=ALPHA); option set stays Alpha/Beta/Gamma and
HIDEOPTION still hides Gamma. Historical CI notes above keep
Beta where they describe those runs; *_alpha names are the
renamed former *_beta helpers.
Fix14 (tracker-primary): web Capture on 2.42.4 never clears Y
required from an Alpha/Beta chip under BOTH seed variants A
(HIDEOPTION in branch rules) and B (always-on R03), and on
2.42.7.1 the Y input was absent entirely, so core is reverted
to 2.42.4 (compose.yml + case.json) and the website oracle now
tries legacy Tracker Capture (dhis-web-tracker-capture)
PRIMARY: dashboard deep link for the seeded TEI/program/OU,
Add new event in ParityStage77368, X=No, T/U/V/W/A1/A2,
Complete must block on mandatory Y, fill Y=Alpha, Complete,
server readback must be the right value. Web Capture below is
only the FALLBACK, taken solely when the tracker route/form
is unreachable AND no event was saved -- never after a tracker
kill-check failure (COMPLETED without Y) or a mid-form tracker
failure, which would muddy which oracle produced the result.
CAVEAT logged at runtime: DHIS2 docs say Tracker Capture was
removed in v42 (last bundled v41) and the old tracker API is
unsupported in v42, so on stock 2.42.4 the route may 404 or
load without working data; the probe records HTTP status,
/api/apps entries and body markers so that outcome is explicit
evidence, not a silent selector miss. If absent, the decision
needed is a 2.41.x core (seed/APK compat unverified), which
this arm does not take on its own.
Fix15 CI 51752298139: tracker form WAS reached (Report date *
eventDate prefilled today, X/Y/T/U/V/W/A1/A2 rendered), but the
form-reached date scan took the first visible EMPTY yyyy-mm-dd
input -- name=dueDate, empty and disabled
(ng-disabled="!eventEditable() || currentEvent.eventDate ||
!schedulingEnabled") -- and _tracker_fill_marked_date crashed
on the fill timeout. Tracker date marking now skips
disabled/readonly inputs and only ever marks an enabled
eventDate/report-date input (never dueDate/enrollmentDate);
the fill itself re-checks and skips instead of crashing.
Fix16 CI 51753922701: tracker X-No probe FOUND the anchored
pair (noLabel='No', name='285') but every click attempt died in
scroll_into_view_if_needed (label, radio, and label-dom -- the
DOM fallback never ran because the scroll gate preceded it),
ending "X No label/radio not clickable"; the x-miss DOM also
shows duplicate hidden event-form copies (radio names 284/285
and 204/205) and yVisible=False despite Y rendering in the
body, i.e. the probe anchored to a hidden copy. Fix: x_no_state
prefers the VISIBLE anchored pair / visible Y candidate (with
rect/visibility diagnostics), and select_x_no drops the scroll
gate for a verified ladder -- label coordinate mouse click,
label JS click, radio JS click, radio coordinates, force
click/check -- continuing until No is checked AND Y is
mandatory+visible, never on a click that merely did not throw."""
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
TRACKER_LAUNCH = None
for a in apps if isinstance(apps, list) else []:
    if "capture" in (a.get("name") or "").lower():
        print("capture app", a.get("name"), a.get("launchUrl"),
              flush=True)
    if "tracker" in (a.get("name") or "").lower() \
            or "tracker" in (a.get("launchUrl") or "").lower():
        print("TRACKER app listed in /api/apps", a.get("name"),
              a.get("launchUrl"), flush=True)
        TRACKER_LAUNCH = a.get("launchUrl") or TRACKER_LAUNCH
print("TRACKER /api/apps launchUrl:", TRACKER_LAUNCH,
      "(None = not installed/listed; deep link still probed)",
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

# Fix14 tracker-primary routes (legacy AngularJS Tracker Capture).
# Dashboard deep link is the documented shape
# (#/dashboard?tei=..&program=..&ou=..); the seeded enrollment is
# the TEI's only enrollment in this program, so no enrollment
# param is needed (variant with it is probed second in case this
# build honours it). Home route is last: OU/program/TEI pickers.
TRACKER_DASH = (f"#/dashboard?tei={TEI}&program={PRG}&ou={OU}")
TRACKER_ROUTES = [
    ("tracker-dashboard",
     f"{BASE}/dhis-web-tracker-capture/index.html{TRACKER_DASH}"),
    ("tracker-dashboard-enrollment",
     f"{BASE}/dhis-web-tracker-capture/index.html{TRACKER_DASH}"
     f"&enrollment={ENR}"),
    ("tracker-home",
     f"{BASE}/dhis-web-tracker-capture/index.html#/"),
]
if TRACKER_LAUNCH:
    # Installed-app launch URL wins over the guessed path, but
    # keep the dashboard hash route on it.
    _launch = TRACKER_LAUNCH
    if _launch.startswith("/"):
        _launch = BASE + _launch
    elif not _launch.startswith("http"):
        _launch = BASE + "/" + _launch.lstrip("./")
    TRACKER_ROUTES.insert(
        0, ("tracker-apps-launch",
            _launch.split("#")[0] + TRACKER_DASH))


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
      // CI 51753922701: duplicate hidden form copies exist, so
      // visibility (non-zero rect + rendered) decides which copy
      // is the live one; a bare getClientRects() can be 0-size.
      const vis = e => {
        if (!e) return false;
        const r = e.getBoundingClientRect();
        if (r.width <= 0 || r.height <= 0) return false;
        const s = getComputedStyle(e);
        return s.display !== 'none' && s.visibility !== 'hidden'
          && s.opacity !== '0';
      };
      const rectOf = e => {
        if (!e) return null;
        const r = e.getBoundingClientRect();
        return {x: Math.round(r.x), y: Math.round(r.y),
                w: Math.round(r.width), h: Math.round(r.height)};
      };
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
      // Collect EVERY anchored pair (hidden duplicates included),
      // then pick the visible one: label visible outweighs radio
      // visible (Capture radios are often visually hidden behind
      // a visible label), then the X label itself being visible.
      const pairs = [];
      const seenNo = new Set();
      const xCands = [...document.querySelectorAll(
          'label,div,span,p,td,th')]
        .filter(e => norm(e.textContent)
          .startsWith('Parity77368 X trigger'))
        .sort((a, b) => a.querySelectorAll('*').length
                        - b.querySelectorAll('*').length);
      for (const cand of xCands) {
        let box = cand;
        for (let i = 0; i < 8 && box;
             i++, box = box.parentElement) {
          const rs = radiosIn(box);
          const no = rs.find(r => kindOf(r) === 'no');
          if (no && !seenNo.has(no)) {
            seenNo.add(no);
            pairs.push({no,
                        yes: rs.find(r => kindOf(r) === 'yes')
                             || null,
                        anchored: true, xVisible: vis(cand)});
          }
          if (no) break;  // tightest box for this candidate
        }
      }
      const score = p => (vis(labelOf(p.no)) ? 4 : 0)
        + (vis(p.no) ? 2 : 0) + (p.xVisible ? 2 : 0)
        + (p.yes ? 1 : 0);
      pairs.sort((a, b) => score(b) - score(a));
      let pair = pairs[0] || null;
      if (!pair) {  // fallback only if globally unambiguous
        const nos = radiosIn(document)
          .filter(r => kindOf(r) === 'no');
        if (nos.length === 1) pair = {no: nos[0], yes: null,
                                      anchored: false,
                                      xVisible: false};
      }
      // Y mandatory marker: label text "Parity77368 Y choice *"
      // (search the label + 2 ancestors, not the whole form, so
      // another field's * cannot fake it), or required attrs.
      const yInput = document.getElementById(deY);
      const yCands = [...document.querySelectorAll(
          'label,div,span,p,td,th')]
        .filter(e => norm(e.textContent)
          .startsWith('Parity77368 Y choice'))
        // Visible copy first (hidden duplicates sorted last),
        // then smallest element as before.
        .sort((a, b) => (vis(b) - vis(a))
                        || (a.querySelectorAll('*').length
                            - b.querySelectorAll('*').length));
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
      const yVisible = !!((yCands.length && vis(yCands[0]))
        || vis(yInput));
      if (!pair) return {found: false, yMandatory, yVisible, yText,
                         radios: radiosIn(document).length};
      pair.no.setAttribute('data-parity-x-no', '1');
      const noLabel = labelOf(pair.no);
      if (noLabel) noLabel.setAttribute('data-parity-x-no-label', '1');
      if (pair.yes) pair.yes.setAttribute('data-parity-x-yes', '1');
      return {found: true, anchored: pair.anchored,
              pairs: pairs.length,
              noChecked: !!pair.no.checked,
              yesChecked: pair.yes ? !!pair.yes.checked : null,
              noId: pair.no.id || '', noName: pair.no.name || '',
              noValue: pair.no.value || '',
              noLabel: noLabel ? norm(noLabel.textContent) : '',
              noVisible: vis(pair.no),
              labelVisible: vis(noLabel),
              noRect: rectOf(pair.no),
              labelRect: rectOf(noLabel),
              yMandatory, yVisible, yText};
    }""", DE_Y)


def _x_no_verified(state):
    # Tracker Capture shows no mandatory marker for rule-mandatory Y
    # (CI 51755732807: No checked, Y visible, yMandatory False);
    # mandatory enforcement is judged by the Complete block itself.
    return bool(state.get("noChecked")
                and state.get("yesChecked") is not True
                and state.get("yVisible"))


def _x_no_click(pg, fr, desc):
    """One X=No click attempt; True if it actually dispatched.

    CI 51753922701: scroll_into_view_if_needed timed out on the
    label, the radio AND the DOM fallback (it gated all three),
    so no click ever landed. No scroll gate here: coordinate
    clicks JS-scroll then mouse-click the rect centre, JS clicks
    dispatch directly, force click/check bypass actionability."""
    sel = ("[data-parity-x-no-label='1']" if "label" in desc
           else "[data-parity-x-no='1']")
    if desc.endswith("-js"):
        return bool(fr.evaluate("""(sel) => {
          const e = document.querySelector(sel);
          if (!e) return false;
          e.click();
          return true;
        }""", sel))
    if desc.endswith("-coords"):
        pt = fr.evaluate("""(sel) => {
          const e = document.querySelector(sel);
          if (!e) return null;
          e.scrollIntoView({block: 'center', inline: 'center'});
          const r = e.getBoundingClientRect();
          if (r.width <= 0 || r.height <= 0) return null;
          const x = r.x + r.width / 2, y = r.y + r.height / 2;
          if (x < 0 || y < 0 || x > innerWidth
              || y > innerHeight) return null;
          return {x, y, w: r.width, h: r.height};
        }""", sel)
        print("x-no coords", desc, pt, flush=True)
        if not pt:
            return False
        ox = oy = 0
        if fr is not pg.main_frame:
            box = fr.frame_element().bounding_box()
            if box:
                ox, oy = box["x"], box["y"]
        pg.mouse.click(pt["x"] + ox, pt["y"] + oy)
        return True
    loc = fr.locator(sel)
    if loc.count() == 0:
        return False
    if desc == "radio-check-force":
        loc.first.check(timeout=4000, force=True)
    else:
        loc.first.click(timeout=4000, force=True)
    return True


def select_x_no(pg, fr):
    """Answer X=No, then gate on: No radio actually checked
    (Yes unchecked) AND Y visible + mandatory ("Y choice *",
    the !X SETMANDATORYFIELD rule). Click ladder (label coords,
    label JS, radio JS, radio coords, force click/check) runs
    until that verified state, not merely a checked DOM radio:
    a JS click can check the input without the framework model
    (and its mandatory-Y rule) ever updating, and re-clicking
    an already-checked radio is idempotent. Never proceed on
    a click that merely did not throw."""
    state = x_no_state(fr)
    print("x-no probe", state, flush=True)
    if not state.get("found"):
        dump_app(pg, "x-miss")
        raise RuntimeError("web gate: no X Yes/No radio pair found "
                           f"near X trigger: {state}")
    if not _x_no_verified(state):
        clicked = False
        for desc in ("label-coords", "label-js", "radio-js",
                     "radio-coords", "label-force",
                     "radio-check-force"):
            state = x_no_state(fr)  # re-mark; attempts re-render
            if _x_no_verified(state):
                break
            try:
                if not _x_no_click(pg, fr, desc):
                    print("x-no click miss", desc, state,
                          flush=True)
                    continue
            except Exception as e:
                print("x-no click fail", desc,
                      str(e).splitlines()[0][:200], flush=True)
                continue
            clicked = True
            print("x-no clicked via", desc, flush=True)
            pg.wait_for_timeout(1000)
            state = x_no_state(fr)
            print("x-no after", desc, state, flush=True)
            if _x_no_verified(state):
                break
        if not clicked:
            dump_app(pg, "x-miss")
            raise RuntimeError("web gate: X No label/radio not "
                               "clickable")
    # Rules re-evaluate async: poll for checked + Y mandatory.
    for _ in range(15):
        state = x_no_state(fr)
        if _x_no_verified(state):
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


def fill_date_if_empty(fr, tag, strict_report=False):
    """Event/report date: leave a prefilled date, fill today only
    if an enabled event/report-date input is present and empty.

    Fix15 (CI 51752298139): never mark a disabled/readonly date
    input, and never dueDate/enrollmentDate -- the tracker form's
    empty dueDate is disabled once eventDate is set, and filling
    it timed out and crashed the arm. strict_report (tracker)
    marks only an enabled eventDate/report-date input; the
    Capture fallback keeps its unnamed yyyy-mm-dd report-date
    input, preferring an identified event/report date and an
    empty input over a prefilled one (a prefilled enrollmentDate
    must not mask an empty eventDate)."""
    today = datetime.date.today().isoformat()
    marked = fr.evaluate("""(strict) => {
      document.querySelectorAll('[data-parity-fill]')
        .forEach(e => e.removeAttribute('data-parity-fill'));
      const ident = e => [(e.name || ''), (e.id || ''),
        e.getAttribute('aria-label') || '',
        e.getAttribute('ng-model') || ''].join(' ');
      const eligible = [...document.querySelectorAll('input')]
        .filter(e => e.offsetParent !== null
          && !e.disabled && !e.readOnly
          && e.getAttribute('aria-disabled') !== 'true'
          && !/dueDate|enrollmentDate/i.test(ident(e))
          && (/yyyy-mm-dd/i.test(e.placeholder || '')
              || /eventDate|report[ _-]?date/i.test(ident(e))));
      const report = eligible.filter(e =>
        /eventDate|report[ _-]?date/i.test(ident(e)));
      const pool = strict ? report
        : (report.length ? report : eligible);
      const el = pool.find(e => !(e.value || '').trim())
        || pool[0] || null;
      if (!el) return null;
      el.setAttribute('data-parity-fill', '1');
      return {name: el.name || '', id: el.id || '',
              value: el.value || '',
              disabled: !!el.disabled, readOnly: !!el.readOnly};
    }""", strict_report)
    print("date probe", tag, marked, flush=True)
    if marked and not marked.get("value") \
            and not marked.get("disabled") \
            and not marked.get("readOnly"):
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
    y_is_alpha rejected it because a [role=option] 'Beta' remained
    (the selected value / still-open menu), so try_pick_alpha kept
    clicking every other Beta locator -- reopening the menu,
    toggling, and eventually clearing the pick (wrapText='') --
    then 'verified' via typed filter text value='Beta', which is
    not a selection at all. Complete stayed blocked on 'This
    field is required', no event was POSTed, and every readback
    poll was 200 []. So: chip = selection, typed input = filter
    text only, menu options are reported separately from chips.

    Fix10 (CI 51726750993): chips must be the value LABEL only.
    [class*="multi-value"] also matched .Select-multi-value-
    wrapper, whose autosize sizer div contains the typed filter
    text, so value='Beta' + menuOptions=['Beta'] read as a Beta
    chip and the pick false-verified before any commit. wrapText
    likewise excludes the input/sizer and the open menu.

    Fix12 (CI 51729622321): requiredError is scoped to Y.
    It used to be a GLOBAL body-text search, so in principle
    another mandatory field's error (Report date *,
    Organisation unit *) would read as Y uncommitted. That
    run's body text proves it did not happen there -- one
    required line, directly under 'Y choice * Beta x', date
    input filled, org unit set -- but scope it anyway: an
    error element counts as Y's only if walking up from it
    reaches an ancestor containing the Y input before any
    ancestor that also spans another field (T note / Report
    date / Organisation unit label). requiredErrorGlobal /
    requiredCount / requiredContexts are reported beside it;
    if the global text is present but no error ELEMENT is
    found, requiredError falls back to the global reading
    (requiredScope='global-fallback') rather than clearing
    the gate on a scoping miss."""
    return fr.evaluate("""(deY) => {
      const norm = s => (s || '').replace(/\\s+/g, ' ').trim();
      const inp = document.getElementById(deY);
      // Y's own react-select container when identifiable.
      let scope = document;
      if (inp) {
        let box = inp.parentElement;
        for (let i = 0; i < 6 && box; i++, box = box.parentElement)
          if (/Select/.test(box.className || '')) scope = box;
      }
      const chips = [...scope.querySelectorAll(
          '.Select-value-label, .Select-multi-value-label')]
        .map(e => norm(e.textContent).replace(/\\s*×\\s*$/, ''))
        .filter(t => t).slice(0, 10);
      let wrapText = chips.join(' ');
      if (!wrapText && scope !== document) {
        const clone = scope.cloneNode(true);
        clone.querySelectorAll(
          '.Select-input, .Select-menu-outer, .Select-menu,'
          + '.Select-arrow-zone, .Select-clear-zone,'
          + '.Select-placeholder')
          .forEach(e => e.remove());
        wrapText = norm(clone.textContent).slice(0, 160);
      }
      const menuOptions = [...document.querySelectorAll(
          '.Select-menu-outer [role=option],'
          + '.Select-menu [role=option],'
          + '[class*="Select-menu"] [class*="Select-option"]')]
        .map(e => norm(e.textContent)).filter(t => t).slice(0, 20);
      // Fix12: scope the required error to Y's field (see
      // docstring). Minimal error elements only (no descendant
      // with the same exact text), each classified by the
      // first ancestor that contains the Y input vs another
      // field's label.
      const reqText = 'This field is required';
      const reqEls = [...document.querySelectorAll(
          'div, span, p, label, small')]
        .filter(e => norm(e.textContent) === reqText
          && ![...e.querySelectorAll('*')].some(
               c => norm(c.textContent) === reqText));
      const otherField = /Parity77368 T note|Report date|Organisation unit/;
      const requiredContexts = reqEls.map(e => {
        let scope = 'other';
        let ctx = '';
        for (let box = e.parentElement, i = 0;
             box && i < 10; box = box.parentElement, i++) {
          const t = norm(box.textContent);
          if (!ctx && t.length > reqText.length)
            ctx = t.slice(0, 160);
          if (inp && box.contains(inp)
              && !otherField.test(t)) {
            scope = 'y';
            ctx = t.slice(0, 160);
            break;
          }
          if (otherField.test(t)
              && !(inp && box.contains(inp)
                   && /Y choice/.test(t)
                   && !/Parity77368 T note/.test(t)))
            break;  // spans other fields: not Y-scoped
        }
        return {scope, ctx};
      });
      const requiredErrorGlobal = document.body.innerText
        .includes(reqText);
      const yScoped = requiredContexts
        .some(c => c.scope === 'y');
      const requiredScope = yScoped ? 'y'
        : requiredContexts.length ? 'other'
        : requiredErrorGlobal ? 'global-fallback' : 'none';
      return {value: inp ? inp.value || '' : null,
              readOnly: inp ? !!inp.readOnly : null,
              disabled: inp ? !!inp.disabled : null,
              expanded: inp ? inp.getAttribute('aria-expanded')
                            : null,
              focused: inp ? document.activeElement === inp : null,
              wrapText, chips, menuOptions,
              options: [...document.querySelectorAll(
                  '[role=option],[role=menuitem]')]
                .map(e => norm(e.textContent)).filter(t => t)
                .slice(0, 20),
              requiredError: yScoped
                || requiredScope === 'global-fallback',
              requiredErrorGlobal,
              requiredCount: requiredContexts.length,
              requiredScope, requiredContexts};
    }""", DE_Y)


def y_is_alpha(state):
    """True only on a real selection: a Alpha value chip, or the
    wrapper reading exactly Alpha(+clear x) with no Beta/Gamma
    menu open. Typed filter text and an open Beta/Alpha menu
    are NOT a pick; a lingering [role=option] Alpha beside the
    chip does not veto one.

    Fix10: the filter-text veto runs FIRST. CI 51726750993 had
    value='Beta' chips=['Beta'] (wrapper/sizer, not a chip)
    menuOptions=['Beta'] requiredError=True, and the old chip
    branch returned True before the veto, so the option was
    never clicked and Complete's blur discarded the filter."""
    if (state.get("value") or "").strip():
        return False  # filter text typed, nothing committed yet
    chips = [c.strip() for c in state.get("chips") or []]
    if any(c in ("Alpha", "ALPHA", "Alpha×", "×Alpha") for c in chips):
        return True
    wrap = (state.get("wrapText") or "").strip()
    menu = state.get("menuOptions") or []
    return wrap in ("Alpha", "Alpha×", "×Alpha") \
        and "Beta" not in menu and "Gamma" not in menu


def y_clean_chip(state):
    """Real Alpha chip, filter text gone, menu closed -- the
    selection itself landed, whatever the required error says.
    CI 51728209713 reached exactly this 6/6 and cleared it 6/6
    because requiredError never cleared on blur."""
    return y_is_alpha(state) \
        and not (state.get("value") or "").strip() \
        and not (state.get("menuOptions") or [])


def y_committed(state):
    """Alpha actually committed to form state, safe to Complete:
    real chip, filter text gone, menu closed, and the mandatory
    required error cleared (CI 51726750993 completed with
    requiredError=True and Y cleared instead of saving)."""
    return y_clean_chip(state) \
        and not state.get("requiredError")


def poll_y_committed(pg, fr, tag, polls=5):
    """Poll after a commit/blur step; log every state. Returns
    the state as soon as Y is committed, the chip is lost, or
    the polls run out (requiredError may lag one render)."""
    state = y_state(fr)
    print("y commit poll", tag, 0, state, flush=True)
    for i in range(1, polls + 1):
        if y_committed(state) or not y_is_alpha(state):
            break
        pg.wait_for_timeout(800)
        state = y_state(fr)
        print("y commit poll", tag, i, state, flush=True)
    return state


def blur_outside_y(pg, fr, tag, tab_first=True):
    """Blur Y by moving focus/clicking OUTSIDE the select so
    Capture revalidates the mandatory field. Never Escape:
    react-select clears a clearable value on Escape with the
    menu closed (the Fix9 settle clear). Tab first (focus is
    on Y's input after a pick), then a real click on the
    'Basic info' heading, then the T-note label (focuses T,
    changes nothing). Stops as soon as Y commits or is lost."""
    tab = ("tab", lambda: pg.keyboard.press("Tab"))
    clicks = [("click-basic-info", lambda: fr.get_by_text(
                   "Basic info", exact=True).first.click(
                       timeout=3000)),
               ("click-t-label", lambda: fr.get_by_text(
                   "Parity77368 T note", exact=True).first.click(
                       timeout=3000))]
    # tab_first=False after a refocus: refocusing may reopen
    # the menu, and Tab on an open menu could commit whatever
    # option is focused; click outside to close/blur first.
    steps = [tab] + clicks if tab_first else clicks + [tab]
    state = y_state(fr)
    for desc, fn in steps:
        if y_committed(state) or not y_is_alpha(state):
            break
        try:
            fn()
            print("y blur outside via", tag, desc, flush=True)
        except Exception as e:
            print("y blur fail", tag, desc, str(e)[:500],
                  flush=True)
            continue
        pg.wait_for_timeout(700)
        state = poll_y_committed(pg, fr, tag + "-" + desc, polls=3)
    return state


def commit_y(pg, fr, tag):
    """A Alpha chip is showing: prove it is committed to form
    state before anyone clicks Complete -- blur outside and
    require requiredError to clear with the chip persisting,
    value='' and the menu closed. One refocus+Tab retry if the
    first blur leaves the error up. False = do not Complete;
    caller clears/repicks via another opener."""
    state = y_state(fr)
    print("y commit check", tag, state, flush=True)
    if y_committed(state):
        return True
    if not y_is_alpha(state):
        return False
    state = blur_outside_y(pg, fr, tag)
    if y_committed(state):
        print("y committed (requiredError cleared)", tag, state,
              flush=True)
        return True
    if y_is_alpha(state):
        # Chip real but error still up: refocus Y, Tab out again
        # so onBlur validation definitely runs on the field.
        try:
            fr.locator(f"#{DE_Y}").first.focus(timeout=3000)
            pg.wait_for_timeout(500)
            print("y refocused for blur retry", tag, y_state(fr),
                  flush=True)
            state = blur_outside_y(pg, fr, tag + "-refocus",
                                   tab_first=False)
        except Exception as e:
            print("y refocus fail", tag, str(e)[:500], flush=True)
    if y_committed(state):
        print("y committed (requiredError cleared)", tag, state,
              flush=True)
        return True
    print("y NOT committed; requiredError/menu/value gate",
          tag, state, flush=True)
    return False


def click_menu_alpha(pg, fr, tag):
    """Click the Alpha option inside the open menu (the commit
    CI 51726750993 never made: filter typed, menuOptions=
    ['Beta'], then Complete blurred the filter away). Real
    Playwright click first; mousedown/mouseup/click dispatch
    on the exact-text menu option as fallback (react-select v1
    commits on option mousedown). Returns True on an Alpha chip
    (commit_y still has to clear requiredError)."""
    log_menu_options(fr, tag)
    loc = fr.locator(MENU_OPTION_SEL).filter(has_text="Alpha")
    try:
        n = loc.count()
    except Exception:
        n = 0
    for i in range(min(n, 6)):
        try:
            if not loc.nth(i).is_visible():
                continue
            if (loc.nth(i).inner_text(timeout=2000) or ""
                    ).strip() != "Alpha":
                continue
            loc.nth(i).click(timeout=4000)
            print("y Alpha menu option clicked", tag, i,
                  flush=True)
        except Exception as e:
            print("y Alpha menu click fail", tag, i,
                  str(e)[:1000], flush=True)
            continue
        pg.wait_for_timeout(1000)
        state = y_state(fr)
        print("y after menu Alpha click", tag, state, flush=True)
        if y_is_alpha(state):
            return True
        if (state.get("value") or "").strip() != "Alpha":
            return False  # filter gone without a chip: no retry
    # Dispatch fallback on the still-open exact Alpha option.
    try:
        hit = fr.evaluate("""() => {
          const opts = [...document.querySelectorAll(
            '.Select-menu-outer [role=option],'
            + '.Select-menu [role=option],'
            + '[class*="Select-menu"] [class*="Select-option"]')];
          const el = opts.find(e =>
            (e.textContent || '').replace(/\\s+/g, ' ').trim()
              === 'Alpha');
          if (!el) return false;
          for (const t of ['mousedown', 'mouseup', 'click'])
            el.dispatchEvent(new MouseEvent(t,
              {bubbles: true, cancelable: true, view: window}));
          return true;
        }""")
        print("y Alpha menu dispatch", tag, hit, flush=True)
        if hit:
            pg.wait_for_timeout(1000)
            state = y_state(fr)
            print("y after menu Alpha dispatch", tag, state,
                  flush=True)
            return y_is_alpha(state)
    except Exception as e:
        print("y Alpha menu dispatch fail", tag, str(e)[:500],
              flush=True)
    return False


MENU_OPTION_SEL = (".Select-menu-outer [role='option'],"
                   ".Select-menu [role='option'],"
                   "[class*='Select-menu'] [class*='Select-option']")


def log_menu_options(fr, tag):
    """Open-menu option DOM (Fix11: every Y-DOM dump in
    CI 51728209713 was pre-open with options=[], so the Beta
    option's class/rect/focused state was never seen)."""
    try:
        opts = fr.evaluate("""() => {
          const norm = s => (s || '').replace(/\\s+/g, ' ').trim();
          return [...document.querySelectorAll(
            '.Select-menu-outer [role=option],'
            + '.Select-menu [role=option],'
            + '[class*="Select-menu"] [class*="Select-option"]')]
            .map(e => { const r = e.getBoundingClientRect();
              return {text: norm(e.textContent), cls: e.className,
                id: e.id || '',
                ariaSelected: e.getAttribute('aria-selected'),
                rect: [r.x, r.y, r.width, r.height]
                  .map(Math.round),
                outer: e.outerHTML.slice(0, 300)}; });
        }""")
    except Exception as e:
        print("y menu options log fail", tag, str(e)[:500],
              flush=True)
        return []
    print("y menu options", tag, json.dumps(opts)[:3000],
          flush=True)
    return opts


def focused_option_text(fr):
    """Text of the react-select focused option.

    Fix12 (CI 51729622321): resolve via the activedescendant
    option INDEX first. The virtualized-select options carry
    id='' and class 'virtualized-select-option', so the old
    getElementById('react-select-2--option-1') was null and
    '.Select-option.is-focused' never matched: focused was
    None on all 6 ArrowDowns (activedescendant cycling
    --option-0/1 over menu [Alpha, Beta]) and Enter was
    never pressed -- the keyboard commit path was never
    actually tried. --option-N is the Nth menu option in
    DOM order (Alpha=0, Beta=1 in the logged menu); the
    class/id/aria-selected probes remain as fallbacks and
    the raw index + menu are returned for the log."""
    try:
        return fr.evaluate("""(deY) => {
          const norm = s => (s || '').replace(/\\s+/g, ' ').trim();
          const inp = document.getElementById(deY);
          const ad = inp && inp.getAttribute(
            'aria-activedescendant');
          const opts = [...document.querySelectorAll(
            '.Select-menu-outer [role=option],'
            + '.Select-menu [role=option],'
            + '[class*="Select-menu"] [class*="Select-option"],'
            + '[class*="virtualized-select-option"]')];
          const menuOptions = opts
            .map(e => norm(e.textContent)).filter(t => t);
          const m = ad && ad.match(/--option-(\\d+)$/);
          const optionIndex = m ? parseInt(m[1], 10) : null;
          const byIndex = (optionIndex !== null
              && optionIndex < menuOptions.length)
            ? menuOptions[optionIndex] : null;
          const byId = ad && document.getElementById(ad);
          const el = document.querySelector(
              '.Select-option.is-focused,'
              + '[class*="Select-option"][class*="focused"],'
              + '[class*="virtualized-select-option"]'
              + '[class*="focused"]')
            || (byId && /option/i.test(byId.className || '')
                ? byId : null)
            || document.querySelector(
              '.Select-menu-outer [aria-selected="true"]');
          return {focused: byIndex
                    || (el ? norm(el.textContent) : null),
                  cls: el ? el.className : null,
                  activedescendant: ad || null,
                  optionIndex, menuOptions,
                  expanded: inp ? inp.getAttribute(
                    'aria-expanded') : null};
        }""", DE_Y)
    except Exception as e:
        return {"focused": None, "error": str(e)[:300]}


def keyboard_pick_alpha(pg, fr, tag):
    """Fix11 selection 1: pure keyboard. Focus Y, ArrowDown
    until the FOCUSED option reads Alpha (never Enter on Beta),
    then Enter -- react-select's own onChange path, no mouse
    events on the option/control at all. CI 51728209713's
    focus-arrowdown only opened the menu, then mouse-clicked.
    Fix12: focused is resolved from the activedescendant
    option index (CI 51729622321 never pressed Enter at all,
    focused=None x6 -- see focused_option_text), so this now
    really runs: ArrowDown -> --option-0 Alpha, Enter
    (Alpha is first in the menu; the loop still checks the
    focused text, so it never Enters on Beta). If Enter
    leaves the menu open with Alpha still focused and no
    chip, Tab is the second
    keyboard commit (react-select selects the focused option
    on Tab) before giving up to the mouse methods."""
    fr.locator(f"#{DE_Y}").first.focus(timeout=3000)
    pg.wait_for_timeout(500)
    for step in range(6):
        pg.keyboard.press("ArrowDown")
        pg.wait_for_timeout(700)
        foc = focused_option_text(fr)
        print("y keyboard arrowdown", tag, step, foc,
              y_state(fr), flush=True)
        if step == 0:
            log_menu_options(fr, tag)
        if foc.get("focused") == "Alpha":
            pg.keyboard.press("Enter")
            pg.wait_for_timeout(1000)
            state = y_state(fr)
            print("y after keyboard Enter", tag, state,
                  flush=True)
            if y_is_alpha(state):
                return True
            # Enter did not chip: if the menu is still open
            # with Alpha focused, Tab is react-select's other
            # keyboard commit. Never Tab on Beta / a closed
            # menu (that would just blur an empty Y).
            foc2 = focused_option_text(fr)
            print("y keyboard Enter no chip; refocus probe",
                  tag, foc2, flush=True)
            if foc2.get("focused") == "Alpha" \
                    and state.get("menuOptions"):
                pg.keyboard.press("Tab")
                pg.wait_for_timeout(1000)
                state = y_state(fr)
                print("y after keyboard Tab", tag, state,
                      flush=True)
                return y_is_alpha(state)
            return False
        if y_is_alpha(y_state(fr)):
            return True
    print("y keyboard: Alpha never focused, no Enter pressed",
          tag, y_state(fr), flush=True)
    return False


def coordinate_pick_alpha(pg, fr, tag):
    """Fix11 selection 2: real CDP mouse at the Alpha option's
    rect centre (move/down/up as separate events), instead of
    locator.click()'s scroll-into-view + actionability path.
    Menu must already be open. bounding_box is main-frame
    viewport coords even inside an iframe, matching pg.mouse."""
    log_menu_options(fr, tag)
    loc = fr.locator(MENU_OPTION_SEL).filter(has_text="Alpha")
    try:
        n = loc.count()
    except Exception:
        n = 0
    for i in range(min(n, 6)):
        el = loc.nth(i)
        try:
            if not el.is_visible() or (el.inner_text(
                    timeout=2000) or "").strip() != "Alpha":
                continue
            box = el.bounding_box(timeout=3000)
        except Exception as e:
            print("y coordinate box fail", tag, i,
                  str(e)[:500], flush=True)
            continue
        if not box:
            continue
        cx = box["x"] + box["width"] / 2
        cy = box["y"] + box["height"] / 2
        try:
            hit = fr.evaluate("""([x, y]) => {
              const e = document.elementFromPoint(x, y);
              return e ? {tag: e.tagName, cls: e.className,
                text: (e.textContent || '')
                  .replace(/\\s+/g, ' ').trim().slice(0, 80)}
                : null;
            }""", [cx, cy])
        except Exception:
            hit = None
        print("y coordinate click Alpha", tag, i,
              "box", box, "centre", [round(cx), round(cy)],
              "hit", hit, "frame", fr.url, flush=True)
        pg.mouse.move(cx, cy)
        pg.wait_for_timeout(250)
        pg.mouse.down()
        pg.wait_for_timeout(250)
        pg.mouse.up()
        pg.wait_for_timeout(1000)
        state = y_state(fr)
        print("y after coordinate click", tag, state, flush=True)
        return y_is_alpha(state)
    print("y coordinate: no visible Alpha option box", tag,
          y_state(fr), flush=True)
    return False


def mousedown_pick_alpha(pg, fr, tag):
    """Fix11 selection 3: mousedown-ONLY dispatch on the exact
    Alpha option, with real rect-centre client coords.
    react-select v1 commits on option onMouseDown (preventDefault
    + select -> parent onChange); loc.click()'s trailing
    mouseup/click then lands on the already-closed control,
    the suspect for undoing the commit / never firing the
    form's onChange in CI 51728209713. No mouseup, no click.
    Menu must already be open."""
    log_menu_options(fr, tag)
    info = fr.evaluate("""() => {
      const norm = s => (s || '').replace(/\\s+/g, ' ').trim();
      const opts = [...document.querySelectorAll(
        '.Select-menu-outer [role=option],'
        + '.Select-menu [role=option],'
        + '[class*="Select-menu"] [class*="Select-option"]')];
      const el = opts.find(e => norm(e.textContent) === 'Alpha');
      if (!el) return {hit: false,
        seen: opts.map(e => norm(e.textContent))};
      const r = el.getBoundingClientRect();
      const cx = r.x + r.width / 2, cy = r.y + r.height / 2;
      el.dispatchEvent(new MouseEvent('mousedown', {
        bubbles: true, cancelable: true, view: window,
        button: 0, buttons: 1, clientX: cx, clientY: cy}));
      return {hit: true, text: norm(el.textContent),
        cls: el.className, rect: [r.x, r.y, r.width, r.height]
          .map(Math.round), centre: [Math.round(cx),
          Math.round(cy)]};
    }""")
    print("y mousedown-only dispatch Alpha", tag, info, flush=True)
    if not info.get("hit"):
        return False
    pg.wait_for_timeout(1000)
    state = y_state(fr)
    print("y after mousedown-only", tag, state, flush=True)
    return y_is_alpha(state)


def try_pick_alpha(pg, fr, tag, allow_enter=False):
    """Pick Alpha from an opened menu and commit it; verify Y
    reads Alpha with requiredError cleared after blurring
    outside. allow_enter: only after typing the Alpha filter,
    where Enter/Tab cannot land on Beta.

    Fix10 (CI 51726750993): with the filter typed
    (value='Beta', menuOptions=['Beta']) CLICK the Beta menu
    option first -- the old code false-verified the filter
    text as a chip and never committed, so Complete cleared
    Y. Enter / ArrowDown+Enter / Tab are fallbacks only, each
    followed by blur-outside + requiredError-clear gate."""
    pg.wait_for_timeout(1200)
    state = y_state(fr)
    print("y menu probe", tag, state, flush=True)
    if y_is_alpha(state):
        return commit_y(pg, fr, tag + "-probe")
    if allow_enter:
        def key_commit(keys):
            for key in keys:
                pg.keyboard.press(key)
                pg.wait_for_timeout(900)
                print("y after filter key", tag, key,
                      y_state(fr), flush=True)
            return y_is_alpha(y_state(fr))

        for desc, fn in (
                ("click-option-after-filter",
                 lambda: click_menu_alpha(pg, fr, tag)),
                ("enter", lambda: key_commit(("Enter",))),
                ("arrowdown-enter",
                 lambda: key_commit(("ArrowDown", "Enter"))),
                ("tab", lambda: key_commit(("Tab",)))):
            state = y_state(fr)
            if desc != "click-option-after-filter" and not (
                    (state.get("value") or "").strip()
                    or state.get("menuOptions")):
                print("y filter/menu gone before", desc, tag,
                      state, flush=True)
                break
            try:
                picked = fn()
            except Exception as e:
                print("y commit strategy fail", tag, desc,
                      str(e)[:500], flush=True)
                picked = False
            print("y commit strategy", tag, desc, "chip",
                  picked, y_state(fr), flush=True)
            if picked or y_is_alpha(y_state(fr)):
                # Chip showing: commit gate decides. Never try
                # another strategy on top of a live chip (that
                # toggles/reopens it, CI 51724055076).
                return commit_y(pg, fr, tag + "-" + desc)
    # Menu-scoped option first: a bare Alpha text/role match can
    # be the already-selected chip, and clicking that reopens or
    # clears the selection (CI 51724055076 toggle loop). Return
    # on the first click that yields a committed Alpha; never
    # click a second Alpha locator after a verified chip.
    if click_menu_alpha(pg, fr, tag):
        return commit_y(pg, fr, tag + "-menu")
    if y_is_alpha(y_state(fr)):
        return commit_y(pg, fr, tag + "-menu-late")
    for desc, loc in (
            ("role=option", fr.get_by_role("option", name="Alpha",
                                           exact=True)),
            ("role=menuitem", fr.get_by_role("menuitem",
                                             name="Alpha",
                                             exact=True)),
            ("text-exact", fr.get_by_text("Alpha", exact=True)),
            ("option-css", fr.locator(
                "[role='option'],[role='menuitem'],"
                "[data-test*='option' i]").filter(
                    has_text="Alpha"))):
        try:
            n = loc.count()
        except Exception:
            continue
        for i in range(min(n, 6)):
            try:
                if not loc.nth(i).is_visible():
                    continue
                loc.nth(i).click(timeout=4000)
                print("y Alpha clicked via", tag, desc, i,
                      flush=True)
            except Exception as e:
                print("y Alpha click fail", tag, desc, i,
                      str(e)[:1500], flush=True)
                continue
            pg.wait_for_timeout(1000)
            state = y_state(fr)
            print("y after Alpha click", tag, state, flush=True)
            if y_is_alpha(state):
                return commit_y(pg, fr, tag + "-" + desc)
    return False


def settle_y(pg, fr, tag):
    """After commit_y: idle-poll persistence, press NO keys.

    Fix9: Escape/Tab in settle cleared the chip 3/3
    (CI 51725388624). Fix10: a persisting chip with
    requiredError still True is NOT settled (CI 51726750993
    settled exactly that, then Complete cleared Y) -- settle
    requires y_committed (chip + value='' + menu closed +
    requiredError cleared) for the whole poll."""
    state = y_state(fr)
    print("y settle poll", tag, 0, state, flush=True)
    for i in range(1, 7):
        if not y_committed(state):
            print("y settle NOT committed", tag, state,
                  flush=True)
            break
        pg.wait_for_timeout(800)
        state = y_state(fr)
        print("y settle poll", tag, i, state, flush=True)
    print("y settled", tag, state, flush=True)
    return state


def clear_y(pg, fr):
    """Clear a Alpha chip whose required error will not clear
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


def pick_y_alpha(pg, fr):
    """Open Y's custom option select and pick Alpha, verified.

    CI 51722875438: plain click on input#Par77368YD1 timed out and
    no menu ever opened. Try, in order, re-marking + logging the
    Y DOM before each and Escape-resetting between attempts:
    wrapper-ancestor clicks (the visible DHIS2 select control is
    usually the wrapper, the input hidden/readonly inside it),
    force-click on the input, focus + ArrowDown/Space, typing
    "Alpha" as a filter if the input is editable, DOM click on
    wrapper/input. Gate: Y must read Alpha; otherwise raise with
    the last Y-DOM dump in the log."""
    log_y_dom(fr, "y-before-pick")
    if y_is_alpha(y_state(fr)):
        print("y already Alpha", flush=True)
        # Fix10: chip alone is not enough -- blur outside and
        # verify requiredError clears before returning it.
        if commit_y(pg, fr, "already-alpha"):
            state = settle_y(pg, fr, "already-alpha")
            if y_committed(state):
                return state
        print("y already-Alpha chip not committed; clearing + "
              "repicking", y_state(fr), flush=True)
        clear_y(pg, fr)

    def opener(desc, fn, select_fn=None):
        log_y_dom(fr, "y-open-" + desc)
        try:
            if fn is not None:
                fn()
            print("y opener done", desc, flush=True)
        except Exception as e:
            # Full error: Playwright names the intercepting element.
            print("y opener fail", desc, str(e)[:2000], flush=True)
            return False
        if select_fn is not None:
            # Fix11: selection method is the variable under test;
            # commit gate (requiredError cleared) is unchanged.
            pg.wait_for_timeout(900)
            try:
                picked = select_fn(pg, fr, desc)
            except Exception as e:
                print("y select fail", desc, str(e)[:1000],
                      flush=True)
                picked = False
            print("y select strategy", desc, "chip", picked,
                  y_state(fr), flush=True)
            if picked or y_is_alpha(y_state(fr)):
                return commit_y(pg, fr, desc)
            return False
        return try_pick_alpha(pg, fr, desc,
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
        # so the filter is exactly Alpha; try_pick_alpha then
        # clicks the filtered Alpha menu option to commit it.
        loc.fill("", timeout=3000)
        loc.press_sequentially("Alpha", delay=90, timeout=5000)

    # Fix11: vary SELECTION first (keyboard ArrowDown+Enter,
    # coordinate mouse down/up, mousedown-only dispatch -- see
    # header; CI 51728209713 mouse-clicked the option 6/6 via
    # six openers with identical chip+requiredError). Then the
    # two proven menu-click paths (type-filter, wrap2-click).
    # Dropped: input-force-click/wrap3/wrap4 (same chip+error
    # 51728209713), wrap1 (placeholder intercepts, timeout),
    # wrap/input DOM click (menu never opened, dispatch False).
    # Every attempt must still end committed (real chip,
    # value='', menu closed, requiredError cleared), never
    # typed text or chip alone -- except the explicit clean-
    # chip Complete-test fallback after all attempts below.
    attempts = [
        ("keyboard-arrowdown-enter", None, keyboard_pick_alpha),
        ("coordinate-click", lambda: click_marked("wrap2"),
         coordinate_pick_alpha),
        ("mousedown-only", lambda: click_marked("wrap2"),
         mousedown_pick_alpha),
        ("type-filter", type_filter, None),
        ("wrap2-click", lambda: click_marked("wrap2"), None),
    ]
    for desc, fn, select_fn in attempts:
        if opener(desc, fn, select_fn):
            print("y Alpha committed via", desc, y_state(fr),
                  flush=True)
            state = settle_y(pg, fr, desc)
            if y_committed(state):
                print("y Alpha persisted via", desc, state,
                      flush=True)
                return state
            # Committed then lost/not-committed in settle: do
            # not return it (CI 51725388624 / 51726750993 both
            # returned an uncommitted Y and Complete burned its
            # attempts clearing it). Clear any live chip so the
            # next opener starts empty, not toggling it.
            print("y Alpha via", desc, "did not persist committed;",
                  "clearing, next opener", state, flush=True)
            if y_is_alpha(y_state(fr)):
                clear_y(pg, fr)
            continue
        if y_is_alpha(y_state(fr)):
            print("y Alpha chip (opener reported miss)", desc,
                  y_state(fr), flush=True)
            if commit_y(pg, fr, desc + "-late"):
                state = settle_y(pg, fr, desc + "-late")
                if y_committed(state):
                    return state
            if y_is_alpha(y_state(fr)):
                clear_y(pg, fr)
            continue
        # Escape-reset only with no live chip to clear.
        try:
            pg.keyboard.press("Escape")
            pg.wait_for_timeout(600)
        except Exception:
            pass
    # Native <select> last resort (none seen in CI, cheap to try).
    out = select_by_option(fr, "Alpha", "y-select")
    if out and out.get("chosen") and y_is_alpha(y_state(fr)):
        print("y Alpha chip via native select", y_state(fr),
              flush=True)
        if commit_y(pg, fr, "native-select"):
            state = settle_y(pg, fr, "native-select")
            if y_committed(state):
                return state
    # Fix11 last resort: every selection method chipped Beta
    # but requiredError never cleared on blur (6/6 in
    # CI 51728209713). Re-pick once via the proven menu click
    # and, if the chip is clean (value='', menu closed) with
    # only the error still up, return it for complete_until_
    # saved's server-judged Complete test instead of clearing
    # it a seventh time -- the error appeared only after the
    # first Complete, so it may clear only on Complete
    # revalidation. A blocked Complete with the chip present
    # is logged there as form-state-empty evidence.
    try:
        if y_is_alpha(y_state(fr)):
            clear_y(pg, fr)
        log_y_dom(fr, "y-chip-fallback")
        click_marked("wrap2")
        pg.wait_for_timeout(900)
        if click_menu_alpha(pg, fr, "chip-fallback") \
                or y_is_alpha(y_state(fr)):
            commit_y(pg, fr, "chip-fallback")
            state = y_state(fr)
            if y_clean_chip(state):
                print("y CHIP-FALLBACK clean Alpha chip with "
                      "requiredError still up; returning for "
                      "Complete revalidation test", state,
                      flush=True)
                return state
    except Exception as e:
        print("y chip-fallback fail", str(e)[:1000], flush=True)
    log_y_dom(fr, "y-miss")
    dump_app(pg, "y-miss")
    raise RuntimeError("web gate: Y=Alpha not committed with "
                       "requiredError cleared (see Y-DOM dumps); "
                       f"last state {y_state(fr)}")


def validation_lines(pg):
    body = frame_body(app_frame(pg))
    return [ln.strip() for ln in body.splitlines()
            if any(s in ln.lower() for s in
                   ("required", "error", "mandatory",
                    "must be", "invalid"))][:20]


def complete_until_saved(pg):
    """Complete with Y=Alpha and prove it saved (Fix8).

    CI 51724055076 clicked Complete once, never checked whether
    it took, closed the browser, and polled an empty readback
    for 180s: the form was still open with 'This field is
    required' under Y, so nothing was ever POSTed. Now each
    attempt is judged by server state (COMPLETED via the scoped
    readback) plus the form's own validation lines; if Complete
    blocks again on mandatory Y, clear the chip and repick Alpha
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
                and not y_committed(y_state(fr)):
            # Fix9/Fix10: never click Complete on an empty or
            # filter-text mandatory Y (CI 51725388624 completed
            # 3x on empty Y; CI 51726750993 completed 3x with
            # value='Beta' filter + requiredError=True and the
            # click cleared Y). Fix11 exception: a CLEAN chip
            # (Alpha chip, value='', menu closed, only
            # requiredError up -- the Beta analogue was 6/6
            # in CI 51728209713, never Complete-tested) gets
            # the Complete click as the revalidation test,
            # judged by server state below;
            # the error first appeared after a Complete, so it
            # may be a submit-time snapshot. Empty/filter Y
            # still repicks and still refuses Complete.
            if y_clean_chip(y_state(fr)):
                print(f"complete2 attempt {attempt} clean Alpha "
                      "chip with requiredError still up; "
                      "Complete revalidation test (server "
                      "judges)", y_state(fr),
                      "validation", validation_lines(pg),
                      flush=True)
            else:
                print(f"complete2 attempt {attempt} Y not "
                      "committed at pre-state; "
                      "committing/repicking before Complete",
                      y_state(fr), flush=True)
                if not (y_is_alpha(y_state(fr))
                        and commit_y(pg, fr,
                                     f"complete2-{attempt}-pre")):
                    if y_is_alpha(y_state(fr)):
                        clear_y(pg, fr)
                    pick_y_alpha(pg, fr)
                fr = app_frame(pg)
                state = y_state(fr)
                print(f"complete2 attempt {attempt} post-repick",
                      state, flush=True)
                if not y_committed(state) \
                        and not y_clean_chip(state):
                    raise RuntimeError(
                        "web gate: Y=Alpha requiredError did not "
                        "clear before Complete; refusing to "
                        "click Complete on uncommitted Y: "
                        f"{state} "
                        f"validation={validation_lines(pg)}")
                if y_clean_chip(state) \
                        and not y_committed(state):
                    print(f"complete2 attempt {attempt} "
                          "post-repick clean chip, error up; "
                          "Complete revalidation test", state,
                          flush=True)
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
            if y_clean_chip(y_state(fr)) \
                    and y_state(fr).get("requiredError"):
                # Fix11 definitive negative: Complete blocked
                # with a clean Alpha chip present, after keyboard/
                # coordinate/mousedown/menu-click selections all
                # chipped without clearing the error. Form state
                # is empty despite the chip; repicking the same
                # ways cannot change it -- raise with evidence.
                raise RuntimeError(
                    "web gate: Complete blocked with clean "
                    "Y=Alpha chip present (form state empty "
                    "despite chip; all selection methods "
                    f"tried): {y_state(fr)} "
                    f"validation={validation_lines(pg)} "
                    f"server={last}")
            if y_state(fr).get("requiredError"):
                clear_y(pg, fr)
            pick_y_alpha(pg, app_frame(pg))
            pg.wait_for_timeout(1500)
            dump_app(pg, f"y-refilled-{attempt}")
    raise RuntimeError(
        "web gate: Complete with Y=Alpha never saved after 3 "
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


# ------------------------------------------------------------------
# Fix14: Tracker Capture (legacy dhis-web-tracker-capture) PRIMARY.
# AngularJS UI, unlike web Capture: dashboard widgets + timeline,
# "Add new" -> stage/date -> data-entry form; boolean/option fields
# may be native <select>, ui-select, or radio labels depending on
# build/render settings, and field edits autosave (an ACTIVE event
# on the server before Complete is expected, not a kill-check
# failure -- only COMPLETED without Y is). Complete buttons live
# in the data-entry widget; the Enrollment widget has its own
# Complete/Cancel, which must never be clicked here.
# ------------------------------------------------------------------


class TrackerFormNotReached(RuntimeError):
    """Tracker route/app/form unreachable before any event save.
    Only this (with no server event) may fall back to web Capture."""


def tracker_frame(pg):
    for fr in pg.frames:
        if "tracker-capture" in (fr.url or ""):
            return fr
    for fr in pg.frames:
        body = frame_body(fr)
        if "ParityStage77368" in body or "Parity Person 77368" in body:
            return fr
    return pg.main_frame


def tracker_wait(pg, tag, markers, timeout_s=30):
    t0 = time.time()
    while time.time() - t0 < timeout_s:
        fr = tracker_frame(pg)
        body = frame_body(fr)
        hit = [m for m in markers if m in body]
        if hit:
            print("tracker markers", tag, hit, "frame", fr.url,
                  flush=True)
            return fr
        pg.wait_for_timeout(2000)
    print("tracker markers NOT reached", tag, markers, "frames",
          [fr.url for fr in pg.frames], flush=True)
    dump_app(pg, tag + "-miss")
    return None


def tracker_mark_field(fr, label):
    """Mark the control in the label's own row/box.

    Tracker rows are label cell + control cell (or stacked divs);
    walk up from the smallest label element but stop before an
    ancestor spanning a second Parity77368 field, so a whole-form
    ancestor can never hand back another field's control.
    Control priority: native select > ui-select > text input."""
    return fr.evaluate("""(label) => {
      document.querySelectorAll(
          '[data-parity-tracker],[data-parity-tracker-box]')
        .forEach(e => { e.removeAttribute('data-parity-tracker');
                        e.removeAttribute(
                          'data-parity-tracker-box'); });
      const norm = s => (s || '').replace(/\\s+/g, ' ').trim();
      const visible = e => e.getClientRects().length > 0;
      const cands = [...document.querySelectorAll(
          'label,div,span,p,td,th')]
        .filter(e => visible(e)
          && norm(e.textContent).startsWith(label))
        .sort((a, b) => a.querySelectorAll('*').length
                        - b.querySelectorAll('*').length);
      const fieldRe = /Parity77368 (X trigger|Y choice|[PQRS TUVW] note|A[12] note)/g;
      for (const lab of cands) {
        let box = lab;
        for (let i = 0; i < 8 && box; i++, box = box.parentElement) {
          const fields = new Set(norm(box.textContent)
            .match(fieldRe) || []);
          if (fields.size > 1) break;
          const pick = sel => [...box.querySelectorAll(sel)]
            .find(e => visible(e) || e.tagName === 'SELECT');
          const el = pick('select')
            || pick('.ui-select-container, [class*="ui-select"]')
            || [...box.querySelectorAll('input,textarea')]
                 .find(e => !['hidden','checkbox','radio','file',
                              'submit','button'].includes(e.type)
                       && (visible(e) || e.type === 'text'));
          if (!el) continue;
          el.setAttribute('data-parity-tracker', 'control');
          box.setAttribute('data-parity-tracker-box', '1');
          const selOpt = el.tagName === 'SELECT'
            && el.selectedIndex >= 0
            ? el.options[el.selectedIndex].text : '';
          return {label, labelText: norm(lab.textContent),
                  mandatory: norm(lab.textContent).includes('*')
                    || norm(box.textContent)
                         .startsWith(label + ' *')
                    || norm(box.textContent)
                         .startsWith(label + '*'),
                  tag: el.tagName, id: el.id || '',
                  cls: norm(el.className).slice(0, 120),
                  type: el.type || '',
                  disabled: !!el.disabled,
                  readOnly: !!el.readOnly,
                  value: el.value !== undefined
                    ? String(el.value).slice(0, 60) : '',
                  selectedText: norm(selOpt),
                  text: norm(el.textContent).slice(0, 120),
                  boxText: norm(box.textContent).slice(0, 200),
                  options: el.tagName === 'SELECT'
                    ? [...el.options].map(o => ({
                        text: norm(o.text), value: o.value}))
                    : []};
        }
      }
      return null;
    }""", label)


def tracker_field_state(fr, label):
    info = tracker_mark_field(fr, label)
    print("tracker field", label, info, flush=True)
    return info


def tracker_choice_verified(info, choice):
    if not info:
        return False
    vals = [info.get("selectedText") or "", info.get("text") or "",
            info.get("value") or ""]
    if choice == "No":
        return any(v.strip() in ("No", "false", "False")
                   for v in vals) \
            or (info.get("boxText") or "").strip().endswith("No")
    return any(v.strip() in (choice, choice.upper())
               or v.strip().startswith(choice + " ")
               for v in vals)


def tracker_click_option(pg, fr, choice, tag):
    """Click an exact choice in an open ui-select/dropdown menu."""
    for sel in (".ui-select-choices-row", ".ui-select-choices li",
                "[role='option']", ".dropdown-menu li",
                ".dropdown-menu a", "li"):
        loc = fr.locator(sel)
        try:
            n = loc.count()
        except Exception:
            continue
        for i in range(min(n, 30)):
            try:
                el = loc.nth(i)
                if not el.is_visible():
                    continue
                if (el.inner_text(timeout=1500) or "").strip() \
                        != choice:
                    continue
                el.click(timeout=4000)
                print("tracker option clicked", tag, sel, i,
                      choice, flush=True)
                pg.wait_for_timeout(1200)
                return True
            except Exception as e:
                print("tracker option click fail", tag, sel, i,
                      str(e).splitlines()[0][:200], flush=True)
    print("tracker option not found", tag, choice, flush=True)
    return False


def tracker_choose(pg, fr, label, choice, tag):
    """Set a boolean/option field to choice, verified by the
    control actually reading choice afterwards (a click that did
    not throw is not a pick -- the Capture chip lesson)."""
    info = tracker_field_state(fr, label)
    if not info:
        raise RuntimeError(f"tracker field not found {label}")
    if tracker_choice_verified(info, choice):
        print("tracker already", tag, label, choice, flush=True)
        return info
    # 1) native <select>: label, then value spellings.
    if info.get("tag") == "SELECT":
        loc = fr.locator("[data-parity-tracker='control']").first
        for kwargs in ({"label": choice},
                       {"value": choice},
                       {"value": choice.upper()},
                       {"value": "false" if choice == "No"
                        else "true"}):
            try:
                loc.select_option(timeout=4000, **kwargs)
                print("tracker select_option", tag, kwargs,
                      flush=True)
                break
            except Exception as e:
                print("tracker select_option fail", tag, kwargs,
                      str(e).splitlines()[0][:200], flush=True)
        pg.wait_for_timeout(1200)
    else:
        # 2) radio/checkbox label inside the field box.
        box = fr.locator("[data-parity-tracker-box='1']").first
        clicked = False
        try:
            lab = box.get_by_text(choice, exact=True)
            if lab.count() and lab.first.is_visible():
                lab.first.click(timeout=3000)
                clicked = True
                print("tracker radio/label clicked", tag, choice,
                      flush=True)
                pg.wait_for_timeout(1200)
        except Exception as e:
            print("tracker label click fail", tag,
                  str(e).splitlines()[0][:200], flush=True)
        # 3) ui-select/custom dropdown: open control, click the
        # exact menu option; type-to-filter only if no menu.
        if not clicked or not tracker_choice_verified(
                tracker_mark_field(fr, label), choice):
            tracker_mark_field(fr, label)
            loc = fr.locator(
                "[data-parity-tracker='control']").first
            try:
                loc.scroll_into_view_if_needed(timeout=3000)
                loc.click(timeout=4000)
                print("tracker control opened", tag, label,
                      flush=True)
            except Exception as e:
                print("tracker control click fail", tag,
                      str(e)[:500], flush=True)
            pg.wait_for_timeout(1200)
            dump_app(pg, tag + "-menu")
            if not tracker_click_option(pg, fr, choice, tag):
                # Filter typing into the ui-select search input.
                try:
                    search = fr.locator(
                        "input.ui-select-search:visible, "
                        "[data-parity-tracker='control'] "
                        "input:visible").first
                    if search.count():
                        search.fill(choice, timeout=3000)
                        pg.wait_for_timeout(1000)
                        tracker_click_option(pg, fr, choice,
                                             tag + "-filter")
                except Exception as e:
                    print("tracker filter fail", tag,
                          str(e).splitlines()[0][:200],
                          flush=True)
    for _ in range(10):  # rules/autosave re-render async
        info = tracker_mark_field(fr, label)
        if tracker_choice_verified(info, choice):
            print("tracker choice verified", tag, label, choice,
                  info, flush=True)
            return info
        pg.wait_for_timeout(1000)
    dump_app(pg, tag + "-unverified")
    raise RuntimeError(f"tracker gate: {label}={choice} not "
                       f"verified, last state {info}")


def tracker_fill(pg, fr, label, val, tag):
    info = tracker_field_state(fr, label)
    if not info:
        raise RuntimeError(f"tracker field not found {label}")
    if info.get("tag") == "SELECT" \
            or "ui-select" in (info.get("cls") or ""):
        return tracker_choose(pg, fr, label, val, tag)
    loc = fr.locator("[data-parity-tracker='control']").first
    loc.scroll_into_view_if_needed(timeout=3000)
    loc.fill(val, timeout=4000)
    loc.press("Tab", timeout=2000)  # blur: AngularJS save/validate
    pg.wait_for_timeout(800)
    got = loc.input_value(timeout=2000)
    print("tracker filled", tag, label, "readback", repr(got),
          flush=True)
    if got != val:
        raise RuntimeError(f"tracker field {label} readback "
                           f"{got!r} != {val!r}")
    return info


def tracker_date(pg, fr, tag):
    """Event/report date: keep a prefilled date, fill today into
    an empty enabled eventDate/report-date input only (Fix15:
    never the disabled empty dueDate). In Tracker Capture
    specifying the date can create/autosave the event."""
    fill_date_if_empty(fr, tag, strict_report=True)
    for label in ("Event date", "Report date", "Date of event"):
        info = tracker_mark_field(fr, label)
        if info and (info.get("disabled") or info.get("readOnly")):
            print("tracker date skip disabled/readonly", tag,
                  label, info, flush=True)
            continue
        if info and info.get("tag") in ("INPUT", "TEXTAREA") \
                and not (info.get("value") or "").strip():
            today = datetime.date.today().isoformat()
            loc = fr.locator(
                "[data-parity-tracker='control']").first
            try:
                loc.fill(today, timeout=4000)
                loc.press("Tab", timeout=2000)
                pg.wait_for_timeout(1000)
                print("tracker date filled", tag, label, today,
                      flush=True)
            except Exception as e:
                print("tracker date fill fail", tag, label,
                      str(e).splitlines()[0][:200], flush=True)
            return


def tracker_x_no(pg, fr):
    """X=No via the JS/coords ladder, verified: No checked AND
    Y mandatory + visible. select_x_no gates on the x_no_state
    marker ("Y choice *"); if that detector misses Tracker's
    marker rendering, the tracker field detector may still
    verify mandatory -- but No-checked alone never passes."""
    state = x_no_state(fr)
    print("tracker x-no radio probe", state, flush=True)
    verified = False
    if state.get("found"):
        try:
            select_x_no(pg, fr)  # JS/coords ladder + verified gate
            verified = True
        except RuntimeError as e:
            state = x_no_state(fr)
            y = tracker_mark_field(fr, "Parity77368 Y choice")
            print("tracker select_x_no gate miss; rechecking "
                  "checked + Y mandatory/visible:", e, state, y,
                  flush=True)
            if not (state.get("noChecked")
                    and state.get("yesChecked") is not True
                    and state.get("yVisible")
                    and y and y.get("mandatory")):
                raise
            verified = True
    else:
        tracker_choose(pg, fr, "Parity77368 X trigger", "No",
                       "tracker-x")
    for _ in range(15):
        y = tracker_mark_field(fr, "Parity77368 Y choice")
        state = x_no_state(fr)
        print("tracker Y after X=No", y, state, flush=True)
        if y and (verified or _x_no_verified(state)
                  or (state.get("noChecked") and y.get("mandatory")
                      and state.get("yVisible"))):
            print("tracker x-no verified (No checked, Y "
                  "mandatory visible):", state, y, flush=True)
            return y
        pg.wait_for_timeout(1000)
    dump_app(pg, "tracker-y-absent")
    raise RuntimeError("tracker gate: X=No / Y mandatory-visible "
                       "not verified after X=No (same failure "
                       "shape as web Capture 2.42.7.1)")


def tracker_complete(pg, fr, tag):
    """Click the EVENT form's complete action, never the
    Enrollment widget's Complete. Preference Complete and exit >
    Complete > Save and complete > Complete event; plain Save is
    not a complete attempt. Handles schedule-new-event (No) and
    validation (OK/Close) modals."""
    for scroll in (False, True):
        if scroll:
            try:
                fr.evaluate(
                    "() => window.scrollTo(0, "
                    "document.body.scrollHeight)")
                pg.wait_for_timeout(800)
            except Exception:
                pass
        marked = fr.evaluate("""() => {
          document.querySelectorAll('[data-parity-tracker-btn]')
            .forEach(e => e.removeAttribute(
              'data-parity-tracker-btn'));
          const norm = s => (s || '').replace(/\\s+/g, ' ').trim();
          const pref = ['Complete and exit', 'Complete',
                        'Save and complete', 'Complete event',
                        'Complete and save'];
          const btns = [...document.querySelectorAll(
              'button, a.btn, input[type=button], '
              + 'input[type=submit], [role=button]')]
            .filter(e => e.getClientRects().length
              && pref.includes(norm(e.textContent || e.value)));
          const inEnrollment = e => {
            for (let b = e.parentElement, i = 0;
                 b && i < 8; b = b.parentElement, i++) {
              const idCls = (b.id || '') + ' '
                + (typeof b.className === 'string'
                   ? b.className : '');
              if (/enrollment/i.test(idCls)) return true;
              const t = norm(b.textContent);
              if (/^Enrollment\\b/.test(t)
                  && !t.includes('Parity77368 X trigger'))
                return true;
            }
            return false;
          };
          const seen = btns.map(e => ({
            text: norm(e.textContent || e.value),
            enrollment: inEnrollment(e)}));
          for (const want of pref) {
            const el = btns.find(e =>
              norm(e.textContent || e.value) === want
              && !inEnrollment(e));
            if (el) {
              el.setAttribute('data-parity-tracker-btn', '1');
              return {clicked: want, seen};
            }
          }
          return {clicked: null, seen};
        }""")
        print("tracker complete probe", tag, marked, flush=True)
        if marked.get("clicked"):
            fr.locator("[data-parity-tracker-btn='1']").first \
                .click(timeout=5000)
            print("tracker complete clicked", tag,
                  marked["clicked"], flush=True)
            pg.wait_for_timeout(3500)
            dump_app(pg, tag + "-after")
            body = frame_body(tracker_frame(pg))
            low = body.lower()
            if "schedule" in low and "new event" in low:
                # Post-complete prompt: do NOT create another.
                click_exact(tracker_frame(pg), ["No"],
                            tag + "-no-schedule")
                pg.wait_for_timeout(2000)
            elif any(s in low for s in
                     ("mandatory", "required", "please fill",
                      "validation")):
                # Blocked-validation alert: dismiss, stay on form.
                click_exact(tracker_frame(pg),
                            ["OK", "Close", "Dismiss"],
                            tag + "-validation-ok")
                pg.wait_for_timeout(1500)
            elif "are you sure" in low:
                click_exact(tracker_frame(pg),
                            ["Yes", "Complete", "OK"],
                            tag + "-confirm")
                pg.wait_for_timeout(3000)
            dump_app(pg, tag + "-settled")
            return marked["clicked"]
    dump_app(pg, tag + "-miss")
    raise RuntimeError(f"tracker gate: no event Complete button "
                       f"({tag}); see complete probe/dumps")


def _tracker_show_new_menu(pg, fr, tag):
    """Click the dashboard's new-event icon, if present.

    CI 51748465873 (core 2.41.10.1): the dashboard has no
    visible "Add new" text at all -- Timeline/Data Entry shows
    "No event exists" and an icon-only button titled "Show new
    event menu". The exact-text locators only found the hidden
    menu markup and timed out. Prefer the evidenced icon; the
    caller keeps the text labels as a fallback for other builds.
    It is a toggle, so callers must not click it while the menu
    ("New event / <stage> / Add | Schedule | Referral") is open.
    """
    marked = fr.evaluate("""() => {
      document.querySelectorAll('[data-parity-tracker-btn]')
        .forEach(e => e.removeAttribute(
          'data-parity-tracker-btn'));
      const el = [...document.querySelectorAll(
          'button, a, [role=button]')]
        .find(e => e.getClientRects().length
          && ((e.title || '').trim() === 'Show new event menu'
            || (e.getAttribute('aria-label') || '').trim()
               === 'Show new event menu'));
      if (!el) return null;
      el.setAttribute('data-parity-tracker-btn', '1');
      return {title: el.title || '',
              aria: el.getAttribute('aria-label') || ''};
    }""")
    print("tracker add-icon probe", tag, marked, flush=True)
    if not marked:
        return False
    fr.locator("[data-parity-tracker-btn='1']").first \
        .click(timeout=4000)
    print("tracker add-icon clicked", tag, flush=True)
    pg.wait_for_timeout(1500)
    return True


def _tracker_new_probe(fr):
    """Mark the ONE next control in the new-event flow, scoped.

    CI 51748465873 root cause: clicking the icon opened an
    inline menu, not a modal -- body "New event /
    ParityStage77368 / Add | Schedule | Referral" (final DOM
    dump). The old loop treated any "New event" body as a
    modal and page-wide click_exact(["Create", "OK", "Add",
    "Save"]) hit the first exact "Add" button on the dashboard
    (Notes/Relationships widget), raising the blocking error
    dialog "Please add some text / Close". Every later click
    (Add, stage text) then timed out behind that dialog for
    19 iterations; the menu's own Add was never clicked.

    So: never page-wide "Add"/"OK" here. Priority is
    (1) a visible dialog's empty date, then its exact
    Create/Add/Save/OK confirm -- scoped inside the dialog;
    (2) the stage row's exact "Add" -- an "Add" whose smallest
    qualifying ancestor names ParityStage77368 plus Schedule/
    Referral and not Notes/Relationships; (3) page-wide exact
    Create/Save only (no dashboard widget carries those).
    Returns diagnostics (dialog text/buttons, Add contexts) so
    a miss is debuggable from the log alone.
    """
    return fr.evaluate("""() => {
      document.querySelectorAll(
          '[data-parity-tracker-btn],[data-parity-tracker-date]')
        .forEach(e => { e.removeAttribute(
                          'data-parity-tracker-btn');
                        e.removeAttribute(
                          'data-parity-tracker-date'); });
      const norm = s => (s || '').replace(/\\s+/g, ' ').trim();
      const visible = e => {
        if (!e.getClientRects().length) return false;
        const st = getComputedStyle(e);
        return st.display !== 'none'
          && st.visibility !== 'hidden';
      };
      const clickable = root => [...root.querySelectorAll(
          'button, a, [role=button], input[type=button], '
          + 'input[type=submit]')].filter(visible);
      const exactIn = (root, lab) => clickable(root).find(e =>
        norm(e.textContent || e.value) === lab);
      // Fix15 (CI 51752298139): only an enabled, editable
      // eventDate/report-date input may be marked. The form's
      // empty dueDate is disabled once eventDate is set (and
      // is never ours to fill); enrollmentDate likewise.
      // Inside this dialog -- already scoped to "Add new
      // event ... Report date" -- an unnamed date-shaped
      // input is that report date; a named non-report date
      // (dueDate etc.) is not.
      const dateIdent = e => [(e.name || ''), (e.id || ''),
        e.getAttribute('aria-label') || '',
        e.getAttribute('ng-model') || ''].join(' ');
      const emptyDateIn = root =>
        [...root.querySelectorAll('input')].find(e =>
          visible(e) && !(e.value || '').trim()
          && !e.disabled && !e.readOnly
          && e.getAttribute('aria-disabled') !== 'true'
          && !/dueDate|enrollmentDate/i.test(dateIdent(e))
          && (/eventDate|report[ _-]?date/i.test(dateIdent(e))
              || (!/date/i.test(dateIdent(e))
                  && (e.type === 'date'
                      || /yyyy-mm-dd/i.test(
                           e.placeholder || '')))));
      // (1) Visible new-event dialog: date first, then confirm.
      const dialogs = [...document.querySelectorAll(
          '[role=dialog], [role=alertdialog], .modal, '
          + '[class*="modal"], [class*="dialog"]')]
        .filter(e => visible(e)
          && /new event|add new event|event date|report date|ParityStage77368/i
               .test(norm(e.textContent))
          && !/please add some text/i.test(norm(e.textContent)))
        .sort((a, b) => norm(a.textContent).length
                        - norm(b.textContent).length);
      for (const dlg of dialogs) {
        const info = {
          dialog: norm(dlg.textContent).slice(0, 240),
          dateInputs: [...dlg.querySelectorAll('input')]
            .filter(e => /date/i.test(dateIdent(e))
              || /yyyy-mm-dd/i.test(e.placeholder || ''))
            .map(e => ({name: e.name || '', id: e.id || '',
                        value: e.value || '',
                        disabled: !!e.disabled,
                        readOnly: !!e.readOnly})).slice(0, 8),
          buttons: clickable(dlg)
            .map(e => norm(e.textContent || e.value))
            .filter(t => t).slice(0, 12)};
        const date = emptyDateIn(dlg);
        if (date) {
          date.setAttribute('data-parity-tracker-date', '1');
          return {kind: 'dialog-date', ...info};
        }
        for (const lab of ['Create', 'Add', 'Save', 'OK']) {
          const el = exactIn(dlg, lab);
          if (el) {
            el.setAttribute('data-parity-tracker-btn', '1');
            return {kind: 'dialog-confirm', label: lab, ...info};
          }
        }
      }
      // (2) Stage-row Add in the inline new-event menu.
      const adds = clickable(document)
        .filter(e => norm(e.textContent || e.value) === 'Add');
      const contexts = [];
      const cands = [];
      for (const el of adds) {
        for (let anc = el.parentElement, d = 0;
             anc && d < 7; anc = anc.parentElement, d++) {
          const t = norm(anc.textContent);
          if (!t.includes('ParityStage77368')
              || !/Schedule|Referral/.test(t)) continue;
          contexts.push(t.slice(0, 160));
          if (!/Notes|Relationships/.test(t)) {
            cands.push({el, len: t.length,
                        context: t.slice(0, 160)});
          }
          break;  // higher ancestors only add widget text
        }
      }
      if (cands.length) {
        cands.sort((a, b) => a.len - b.len);
        cands[0].el.setAttribute('data-parity-tracker-btn', '1');
        return {kind: 'stage-add', label: 'Add',
                context: cands[0].context, contexts};
      }
      // (3) Unclassed modal: Create/Save page-wide, never Add.
      for (const lab of ['Create', 'Save']) {
        const el = exactIn(document, lab);
        if (el) {
          el.setAttribute('data-parity-tracker-btn', '1');
          return {kind: 'page-confirm', label: lab, contexts};
        }
      }
      return {kind: null, contexts,
              dialogs: dialogs.map(d =>
                norm(d.textContent).slice(0, 160))};
    }""")


def _tracker_fill_marked_date(pg, fr, tag):
    """Fill today into the probe-marked empty event-date input.

    Scoped on purpose: fill_date_if_empty/tracker_date took the
    first visible yyyy-mm-dd input, which on this dashboard is
    the prefilled enrollmentDate (CI 51748465873 date probes
    read 2026-12-25 while no event existed) -- a no-op that
    would also mask an empty event/report date on the form.

    Fix15 (CI 51752298139): re-check the marked input here too.
    A disabled/readonly or dueDate/enrollmentDate mark is
    skipped and logged, never filled -- filling the disabled
    empty dueDate timed out and crashed the arm after the form
    had been reached. Returns True only on an actual fill.
    """
    state = fr.evaluate("""() => {
      const el = document.querySelector(
        '[data-parity-tracker-date="1"]');
      if (!el) return null;
      return {name: el.name || '', id: el.id || '',
              value: el.value || '',
              disabled: !!el.disabled, readOnly: !!el.readOnly,
              ariaDisabled: el.getAttribute('aria-disabled'),
              ngModel: el.getAttribute('ng-model') || ''};
    }""")
    ident = " ".join(str(state.get(k) or "") for k in
                     ("name", "id", "ngModel")) if state else ""
    if not state or state.get("disabled") \
            or state.get("readOnly") \
            or state.get("ariaDisabled") == "true" \
            or "dueDate" in ident or "enrollmentDate" in ident:
        print("tracker event date skip (not an enabled "
              "event/report date)", tag, state, flush=True)
        return False
    if (state.get("value") or "").strip():
        print("tracker event date already filled, skip", tag,
              state, flush=True)
        return False
    today = datetime.date.today().isoformat()
    loc = fr.locator("[data-parity-tracker-date='1']").first
    try:
        loc.fill(today, timeout=4000)
        loc.press("Tab", timeout=2000)
    except Exception as e:
        # Became disabled/covered between mark and fill: log
        # and let the caller's probe/Complete gate judge,
        # instead of crashing the arm (CI 51752298139).
        print("tracker event date fill fail, skipping", tag,
              state, str(e).splitlines()[0][:200], flush=True)
        return False
    pg.wait_for_timeout(1000)
    print("tracker event date filled", tag, today, flush=True)
    return True


def tracker_new_event(pg, fr):
    """Dashboard -> new ParityStage77368 event form (X trigger).

    2.41.10.1 flow (CI 51748465873): icon "Show new event
    menu" -> inline menu "New event / ParityStage77368 /
    Add | Schedule | Referral" -> that row's Add -> event form
    (possibly via a stage/date dialog). See _tracker_new_probe
    for why the old modal/Create/Add page-wide loop could
    never get there.
    """
    if "X trigger" in frame_body(fr):
        return fr
    clicked = _tracker_show_new_menu(pg, fr, "tracker-add-icon")
    if not clicked:
        clicked = click_exact(
            fr, ["Add new", "Add New", "Add new event",
                 "New event", "Add event", "Add Event"],
            "tracker-add-new")
    if not clicked:
        # Stage row first, then its Add new / plus control.
        click_exact(fr, ["ParityStage77368"], "tracker-stage")
        pg.wait_for_timeout(1500)
        fr = tracker_frame(pg)
        clicked = click_exact(
            fr, ["Add new", "Add new event", "New event",
                 "Add event", "+"], "tracker-add-new2")
    if not clicked:
        dump_app(pg, "tracker-add-miss")
        raise TrackerFormNotReached(
            "tracker dashboard reached but no Add new / stage / "
            "plus control for a new event; see DOM dumps")
    reopens = 0
    clicks = {}
    click_fails = 0
    for i in range(24):
        pg.wait_for_timeout(1500)
        fr = tracker_frame(pg)
        body = frame_body(fr)
        if i == 0:
            dump_app(pg, "tracker-new-menu")
        if "X trigger" in body:
            print("tracker event form reached", flush=True)
            dump_app(pg, "tracker-form")
            # Empty enabled event/report date only (Fix15,
            # CI 51752298139: this scan marked the empty
            # DISABLED dueDate -- eventDate was prefilled --
            # and the fill crashed). Never dueDate/
            # enrollmentDate, never disabled/readonly, and an
            # unnamed date input on the form is not enough:
            # only eventDate/report-date identity qualifies.
            marked = fr.evaluate("""() => {
              document.querySelectorAll(
                  '[data-parity-tracker-date]')
                .forEach(e => e.removeAttribute(
                  'data-parity-tracker-date'));
              const ident = e => [(e.name || ''), (e.id || ''),
                e.getAttribute('aria-label') || '',
                e.getAttribute('ng-model') || ''].join(' ');
              const dateInputs = [...document
                  .querySelectorAll('input')]
                .filter(e => /date/i.test(ident(e))
                  || /yyyy-mm-dd/i.test(e.placeholder || ''))
                .map(e => ({name: e.name || '',
                            id: e.id || '',
                            value: e.value || '',
                            disabled: !!e.disabled,
                            readOnly: !!e.readOnly}))
                .slice(0, 12);
              const el = [...document.querySelectorAll('input')]
                .find(e => e.getClientRects().length
                  && !(e.value || '').trim()
                  && !e.disabled && !e.readOnly
                  && e.getAttribute('aria-disabled') !== 'true'
                  && !/dueDate|enrollmentDate/i.test(ident(e))
                  && /eventDate|report[ _-]?date/i
                       .test(ident(e)));
              if (!el) return {eligible: null, dateInputs};
              el.setAttribute('data-parity-tracker-date', '1');
              return {eligible: {name: el.name || '',
                                 id: el.id || '',
                                 disabled: !!el.disabled,
                                 readOnly: !!el.readOnly},
                      dateInputs};
            }""")
            print("tracker event-date probe", marked, flush=True)
            if marked and marked.get("eligible"):
                _tracker_fill_marked_date(
                    pg, fr, "tracker-event-date")
            return tracker_frame(pg)
        if "Please add some text" in body:
            # Notes-widget error dialog (the old loop's trap):
            # it blocks every click behind it, so dismiss and
            # re-probe; the menu was still open behind it in
            # the CI dump, and the reopen path covers it not
            # being so. Never retry clicks through it.
            print("tracker dismissing notes error dialog",
                  flush=True)
            dump_app(pg, "tracker-notes-error")
            click_exact(fr, ["Close", "OK"],
                        "tracker-notes-error-close")
            continue
        # Stage picker: native select with the stage option.
        picked = fr.evaluate("""() => {
          for (const s of document.querySelectorAll('select')) {
            const o = [...s.options].find(o =>
              o.text.trim() === 'ParityStage77368');
            if (o && s.value !== o.value) {
              s.value = o.value;
              s.dispatchEvent(new Event('change',
                {bubbles: true}));
              return o.value;
            }
          }
          return null;
        }""")
        if picked:
            print("tracker stage select set", picked, flush=True)
            continue
        probe = _tracker_new_probe(fr)
        print("tracker new-event probe", i, probe, flush=True)
        kind = probe.get("kind")
        if kind == "dialog-date":
            _tracker_fill_marked_date(
                pg, fr, f"tracker-new-date-{i}")
            continue
        if kind in ("stage-add", "dialog-confirm",
                    "page-confirm"):
            if clicks.get(kind, 0) >= 3:
                print("tracker new-event click cap", kind,
                      "waiting for form/dialog instead",
                      flush=True)
                continue
            clicks[kind] = clicks.get(kind, 0) + 1
            try:
                fr.locator(
                    "[data-parity-tracker-btn='1']").first \
                    .click(timeout=5000)
                print("tracker new-event clicked", kind,
                      probe.get("label"), flush=True)
            except Exception as e:
                # Scoped element, so a JS click cannot land on
                # a sibling widget; use it only if Playwright
                # actionability (overlay/sticky header) fails.
                print("tracker new-event click fail", kind,
                      str(e).splitlines()[0][:200],
                      "trying JS click", flush=True)
                try:
                    fr.evaluate("""() => {
                      const el = document.querySelector(
                        '[data-parity-tracker-btn="1"]');
                      if (!el) throw new Error('mark lost');
                      el.click();
                    }""")
                    print("tracker new-event JS clicked", kind,
                          flush=True)
                except Exception as e2:
                    click_fails += 1
                    print("tracker new-event JS click fail",
                          kind,
                          str(e2).splitlines()[0][:200],
                          flush=True)
                    if click_fails >= 3:
                        break
            pg.wait_for_timeout(2500)
            continue
        # Nothing actionable: menu closed (or never opened) ->
        # reopen via the icon, capped. If the menu IS open but
        # its Add was not scoped, do not toggle it shut; dump
        # once for the probe contexts and keep waiting.
        if "New event" not in body and reopens < 3:
            reopens += 1
            if _tracker_show_new_menu(
                    pg, fr, f"tracker-reopen-{reopens}"):
                continue
        elif i == 2:
            dump_app(pg, "tracker-new-menu-stuck")
    dump_app(pg, "tracker-form-miss")
    raise TrackerFormNotReached(
        "tracker Add new clicked but event form (X trigger) "
        "never rendered; see DOM dumps")


def open_tracker_form(pg):
    """Probe tracker routes; return event-form frame or raise
    TrackerFormNotReached with status/marker evidence."""
    print("TRACKER PRIMARY: probing dhis-web-tracker-capture "
          "(web Capture is fallback only)", flush=True)
    errors = []
    for name, url in TRACKER_ROUTES:
        print("tracker route", name, url, flush=True)
        status = None
        try:
            resp = pg.goto(url, wait_until="domcontentloaded",
                           timeout=120000)
            status = resp.status if resp else None
        except Exception as e:
            errors.append(f"{name}: goto {e}")
            print("tracker goto fail", name,
                  str(e).splitlines()[0][:300], flush=True)
            continue
        print("tracker route HTTP status", name, status,
              "final URL", pg.url, flush=True)
        if status and status >= 400:
            dump_app(pg, name + "-http-error")
            errors.append(f"{name}: HTTP {status}")
            # App path itself absent (expected on stock v42 per
            # DHIS2 docs): sibling routes share the path, stop.
            break
        fr = tracker_wait(
            pg, name,
            ["X trigger", "Parity Person 77368",
             "ParityStage77368", "Parity77368"],
            timeout_s=30)
        if fr is None:
            errors.append(f"{name}: no dashboard markers "
                          f"(status {status})")
            continue
        if name == "tracker-home" \
                and "Parity Person 77368" not in frame_body(fr):
            # OU/program/TEI pickers on the search home page.
            for lab in ("ParityOrg77368", "Parity77368",
                        "Parity Person 77368"):
                click_exact(tracker_frame(pg), [lab],
                            "tracker-home-" + lab)
                pg.wait_for_timeout(2000)
            fr = tracker_wait(
                pg, name + "-dashboard",
                ["X trigger", "Parity Person 77368",
                 "ParityStage77368"], timeout_s=30)
            if fr is None:
                errors.append("tracker-home: dashboard not "
                              "reached via OU/program/TEI")
                continue
        dump_app(pg, name + "-dashboard")
        return tracker_new_event(pg, fr)
    raise TrackerFormNotReached(
        "Tracker Capture unreachable: " + "; ".join(errors)
        + " (DHIS2 docs: Tracker Capture removed in v42, last "
          "bundled v41 -- stock 2.42.4 may not ship it)")


def tracker_reopen_event(pg):
    """Form exited uncompleted (ACTIVE autosave): reopen the
    existing event from the dashboard, never Add new a second."""
    print("tracker form exited uncompleted; reopening existing "
          "event from dashboard", flush=True)
    pg.goto(TRACKER_ROUTES[0][1], wait_until="domcontentloaded",
            timeout=120000)
    fr = tracker_wait(pg, "tracker-reopen",
                      ["ParityStage77368", "Parity Person 77368"],
                      timeout_s=30)
    if fr is None:
        raise RuntimeError("tracker gate: dashboard not reached "
                           "to reopen uncompleted event")
    for lab in ("ParityStage77368",):
        click_exact(fr, [lab], "tracker-reopen-stage")
        pg.wait_for_timeout(2000)
        fr = tracker_wait(pg, "tracker-reopen-form",
                          ["X trigger"], timeout_s=15)
        if fr is not None:
            return fr
        fr = tracker_frame(pg)
    dump_app(pg, "tracker-reopen-miss")
    raise RuntimeError("tracker gate: could not reopen existing "
                       "uncompleted event to fill Y")


def run_tracker(pg):
    """Tracker-primary oracle: same goal/kill-check as Capture.
    X=No + T/U/V/W/A1/A2, Complete blocked on mandatory Y,
    Y=Alpha, Complete, server readback = right value."""
    print("=== WEBSITE ORACLE ROUTE: TRACKER CAPTURE PRIMARY ===",
          flush=True)
    fr = open_tracker_form(pg)
    tracker_date(pg, fr, "tracker-date")
    tracker_x_no(pg, fr)
    pg.wait_for_timeout(1500)
    dump_app(pg, "tracker-x-answered")
    for _k, lab, val in FILL:
        tracker_fill(pg, fr, lab, val, "tracker-" + lab)
    dump_app(pg, "tracker-before-complete")
    tracker_complete(pg, fr, "tracker-complete")
    mid = get()
    print("tracker after attempt without Y (must NOT be "
          "COMPLETED with y=null; ACTIVE autosave is OK):", mid,
          "validation", validation_lines(pg), flush=True)
    json.dump({"mid": mid, "route": "tracker-capture"},
              open(f"{EVID}/website-mid.json", "w"), indent=2)
    if mid["status"] == "COMPLETED" and mid["y"] is None:
        raise RuntimeError(
            "WEBSITE KILL-CHECK FAILED (tracker): completed "
            "without mandatory Y; no valid oracle on this shape")
    if mid["status"] == "COMPLETED":
        raise RuntimeError(
            f"tracker gate: COMPLETED before Y was filled: {mid}")
    fr = tracker_frame(pg)
    if "X trigger" not in frame_body(fr):
        fr = tracker_reopen_event(pg)
    tracker_choose(pg, fr, "Parity77368 Y choice", "Alpha",
                   "tracker-y")
    pg.wait_for_timeout(1500)
    dump_app(pg, "tracker-y-filled")
    print("tracker server state after Y=Alpha (autosave may "
          "already show y=ALPHA ACTIVE):", get(), flush=True)
    right = {"x": False, "y": "ALPHA", "status": "COMPLETED",
             **{k: v for k, _lab, v in FILL}}
    last = None
    for attempt in (1, 2):
        tracker_complete(pg, tracker_frame(pg),
                         f"tracker-complete2-{attempt}")
        for _ in range(8):  # ~40s for the save to land
            last = get()
            print(f"tracker complete2 attempt {attempt} server",
                  last, flush=True)
            if last == right:
                print("TRACKER ORACLE READBACK RIGHT:", last,
                      flush=True)
                return last
            if last["status"] == "COMPLETED":
                break
            pg.wait_for_timeout(5000)
        if last and last["status"] == "COMPLETED":
            raise RuntimeError(
                f"tracker gate: COMPLETED but readback != right "
                f"{right}: {last}")
        body = frame_body(tracker_frame(pg))
        print(f"tracker complete2 attempt {attempt} not saved; "
              "form_still_open", "X trigger" in body,
              "validation", validation_lines(pg), flush=True)
        if "X trigger" not in body:
            break  # outer wait_event keeps polling server
    print("tracker final poll before outer wait_event:", last,
          "expected right", right, flush=True)
    return last




def run_capture(pg):
    """Web Capture FALLBACK (Fix14): only when Tracker Capture
    is unreachable before any event save. Known-broken on
    2.42.4 (Alpha chip never clears Y required, variant A+B);
    kept so a tracker-absent run still produces the Capture
    evidence instead of no oracle attempt at all."""
    print("=== WEBSITE ORACLE ROUTE: WEB CAPTURE FALLBACK ===",
          flush=True)
    fr = open_event_form(pg)
    if fr is None:
        raise RuntimeError(
            "web gate: event form (X trigger) not reached via "
            "shell=false event-new/dashboard/home routes; see "
            "per-frame DOM dumps + console log")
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
    # Blocked as expected: fill Y=Alpha, complete again.
    # CI 51722875438: plain click on input#DE_Y timed out, no
    # Beta option ever rendered. pick_y_alpha logs the DOM
    # around Y, opens the custom select via wrapper/force/
    # focus-keyboard/filter-type/DOM-click, picks Alpha, and
    # gates on Y actually reading Alpha before completing.
    fr = app_frame(pg)
    pick_y_alpha(pg, fr)
    pg.wait_for_timeout(2000)
    dump_app(pg, "y-filled")
    # Fix8: judge Complete by server COMPLETED + validation
    # lines, clear+repick+retry if mandatory-Y still blocks;
    # never close the browser on an unsaved form and poll an
    # empty readback (CI 51724055076).
    complete_until_saved(pg)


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
            if any(x in r.url for x in ("/api/tracker",
                    "/api/events",
                    "/api/trackedEntityInstances",
                    "/api/enrollments")) \
                    and r.request.method != "GET":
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
    if MODE == "explore":
        # Explore = tracker dashboard/form dump primary, Capture
        # form dump only if tracker unreachable. No fills.
        try:
            open_tracker_form(pg)
            dump_app(pg, "tracker-explore-form")
        except TrackerFormNotReached as e:
            print("TRACKER PRIMARY unreachable in explore:", e,
                  "-- falling back to web Capture explore",
                  flush=True)
            fr = open_event_form(pg)
            if fr is None:
                raise RuntimeError(
                    "web gate: neither tracker nor Capture event "
                    "form reached in explore; see DOM dumps")
    else:
        try:
            run_tracker(pg)
        except TrackerFormNotReached as e:
            state = get()
            print("TRACKER PRIMARY unreachable before form:", e,
                  "server state", state, flush=True)
            if state["status"] is not None:
                # An event exists: falling back would create a
                # second event / mask the tracker outcome.
                raise RuntimeError(
                    "tracker form not reached but an event was "
                    f"saved {state}; refusing Capture fallback")
            print("FALLING BACK to web Capture (known 2.42.4 "
                  "chip-never-clears-Y issue; tracker absence "
                  "above is the new evidence)", flush=True)
            run_capture(pg)
    b.close()

after = wait_event("website", timeout=180) if MODE != "explore" else get()
write_result(before, after)
