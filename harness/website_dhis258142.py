#!/usr/bin/env python3
"""dhis2-58142 website arm (NOT PROVEN).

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
would not prove the website can do the task.

TRACKER-CAPTURE FALLBACK GATE (parent ruling, Fix3): Tracker Capture
(also bundled in 2.40, AOC-capable long before web Capture) may be
used ONLY if all of these are proven in the same run, in order:
(1) the Capture registration form was reached and saved to the
enrollment dashboard, (2) the Capture stage event form was truly
reached (data-element labels present -- see _event_form_probe), and
(3) the Implementing partner selector is absent on BOTH the
registration and the event form (full-body probe, not the truncated
dump). Then, and only then, the unsaved Capture event form is
abandoned and the same enrollment's event is created/completed in
Tracker Capture, logged as TRACKER-CAPTURE FALLBACK GATE FIRED and
recorded in evidence/website-app.json + partner_seen entries
prefixed "tracker-capture-". A selector that is present but
unpickable, an event form that never opens, or a Tracker Capture
form with no selector either, is a kill -- never a silent app swap
and never an API oracle.

CI 51716034039 post-mortem (evidence log + DOM dumps/screenshots):
the deep link WORKED -- capture-home DOM already showed Program =
Parity Tracker 58142, Registering unit = Parity Org Unit, and exact
buttons "New" / "Search". The harness then unconditionally clicked
the org-unit picker button (button:has-text('Parity Org Unit') hits
"Registering unitParity Org Unit"), opening the OU tree popover
(web-ou.png, extra Search input, "Parity Org Unit" tree node in
body) and never closed it. Every later click (program, Search,
register) timed out on Playwright actionability -- the popover
intercepts pointer events -- while dump_dom kept listing the "New"
button underneath; web-program-miss / web-search-miss /
web-register-miss screenshots are byte-size-identical to web-ou.
So: route/selectors for Capture home were right, AOC support is
still untested, and the kill reason was a harness artifact. Fixes:
skip picker clicks when the deep link preselected program+OU,
exact-text clicks before substring (substring "Register" would hit
"Registering unit...", "Create" would hit "Create saved list"),
Escape-close any picker/dropdown that fails to resolve, proximity
label fills (Capture React inputs have no id/name/placeholder/label
association, so fill_by_label cannot find them), and the real
search submit ("Search by attributes"; top "Search" is the tab).

CI 51717299130 post-mortem: search worked, but exact "New" only
opens a menu -- buttons "New parity person in Parity Tracker 58142"
and "New..." over the still-visible search form. The harness treated
that as the registration form: attribute fills landed in the search
fields (same labels), partner was absent, and enroll-save missed.
So after "New", click the menu item (falling back to the search
results' "Create new" if no menu appears) and wait for a real
registration form -- attribute fields plus a save/enrollment-date/
partner discriminator, with "Search by attributes" gone -- before
any partner/date/attribute fill.

CI 51718202927 post-mortem: that fix worked -- registration form
reached (Enrollment date + 4 attributes + "Save parity person",
partner absent there), saved, enrollment dashboard reached
("Stages and Events / Parity Visit / 0 events", buttons
"New Event", "Schedule an event", "New Parity Visit event").
The add-event click then failed silently: labels were
["Add event", "New event", "Create new event", "Parity Visit",
"Add"], exact role matching is case-sensitive so "New event"
missed the real "New Event" button, and exact-text matching
landed on the "Parity Visit" stage HEADING (log: clicked
add-event text='Parity Visit' exact). The event-form /
aoc-probe-event DOM dumps are identical to the dashboard (same
URL, buttons, body; only input = enrollment comment), so the
stage form never opened: "partner absent at event" and "DE
Visit reason not fillable" were dashboard artifacts, not
evidence about AOC support. Fixes: button-only exact clicks
for add-event, stage-specific "New Parity Visit event" first,
an event-form probe (DE labels, buttons, inputs, partner,
date) that must pass before any partner/DE verdict, full-body
(not 2500-char-truncated dump) partner-absence checks, and the
gated Tracker Capture fallback above if the truly-reached
event form still has no partner selector.
CI 51721951664 post-mortem: the Fix5 blur-readback gate PASSED
(date attempt fill readback '2026-12-25', verify prefilled
readback '2026-12-25') yet Complete still failed with the sole
error 'Report date * A value is required' and the header still
read 'Report date -' in de-filled (calendar still open). So a
typed/filled value can survive blur in the DOM input without
ever entering Capture React state -- input readback is not a
commit test at all. Fix6: calendar picker FIRST (Today button,
then today's date cell), typed fill/type only as last resorts,
and acceptance requires the header 'Report date' to change
from '-' to the date (state proof), not just DOM readback.
The prefilled/verify path applies the same header check, so a
DOM-only value is recommitted via the calendar instead of
being waved through to Complete.

CI 51723366259 post-mortem: calendar-today readback
'2026-12-25' header '' -- the Today candidates log shows the
marked element was SPAN Cal__Day__month (the "Today" label
inside today's day cell; the other candidate, DIV
Cal__Today__root, is react-infinite-calendar's floating
back-to-today scroll helper, which selects nothing). The
click closed the picker and filled the input, so selection
fired, but bundled 2.40 capture-ui DateField commits to the
form only via onBlur(value): focus never returned to the
input after the pick (activeElement was body/calendar), so
_date_state's activeElement.blur() blurred nothing and
onBlur never ran with the picked date. The header gate was
also unachievable pre-save: "Report date -" there is the
selection-context button row (Program / Registering unit /
person / Enrollment / Stage / Report date), which reflects
the saved event, not the unsaved form value. Day-cell
candidates likewise marked a cls='' span '25' (click timed
out, intercepted) over the real SPAN Cal__Day__day cell.
Fix7: prefer Cal__Day__month over Cal__Today__root, mark
the Cal__Day__day cell's ancestor <li>, and after every
attempt run an explicit blur-commit (focus the date input,
Tab out so onBlur(value) fires, Escape-close the reopened
picker). Acceptance is readback == today surviving that
blur with no 'Report date ... A value is required' error;
header == today still passes instantly, header '' alone no
longer vetoes a calendar pick + blur-commit (Complete
validation + server state remain the backstop).

CI 51727033582 post-mortem: date committed, Complete clicked,
no confirm dialog, no tracker POST after Complete (docker log
has exactly one TRACKER_IMPORT_JOB, the enrollment save), event
absent on readback -- yet complete_event returned True. DOM
after Complete is unchanged enrollmentEventNew with the inline
error 'Please select Implementing partner', already present in
de-filled/before-save. Root cause: the partner 'pick' was a
false verification. click_text on the Partner A option timed
out both times; the harness then fill()ed the filter input with
'Parity Partner A' and verified input_value == that typed text,
which proves typing, not selection -- React state stayed empty.
Fix8: partner verified only after Escape+blur (typed filter
reverts, a real selection persists) with no 'Please select'
error; option picked via click / JS click / mouse coordinates /
keyboard (type + ArrowDown + Enter), each attempt re-verified;
partner re-checked after date+DE fills, before Complete, with
a pre-Complete validation scan; complete_event polls for a
confirm dialog (clicked inside the dialog only), validation
errors (expanded patterns, fail fast), tracker POSTs (network
listener logs every /api/tracker request/response), form exit,
and server event readback -- and returns False, never True,
when Complete saves nothing.

CI 51728068443 post-mortem: partner present-unpicked at the
event form (absent at registration). Every plain click on
input#ParityCat58 timed out 4000ms, JS focus+click opened no
menu (unscoped option search found None, click_text on the
option missed), typed-filter DOM showed 'Parity Partner A'
in the body yet verify read value='' + 'Please select' --
Fix8's Escape+blur + input_value=='Parity Partner A' gate
could never pass a real react-select pick (committed value
is a .Select-value-label chip, input value='', and Escape
clears a clearable value: dhis2-77368 Fix8-Fix10). Fix9:
77368 react-select lessons -- PARTNER-DOM ancestor/class/
hit-stack logging, wrapper-ancestor clicks (wrap2 first),
menu-scoped option click with mousedown dispatch fallback,
type-filter + menu-option/Enter commit, committed gate
chip + value='' + menu closed + no 'Please select' with
blur-outside (never Escape on a live chip), fallback routes
gated the same way when the react-select input is present.
"""
import datetime
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
from prove_dhis258142 import seed_mod
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright

FIRST = "Paritywebsite58142"
EVID = os.environ.get("EVIDENCE_DIR", "evidence")
os.makedirs(EVID, exist_ok=True)
partner_seen = []
# Every browser /api/tracker request+response, in order. CI
# 51727033582 had no tracker POST after Complete at all, but
# nothing in the harness log said so -- only the docker tail
# (one TRACKER_IMPORT_JOB = enrollment) proved it. Log them.
tracker_net = []


def _attach_tracker_net(pg):
    def on_request(req):
        if "/api/tracker" in req.url:
            entry = {"method": req.method, "url": req.url[:300],
                     "status": None}
            tracker_net.append(entry)
            print("tracker-net request", req.method,
                  req.url[:300], flush=True)
            if req.method in ("POST", "PUT", "PATCH"):
                try:
                    print("tracker-net payload",
                          (req.post_data or "")[:1200], flush=True)
                except Exception:
                    pass

    def on_response(resp):
        if "/api/tracker" in resp.url:
            for entry in reversed(tracker_net):
                if entry["url"] == resp.url[:300] \
                        and entry["status"] is None:
                    entry["status"] = resp.status
                    break
            print("tracker-net response", resp.request.method,
                  resp.status, resp.url[:300], flush=True)

    pg.on("request", on_request)
    pg.on("response", on_response)


def _tracker_posts_since(mark):
    return [e for e in tracker_net[mark:]
            if e["method"] in ("POST", "PUT", "PATCH")]


# Which bundled web app actually created/completed the event:
# "capture" unless the Tracker Capture fallback gate fires.
website_app = ["capture"]
event_form_reached = [False]

# Substring-click traps on the Capture home / dashboard: never let a
# generic label land on these composite buttons.
TRAP_PREFIXES = ("registering unit", "create saved list",
                 "search by attributes", "clear selections",
                 "incomplete")


def kill(reason, after=None):
    out = {"case": "dhis2-58142", "kill_check": "FAILED",
           "reason": reason, "after": after,
           "website_app": website_app[0],
           "capture_event_form_reached": event_form_reached[0],
           "partner_selector_seen_at": partner_seen}
    json.dump(out, open(f"{EVID}/kill-check.json", "w"), indent=2)
    print("KILL-CHECK FAILED", json.dumps(out), flush=True)
    raise SystemExit(1)


def _try_click(pg, loc, tag, desc, timeout=4000):
    try:
        if loc.count() == 0:
            return False
    except Exception:
        return False
    try:
        loc.first.click(timeout=timeout)
    except Exception as e:
        # First line only; the full Playwright log names the
        # intercepting element, which is exactly what CI hid.
        print("click fail", tag, desc, str(e).splitlines()[0][:300],
              flush=True)
        return False
    print("clicked", tag, desc, flush=True)
    pg.wait_for_timeout(2000)
    dump_dom(pg, tag)
    return True


def click_text(pg, labels, tag, timeout=4000):
    """Exact accessible-name / exact-text clicks for every label
    first; substring button clicks only as a last resort and never
    onto a known composite-button trap."""
    for lab in labels:
        for desc, loc in (
                (f"role=button name={lab!r} exact",
                 pg.get_by_role("button", name=lab, exact=True)),
                (f"role=link name={lab!r} exact",
                 pg.get_by_role("link", name=lab, exact=True)),
                (f"text={lab!r} exact",
                 pg.get_by_text(lab, exact=True))):
            if _try_click(pg, loc, tag, desc, timeout):
                return True
    for lab in labels:
        loc = pg.locator(f"button:has-text('{lab}')")
        try:
            n = min(loc.count(), 12)
        except Exception:
            continue
        for i in range(n):
            try:
                txt = " ".join(
                    (loc.nth(i).inner_text(timeout=1000) or "").split())
            except Exception:
                continue
            if txt.lower().startswith(TRAP_PREFIXES):
                print("click skip trap", tag, lab, repr(txt), flush=True)
                continue
            if _try_click(pg, loc.nth(i), tag,
                          f"button:has-text({lab!r})[{i}]={txt!r}",
                          timeout):
                return True
    print("click_text miss", tag, labels, flush=True)
    dump_dom(pg, tag + "-miss")
    return False


def click_button_exact(pg, labels, tag, timeout=4000):
    """Button-only exact clicks. click_text's exact-text fallback
    landed on the "Parity Visit" stage heading in CI 51718202927
    and reported success while opening nothing; actions that must
    be buttons (add-event) go through here and never match a
    heading/label. Case matters: dashboard button is "New Event",
    not "New event"."""
    for lab in labels:
        loc = pg.get_by_role("button", name=lab, exact=True)
        if _try_click(pg, loc, tag,
                      f"role=button name={lab!r} exact", timeout):
            return lab
    print("click_button_exact miss", tag, labels, flush=True)
    dump_dom(pg, tag + "-miss")
    return None


def full_body(pg):
    """Untruncated body text. dump_dom slices body to 2500 chars,
    which can cut a partner selector below the fold and fake an
    'absent' verdict on a long event form."""
    try:
        return pg.evaluate("() => document.body.innerText || ''")
    except Exception as e:
        print("full_body fail", str(e).splitlines()[0][:200],
              flush=True)
        return ""


def fill_label(pg, label, value, tag):
    """Fill the input belonging to a visible form label.

    Capture (@dhis2/ui React) inputs carry no id/name/placeholder
    and their label text is a sibling div, so placeholder and
    label-association fills miss (CI: search-first fill miss).
    Tracker Capture (AngularJS) puts the label in a table cell
    beside the input instead. Mark the input in the smallest
    label container via JS, then do a real Playwright fill so
    React/Angular state actually updates. DE types here are
    TEXT (Visit reason, Visit notes) and NUMBER (Weight kg,
    Temperature) -- both render as text inputs in web Capture."""
    marked = pg.evaluate("""(label) => {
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
          const after = inps.filter(e => lab.compareDocumentPosition(e)
            & Node.DOCUMENT_POSITION_FOLLOWING);
          const el = after[0] || inps[0];
          el.setAttribute('data-parity-fill', '1');
          return {label, type: el.type || el.tagName,
                  value: el.value || ''};
        }
      }
      return null;
    }""", label)
    print("fill_label mark", tag, label, marked, flush=True)
    if marked:
        try:
            loc = pg.locator("[data-parity-fill='1']")
            loc.scroll_into_view_if_needed(timeout=3000)
            loc.fill(value, timeout=4000)
            # Blur commits the value: Capture DEs and Tracker
            # Capture Angular inputs save/validate on blur, and a
            # still-focused field can be lost on Complete click.
            loc.press("Tab", timeout=2000)
            pg.wait_for_timeout(600)
            got = loc.input_value(timeout=2000)
            print("filled", tag, label, "readback", repr(got),
                  flush=True)
            return got == value
        except Exception as e:
            print("fill fail", tag, label,
                  str(e).splitlines()[0][:300], flush=True)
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


def _header_report_date(pg):
    """Header 'Report date' value: '' if header shows '-'
    (React state empty), the ISO date if committed, None if
    this page has no such header (registration form, Tracker
    Capture -- there readback is the only signal). The header
    renders as body lines 'Report date' / '-' or the date;
    the form label is 'Report date *' and must not match."""
    try:
        val = pg.evaluate("""() => {
          const lines = (document.body.innerText || '')
            .split('\\n').map(x => x.trim()).filter(Boolean);
          for (let i = 0; i < lines.length; i++) {
            if (lines[i] === 'Report date')
              return lines[i + 1] || '';
            const m = lines[i].match(
              /^Report date\\s*(\\d{4}-\\d{2}-\\d{2}|-)$/);
            if (m) return m[1];
          }
          return null;
        }""")
    except Exception as e:
        print("header report-date probe fail",
              str(e).splitlines()[0][:200], flush=True)
        return None
    return "" if val == "-" else val


def _report_date_required_error(pg):
    """True if a 'Report date ... A value is required'
    validation error is on screen (the Complete-rejection
    text from CI 51721951664)."""
    try:
        return bool(pg.evaluate("""() => {
          const body = document.body.innerText || '';
          return /Report date[^\\n]*\\n[^\\n]*A value is required/
            .test(body)
            || /A value is required/.test(body)
               && /Report date/.test(body)
               && body.indexOf('A value is required')
                  - body.indexOf('Report date *') < 200
               && body.indexOf('Report date *') >= 0;
        }"""))
    except Exception:
        return False


def _blur_commit(pg, loc, tag):
    """Commit the date input's current value to the form.

    Bundled 2.40 capture-ui DateField reports its value only
    via onBlur(value) (CI 51723366259: calendar pick filled
    the input and closed the picker, but focus never returned
    to the input, so onBlur never fired with the date).
    Focus the input (reopens the picker), Tab out so the
    input blur fires with the picked/typed value, then
    Escape-close the picker so it cannot intercept later
    clicks. Never press Enter/Space after Tab: the next
    focusable may be the clear-date button."""
    try:
        loc.focus(timeout=3000)
        pg.wait_for_timeout(500)
        pg.keyboard.press("Tab")
        pg.wait_for_timeout(800)
    except Exception as e:
        print("date blur-commit focus/tab fail", tag,
              str(e).splitlines()[0][:200], flush=True)
    if _calendar_today_visible(pg):
        pg.keyboard.press("Escape")
        pg.wait_for_timeout(600)
    print("date blur-commit", tag, "calendar_open",
          _calendar_today_visible(pg), "header",
          repr(_header_report_date(pg)), flush=True)


def _date_state(pg, loc):
    """(input readback after blur, header Report date).
    CI 51721951664: readback '2026-12-25' with header '-' --
    DOM value present, React state empty, Complete rejected.
    CI 51723366259: header '-' is also the pre-save
    selection-context value, so header alone cannot veto a
    calendar pick + blur-commit; see _commit_date."""
    try:
        loc.evaluate("el => el.blur()")
    except Exception:
        pass
    try:
        pg.evaluate("document.activeElement && "
                    "document.activeElement.blur()")
    except Exception:
        pass
    pg.wait_for_timeout(600)
    try:
        got = loc.input_value(timeout=2000)
    except Exception:
        got = None
    return got, _header_report_date(pg)


def _calendar_today_visible(pg):
    try:
        return bool(pg.evaluate("""() => {
          const norm = x => (x || '').replace(/\\s+/g, ' ').trim();
          return [...document.querySelectorAll(
              'button,[role=button],td,div,span')]
            .some(e => {
              const r = e.getBoundingClientRect();
              return r.width > 0 && r.height > 0
                && norm(e.textContent) === 'Today';
            });
        }"""))
    except Exception:
        return False


def _open_calendar(pg, loc, tag):
    """Open the date picker unless already open (clicking the
    input toggles: de-filled in CI 51721951664 still had the
    calendar up, a blind click would close it)."""
    if _calendar_today_visible(pg):
        print("calendar already open", tag, flush=True)
        return True
    loc.scroll_into_view_if_needed(timeout=3000)
    loc.click(timeout=3000)
    pg.wait_for_timeout(1000)
    dump_dom(pg, tag + "-calendar")
    opened = _calendar_today_visible(pg)
    print("calendar opened", tag, opened, flush=True)
    return opened


def _click_calendar_marked(pg, tag, what):
    loc = pg.locator("[data-parity-cal='1']")
    loc.scroll_into_view_if_needed(timeout=3000)
    loc.click(timeout=4000)
    print("clicked calendar", tag, what, flush=True)
    pg.wait_for_timeout(1000)
    if _calendar_today_visible(pg):
        # Picker stayed up after the pick; close it so it
        # cannot intercept DE/Complete clicks.
        pg.keyboard.press("Escape")
        pg.wait_for_timeout(600)
        print("calendar Escape-closed after pick", tag, what,
              "still_open", _calendar_today_visible(pg),
              flush=True)
    dump_dom(pg, tag + "-calendar-picked")


def _pick_calendar_today(pg, tag):
    """Mark + click today's day cell via its "Today" label.
    CI 51723366259 candidates: SPAN Cal__Day__month (label
    inside today's cell; clicking it selects today) vs DIV
    Cal__Today__root (floating back-to-today scroll helper;
    clicking it only scrolls, selects nothing). Prefer the
    cell label explicitly, then a real button, smallest
    first; Cal__Today__root is last resort only."""
    info = pg.evaluate("""() => {
      document.querySelectorAll('[data-parity-cal]')
        .forEach(e => e.removeAttribute('data-parity-cal'));
      const norm = x => (x || '').replace(/\\s+/g, ' ').trim();
      const vis = e => {
        const r = e.getBoundingClientRect();
        const st = getComputedStyle(e);
        return r.width > 0 && r.height > 0
          && st.display !== 'none' && st.visibility !== 'hidden';
      };
      const cands = [...document.querySelectorAll(
          'button,[role=button],td,div,span')]
        .filter(e => vis(e) && norm(e.textContent) === 'Today')
        .map(e => {
          const r = e.getBoundingClientRect();
          return {e, tag: e.tagName,
                  role: e.getAttribute('role') || '',
                  cls: (e.className || '').toString().slice(0, 80),
                  aria: e.getAttribute('aria-label') || '',
                  area: r.width * r.height};
        })
        .sort((a, b) => {
          const rank = c =>
            c.cls.includes('Cal__Day__month') ? 0
            : c.cls.includes('Cal__Today__root') ? 3
            : (c.tag === 'BUTTON' || c.role === 'button') ? 1
            : 2;
          return rank(a) - rank(b) || a.area - b.area;
        });
      if (!cands.length) return {marked: null, cands: []};
      cands[0].e.setAttribute('data-parity-cal', '1');
      return {marked: {tag: cands[0].tag, cls: cands[0].cls,
                       aria: cands[0].aria},
              cands: cands.slice(0, 6).map(
                c => ({tag: c.tag, cls: c.cls, aria: c.aria}))};
    }""")
    print("calendar Today candidates", tag, info, flush=True)
    if not info or not info.get("marked"):
        raise RuntimeError("no Today control in calendar")
    _click_calendar_marked(pg, tag, "Today")


def _pick_calendar_day(pg, tag, day):
    """Mark + click today's date cell. The picker shows several
    months at once (CI de-filled: Oct..Mar), so a bare day
    number matches many cells: score aria/title/data-date and
    today/current classes first, then distance to the Today
    marker (which sits in the current month's grid). A wrong
    month pick is caught by the header/readback acceptance
    check, never waved through."""
    info = pg.evaluate("""(a) => {
      document.querySelectorAll('[data-parity-cal]')
        .forEach(e => e.removeAttribute('data-parity-cal'));
      const norm = x => (x || '').replace(/\\s+/g, ' ').trim();
      const vis = e => {
        const r = e.getBoundingClientRect();
        const st = getComputedStyle(e);
        return r.width > 0 && r.height > 0
          && st.display !== 'none' && st.visibility !== 'hidden';
      };
      const todays = [...document.querySelectorAll(
          'button,[role=button],td,div,span')]
        .filter(e => vis(e) && norm(e.textContent) === 'Today')
        .sort((x, y) => {
          const rx = x.getBoundingClientRect();
          const ry = y.getBoundingClientRect();
          return rx.width * rx.height - ry.width * ry.height;
        });
      let tc = null;
      if (todays.length) {
        const r = todays[0].getBoundingClientRect();
        tc = {x: r.x + r.width / 2, y: r.y + r.height / 2};
      }
      const dayTexts = [a.day, 'Today ' + a.day, a.day + ' Today'];
      const cands = [...document.querySelectorAll(
          'button,[role=button],[role=gridcell],td,div,span')]
        .filter(e => vis(e) && dayTexts.includes(norm(e.textContent)))
        .map(e => {
          const r = e.getBoundingClientRect();
          const cls = (e.className || '').toString();
          const meta = [e.getAttribute('aria-label') || '',
                        e.getAttribute('title') || '',
                        e.getAttribute('data-date') || ''].join(' ');
          let score = 0;
          if (meta.includes(a.iso)) score += 10;
          if (meta.toLowerCase().includes(a.month.toLowerCase()))
            score += 5;
          if (/today|current|selected/i.test(cls)) score += 5;
          // CI 51723366259: a cls='' span '25' outranked the
          // real cell span Cal__Day__day on distance and its
          // click timed out (intercepted). The day number
          // inside a cell is Cal__Day__day; bare spans are
          // header/selection overlays, not cells.
          if (cls.includes('Cal__Day__day')) score += 20;
          if (cls.includes('Cal__Day__root')) score += 15;
          if (!cls) score -= 10;
          if (e.tagName === 'BUTTON' || e.tagName === 'TD'
              || ['button', 'gridcell'].includes(
                   e.getAttribute('role'))) score += 2;
          const dist = tc ? Math.hypot(
            r.x + r.width / 2 - tc.x, r.y + r.height / 2 - tc.y)
            : 9999;
          return {e, tag: e.tagName, cls: cls.slice(0, 80),
                  aria: e.getAttribute('aria-label') || '',
                  text: norm(e.textContent), score, dist,
                  area: r.width * r.height};
        })
        .sort((x, y) => y.score - x.score || x.dist - y.dist
                        || x.area - y.area);
      if (!cands.length) return {marked: null, cands: []};
      // Click the cell <li>, not the day-number span: the
      // selection overlay span intercepts span clicks
      // (CI 51723366259 click timeout).
      const cell = cands[0].e.closest('li') || cands[0].e;
      cell.setAttribute('data-parity-cal', '1');
      const brief = c => ({tag: c.tag, text: c.text, cls: c.cls,
                           aria: c.aria, score: c.score,
                           dist: Math.round(c.dist)});
      return {marked: brief(cands[0]),
              cands: cands.slice(0, 8).map(brief)};
    }""", {"day": str(day.day), "iso": day.isoformat(),
           "month": day.strftime("%B")})
    print("calendar day-cell candidates", tag, info, flush=True)
    if not info or not info.get("marked"):
        raise RuntimeError("no date cell for today in calendar")
    _click_calendar_marked(pg, tag, f"day-cell {day.day}")


def _commit_date(pg, loc, today, tag):
    """Commit today into React state, calendar picker FIRST:
    today's cell, then today's date cell; typed fill/type are
    last resorts only (CI 51721951664: typed value read back
    fine but state stayed empty). Every attempt ends with
    _blur_commit (focus + Tab): bundled capture-ui DateField
    commits via onBlur(value), and a calendar pick alone
    never blurs the input (CI 51723366259). Acceptance:
    readback == today surviving that blur, no 'Report date
    ... A value is required' error, and header either absent
    (registration/Tracker Capture), == today, or '' -- the
    header is selection context for the unsaved event and
    stays '-' pre-save, so '' cannot veto a pick + blur.
    Complete validation + server state remain the backstop.
    Returns True iff committed."""
    day = datetime.date.fromisoformat(today)
    header_before = _header_report_date(pg)
    print("date commit start", tag, "today", today,
          "header_before", repr(header_before), flush=True)
    attempts = []

    def attempt(name, fn):
        try:
            fn()
        except Exception as e:
            print("date attempt fail", tag, name,
                  str(e).splitlines()[0][:200], flush=True)
            attempts.append((name, None, None))
            return False
        pg.wait_for_timeout(800)
        _blur_commit(pg, loc, tag + "-" + name)
        got, header = _date_state(pg, loc)
        required_err = _report_date_required_error(pg)
        ok = (got == today and not required_err
              and header in (None, "", today))
        print("date attempt", tag, name, "readback", repr(got),
              "header", repr(header), "required_err",
              required_err, "ok", ok, flush=True)
        attempts.append((name, got, header))
        return ok

    def by_calendar_today():
        if not _open_calendar(pg, loc, tag):
            raise RuntimeError("calendar did not open")
        _pick_calendar_today(pg, tag)

    def by_calendar_day():
        if not _open_calendar(pg, loc, tag):
            raise RuntimeError("calendar did not open")
        _pick_calendar_day(pg, tag, day)

    def by_fill():
        pg.keyboard.press("Escape")
        pg.wait_for_timeout(600)
        loc.scroll_into_view_if_needed(timeout=3000)
        loc.fill(today, timeout=4000)
        loc.press("Enter", timeout=2000)
        loc.press("Tab", timeout=2000)

    def by_type():
        pg.keyboard.press("Escape")
        pg.wait_for_timeout(600)
        loc.scroll_into_view_if_needed(timeout=3000)
        loc.click(timeout=3000)
        loc.press("Control+a", timeout=2000)
        loc.press_sequentially(today, delay=40, timeout=6000)
        loc.press("Enter", timeout=2000)
        loc.press("Tab", timeout=2000)

    for name, fn in (("calendar-today", by_calendar_today),
                     ("calendar-day", by_calendar_day),
                     ("fill", by_fill), ("type", by_type)):
        if attempt(name, fn):
            print("date committed", tag, name, today,
                  "header", repr(_header_report_date(pg)),
                  flush=True)
            return True
    print("date NOT committed", tag, "attempts", attempts,
          flush=True)
    return False


def fill_date_if_empty(pg, labels, tag):
    """Enrollment/event date fields: leave a prefilled date alone
    only if it is in state (header agrees); otherwise commit
    today via the calendar picker (see _commit_date). DOM
    value alone proved nothing in CI 51720725075/51721951664.
    Returns False only when a present date
    field could not be committed -- callers must not Complete
    past that (Complete just re-fails validation, unsaved)."""
    today = datetime.date.today().isoformat()
    for label in labels:
        marked = pg.evaluate("""(label) => {
          document.querySelectorAll('[data-parity-fill]')
            .forEach(e => e.removeAttribute('data-parity-fill'));
          const norm = s => (s || '').replace(/\\s+/g, ' ').trim()
            .replace(/\\s*[*:]$/, '');
          const cands = [...document.querySelectorAll(
              'label,div,span,p,td,th')]
            .filter(e => norm(e.textContent) === label)
            .sort((a, b) => a.querySelectorAll('*').length
                            - b.querySelectorAll('*').length);
          for (const lab of cands) {
            let box = lab;
            for (let i = 0; i < 7 && box; i++, box = box.parentElement) {
              const inps = [...box.querySelectorAll('input')]
                .filter(e => e.offsetParent !== null
                  && !['hidden','checkbox','radio','file','submit',
                       'button'].includes(e.type));
              const after = inps.filter(e =>
                lab.compareDocumentPosition(e)
                & Node.DOCUMENT_POSITION_FOLLOWING);
              const el = after[0] || inps[0];
              if (el) {
                el.setAttribute('data-parity-fill', '1');
                return {label, type: el.type, id: el.id || '',
                        placeholder: el.placeholder || '',
                        value: el.value || ''};
              }
            }
          }
          return null;
        }""", label)
        print("date probe", tag, label, marked, flush=True)
        if not marked:
            continue
        loc = pg.locator("[data-parity-fill='1']")
        if marked.get("value"):
            got, header = _date_state(pg, loc)
            print("date prefilled readback", tag, label,
                  repr(got), "header", repr(header), flush=True)
            if got and header in (None, got):
                return True
            # DOM value with header '-' (CI 51721951664 verify
            # path) or reverted on blur: state is empty, so
            # recommit via the calendar instead of returning.
            print("date prefilled NOT in state; recommitting",
                  tag, label, flush=True)
        return _commit_date(pg, loc, today, tag)
    # Label wording differs by app/version ("Report date" in
    # Capture, "Event date" in Tracker Capture, stage-configured
    # labels elsewhere); a visible yyyy-mm-dd placeholder input
    # on an event form is the date field either way.
    marked = pg.evaluate("""() => {
      document.querySelectorAll('[data-parity-fill]')
        .forEach(e => e.removeAttribute('data-parity-fill'));
      const el = [...document.querySelectorAll('input')]
        .find(e => e.offsetParent !== null
          && /yyyy-mm-dd/i.test(e.placeholder || ''));
      if (!el) return null;
      el.setAttribute('data-parity-fill', '1');
      return {label: 'placeholder:yyyy-mm-dd', type: el.type,
              id: el.id || '', placeholder: el.placeholder || '',
              value: el.value || ''};
    }""")
    print("date probe", tag, "placeholder", marked, flush=True)
    if not marked:
        return False
    loc = pg.locator("[data-parity-fill='1']")
    if marked.get("value"):
        got, header = _date_state(pg, loc)
        print("date prefilled readback", tag, "placeholder",
              repr(got), "header", repr(header), flush=True)
        if got and header in (None, got):
            return True
        print("date prefilled NOT in state; recommitting",
              tag, "placeholder", flush=True)
    return _commit_date(pg, loc, today, tag)

# Exact menu item "New" opens in bundled 2.40 Capture (CI
# 51717299130 DOM); "New..." beside it is not the program route.
REGISTER_MENU_ITEM = f"New parity person in {seed_mod.PROGRAM_NAME}"


def _reg_form_probe(pg):
    """Snapshot distinguishing search form / New menu / reg form.

    The search and registration forms share the attribute labels
    (First name, Last name, ...), so labels alone cannot prove the
    registration form is up -- that was the CI 51717299130 trap.
    A real registration form additionally carries a save/enroll
    button, an enrollment date, or the partner selector, and the
    search-only "Search by attributes" submit is gone."""
    try:
        return pg.evaluate("""(names) => {
          const norm = s => (s || '').replace(/\\s+/g, ' ').trim();
          const visible = e => {
            const r = e.getBoundingClientRect();
            const st = getComputedStyle(e);
            return r.width > 0 && r.height > 0
              && st.display !== 'none' && st.visibility !== 'hidden';
          };
          const buttons = [...document.querySelectorAll(
              'button,a,[role=button],input[type=button],'
              + 'input[type=submit]')]
            .filter(visible)
            .map(e => norm(e.textContent || e.value || ''));
          const body = norm(document.body.innerText || '');
          return {
            url: location.href,
            buttons: buttons.filter(t => t).slice(0, 40),
            menu_item: buttons.includes(names.menu_item),
            create_new: buttons.includes('Create new'),
            search_submit: buttons.includes('Search by attributes'),
            save: buttons.some(t => /^(save|enroll)\\b/i.test(t)
              && !/^create saved/i.test(t)),
            first_name: body.includes('First name'),
            last_name: body.includes('Last name'),
            enrollment_date: /enrollment date|date of enrollment|registration date/i
              .test(body),
            partner: body.includes(names.category)
              || body.includes(names.partner),
          };
        }""", {"menu_item": REGISTER_MENU_ITEM,
               "category": seed_mod.CATEGORY_NAME,
               "partner": seed_mod.PARTNER_A})
    except Exception as e:
        print("reg-form probe fail", str(e).splitlines()[0][:300],
              flush=True)
        return {}


def _reg_form_ready(probe):
    return bool(probe.get("first_name") and probe.get("last_name")
                and not probe.get("search_submit")
                and (probe.get("save")
                     or probe.get("enrollment_date")
                     or probe.get("partner")))


def open_registration_form(pg):
    """After the initial register click, get to the real form.

    Exact "New" opens a menu, not the form (CI 51717299130): click
    "New parity person in Parity Tracker 58142". If no menu appears
    and the search-results "Create new" is still there, click that
    instead. Then wait for registration-form fields (see
    _reg_form_probe) before returning -- never fill on the search
    form or under the open menu. Partner is a ready discriminator
    but not required: if AOC is unsupported the form still has
    save/enrollment-date, and the partner_seen kill-check at the
    end reports the absent selector."""
    menu_clicked = False
    menu_attempts = 0
    create_attempts = 0
    for attempt in range(30):
        probe = _reg_form_probe(pg)
        print("reg-form probe", attempt, probe, flush=True)
        if _reg_form_ready(probe):
            dump_dom(pg, "reg-form")
            return True
        if probe.get("menu_item") and menu_attempts < 3:
            menu_attempts += 1
            if click_text(pg, [REGISTER_MENU_ITEM,
                               "New parity person"],
                          "register-menu"):
                menu_clicked = True
                continue
        elif (attempt >= 5 and not menu_clicked
              and create_attempts < 2 and probe.get("create_new")):
            create_attempts += 1
            if click_text(pg, ["Create new"], "register-create-new"):
                continue
        pg.wait_for_timeout(1000)
    dump_dom(pg, "reg-form-miss")
    return False


def _native_select_option(pg, option_label, tag):
    """Playwright select_option on any <select> offering the label.
    Tracker Capture (AngularJS) ng-model selects may ignore the
    synthetic change event select_by_option dispatches; a real
    select_option fires the events Angular listens to. Returns
    True only if a select actually took the value."""
    try:
        selects = pg.locator("select")
        n = min(selects.count(), 20)
    except Exception:
        return False
    for i in range(n):
        try:
            opts = selects.nth(i).evaluate(
                "e => [...e.options].map(o => o.text.trim())")
        except Exception:
            continue
        if option_label not in (opts or []):
            continue
        try:
            selects.nth(i).scroll_into_view_if_needed(timeout=3000)
            selects.nth(i).select_option(label=option_label,
                                         timeout=4000)
            print("native select", tag, option_label, "select", i,
                  flush=True)
            pg.wait_for_timeout(1200)
            return True
        except Exception as e:
            print("native select fail", tag, option_label, i,
                  str(e).splitlines()[0][:200], flush=True)
    return False


def _partner_input_value(pg):
    """Current value of the category select input, or None."""
    cat = getattr(seed_mod, "CAT", None)
    if not cat:
        return None
    try:
        loc = pg.locator(f"input#{cat}")
        if loc.count() == 0:
            return None
        return loc.first.input_value(timeout=2000)
    except Exception as e:
        print("partner input value fail",
              str(e).splitlines()[0][:200], flush=True)
        return None


def _partner_validation_error(pg):
    """Inline 'Please select Implementing partner' (CI
    51727033582 de-filled/before-save/after-Complete). Its
    presence proves React state has no partner, whatever the
    filter input's DOM value says."""
    body = (full_body(pg) or "").lower()
    return "please select" in body \
        and seed_mod.CATEGORY_NAME.lower() in body


def _partner_state(pg):
    """Partner react-select reading, or None if input#<CAT> is
    absent (registration form / Tracker Capture native select).

    dhis2-77368 lessons (Fix8-Fix10): the committed value is a
    .Select-value-label chip and the input value returns to ''
    (it only ever holds typed filter text); chips must be the
    value LABEL only -- [class*="multi-value"] also matches
    .Select-multi-value-wrapper, whose autosize sizer holds the
    typed filter, faking a chip before any commit. Menu options
    are reported separately: a lingering [role=option] beside a
    real chip is not a veto, and option text in the body is not
    a pick."""
    cat = getattr(seed_mod, "CAT", None)
    if not cat:
        return None
    try:
        return pg.evaluate("""(a) => {
          const norm = s => (s || '').replace(/\\s+/g, ' ').trim();
          const inp = document.getElementById(a.cat);
          if (!inp) return null;
          let scope = document, box = inp.parentElement;
          for (let i = 0; i < 6 && box; i++, box = box.parentElement)
            if (/Select/.test(box.className || '')) scope = box;
          const chips = [...scope.querySelectorAll(
              '.Select-value-label, .Select-multi-value-label')]
            .map(e => norm(e.textContent).replace(/\\s*×\\s*$/, ''))
            .filter(t => t).slice(0, 10);
          const menuOptions = [...document.querySelectorAll(
              '.Select-menu-outer [role=option],'
              + '.Select-menu [role=option],'
              + '[class*="Select-menu"] [class*="Select-option"]')]
            .map(e => norm(e.textContent)).filter(t => t)
            .slice(0, 20);
          const body = (document.body.innerText || '').toLowerCase();
          return {value: inp.value || '',
                  readOnly: !!inp.readOnly,
                  disabled: !!inp.disabled,
                  expanded: inp.getAttribute('aria-expanded'),
                  focused: document.activeElement === inp,
                  chips, menuOptions,
                  pleaseSelect: body.includes('please select')
                    && body.includes(a.category.toLowerCase())};
        }""", {"cat": cat, "category": seed_mod.CATEGORY_NAME})
    except Exception as e:
        print("partner state fail",
              str(e).splitlines()[0][:200], flush=True)
        return None


def _partner_is_picked(state):
    """Real Partner A selection showing: value-label chip with
    the filter text gone. Typed filter text (value non-empty)
    vetoes first -- CI 51728068443's aoc-filter body showed
    'Parity Partner A' while state stayed empty."""
    if not state or (state.get("value") or "").strip():
        return False
    chips = [c.strip() for c in state.get("chips") or []]
    return any(c in (seed_mod.PARTNER_A,
                     seed_mod.PARTNER_A + "×",
                     "×" + seed_mod.PARTNER_A) for c in chips)


def _partner_committed(state):
    """Partner A committed to form state, safe to Complete:
    real chip + value='' + menu closed + no 'Please select'
    error (the 77368 y_committed gate, partner edition)."""
    return _partner_is_picked(state) \
        and not (state.get("menuOptions") or []) \
        and not state.get("pleaseSelect")


def _log_partner_dom(pg, where):
    """DOM around the partner select: input attrs, ancestor
    classes/rects, hit stack at the input centre, open-menu
    options with classes. CI 51728068443 logged only
    input#ParityCat58 value='' and first-line click timeouts,
    so WHY the input click timed out (hidden/covered/wrapper)
    was unknowable. Also (re)marks input + ancestors
    data-parity-partner=input/wrap1..6 for wrapper clicks;
    React re-renders drop marks, so call before every attempt."""
    cat = getattr(seed_mod, "CAT", None)
    if not cat:
        return None
    try:
        info = pg.evaluate("""(cat) => {
          document.querySelectorAll('[data-parity-partner]')
            .forEach(e => e.removeAttribute('data-parity-partner'));
          const norm = s => (s || '').replace(/\\s+/g, ' ').trim();
          const desc = e => {
            if (!e) return null;
            const r = e.getBoundingClientRect();
            const cs = getComputedStyle(e);
            return {tag: e.tagName, id: e.id || '',
              cls: norm(e.className
                && e.className.baseVal !== undefined
                ? e.className.baseVal : e.className).slice(0, 120),
              dataTest: e.getAttribute('data-test') || '',
              role: e.getAttribute('role') || '',
              ariaExpanded: e.getAttribute('aria-expanded'),
              text: norm(e.textContent).slice(0, 120),
              rect: [r.x, r.y, r.width, r.height].map(Math.round),
              display: cs.display, visibility: cs.visibility,
              opacity: cs.opacity, pointerEvents: cs.pointerEvents};
          };
          const inp = document.getElementById(cat);
          const opts = [...document.querySelectorAll(
              '.Select-menu-outer [role=option],'
              + '.Select-menu [role=option],'
              + '[class*="Select-menu"] [class*="Select-option"]')]
            .map(desc).slice(0, 20);
          const out = {found: !!inp, menuOptions: opts};
          if (!inp) return out;
          inp.setAttribute('data-parity-partner', 'input');
          const r = inp.getBoundingClientRect();
          out.input = {...desc(inp), type: inp.type,
            value: inp.value || '', readOnly: !!inp.readOnly,
            disabled: !!inp.disabled,
            placeholder: inp.placeholder || '',
            outer: inp.outerHTML.slice(0, 500)};
          out.ancestors = [];
          let box = inp.parentElement;
          for (let i = 1; i <= 6 && box;
               i++, box = box.parentElement) {
            box.setAttribute('data-parity-partner', 'wrap' + i);
            out.ancestors.push({level: i, ...desc(box)});
          }
          out.siblings = inp.parentElement
            ? [...inp.parentElement.children].map(desc) : [];
          const cx = r.x + r.width / 2, cy = r.y + r.height / 2;
          out.hitStack = (r.width && r.height)
            ? document.elementsFromPoint(cx, cy).slice(0, 8)
                .map(desc)
            : [];
          return out;
        }""", cat)
    except Exception as e:
        print("partner DOM fail", where,
              str(e).splitlines()[0][:200], flush=True)
        return None
    print("PARTNER-DOM", where, json.dumps(info)[:9000], flush=True)
    return info


def _partner_verified(pg, where):
    """True only for a COMMITTED Partner A: chip + value='' +
    menu closed + no 'Please select'.

    Never Escape here: CI 51728068443 verified with Escape+blur
    and demanded input_value == 'Parity Partner A', but a
    committed react-select value lives in the chip with
    value='', and Escape on a closed clearable select CLEARS
    it (77368 Fix9) -- every attempt read value='' +
    please_select_err=True, picked or not. Blur OUTSIDE instead
    (click 'Basic info', then Tab) so Capture revalidates and
    any 'Please select' error clears/persists honestly."""
    state = _partner_state(pg)
    for poll in range(3):
        if _partner_committed(state):
            print("partner verify", where, "committed", state,
                  flush=True)
            return True
        if not _partner_is_picked(state):
            break
        pg.wait_for_timeout(700)
        state = _partner_state(pg)
    if not _partner_is_picked(state):
        print("partner verify", where, "not picked", state,
              flush=True)
        return False
    # Chip showing but menu open / error lagging: blur outside.
    # Click first -- Tab on an open menu could commit whatever
    # option is focused (77368 blur_outside_y).
    for desc, fn in (
            ("click-basic-info", lambda: pg.get_by_text(
                "Basic info", exact=True).first.click(timeout=3000)),
            ("tab", lambda: pg.keyboard.press("Tab"))):
        try:
            fn()
            print("partner blur outside via", where, desc,
                  flush=True)
        except Exception as e:
            print("partner blur fail", where, desc,
                  str(e).splitlines()[0][:200], flush=True)
            continue
        for poll in range(3):
            pg.wait_for_timeout(700)
            state = _partner_state(pg)
            if _partner_committed(state):
                print("partner verify", where, "committed via",
                      desc, state, flush=True)
                return True
            if not _partner_is_picked(state):
                print("partner verify", where, "chip lost on",
                      desc, state, flush=True)
                return False
    print("partner verify", where, "chip not committed", state,
          flush=True)
    return False


def _clear_partner_chip(pg, where):
    """Clear a Partner A chip whose 'Please select' error will
    not clear (chip and form state disagree), so the next
    attempt starts empty instead of toggling the chip
    (77368 clear_y)."""
    for desc, loc in (
            ("value-icon", pg.locator(
                ".Select-value-icon, .Select-clear,"
                "[class*='Select-clear']")),
            ("chip-x", pg.get_by_text("×", exact=True))):
        try:
            if loc.count() and loc.first.is_visible():
                loc.first.click(timeout=3000)
                pg.wait_for_timeout(800)
                print("partner cleared via", where, desc,
                      _partner_state(pg), flush=True)
                return
        except Exception as e:
            print("partner clear fail", where, desc,
                  str(e).splitlines()[0][:200], flush=True)
    print("partner clear: no clear control", where,
          _partner_state(pg), flush=True)


def _click_partner_menu_option(pg, where):
    """Commit Partner A from the OPEN menu. Menu-scoped only:
    CI 51728068443's unscoped exact-text click_text timed out
    (it can land on the label/chip/heading) and its JS search
    over every div/span found no option because the menu never
    opened. Real Playwright click on the exact-text menu
    option first; mousedown/mouseup/click dispatch on that
    same element as fallback -- react-select v1 commits on
    option mousedown (77368 click_menu_beta). Returns True on
    a Partner A chip; _partner_verified still decides commit."""
    loc = pg.locator(
        ".Select-menu-outer [role='option'],"
        ".Select-menu [role='option'],"
        "[class*='Select-menu'] [class*='Select-option']").filter(
            has_text=seed_mod.PARTNER_A)
    try:
        n = loc.count()
    except Exception:
        n = 0
    for i in range(min(n, 6)):
        try:
            if not loc.nth(i).is_visible():
                continue
            if (loc.nth(i).inner_text(timeout=2000) or ""
                    ).strip() != seed_mod.PARTNER_A:
                continue
            loc.nth(i).click(timeout=3000)
            print("partner menu option clicked", where, i,
                  flush=True)
        except Exception as e:
            # Full error names the intercepting element.
            print("partner menu click fail", where, i,
                  str(e)[:1000], flush=True)
            continue
        pg.wait_for_timeout(1000)
        state = _partner_state(pg)
        print("partner after menu click", where, state, flush=True)
        if _partner_is_picked(state):
            return True
    try:
        hit = pg.evaluate("""(label) => {
          const opts = [...document.querySelectorAll(
            '.Select-menu-outer [role=option],'
            + '.Select-menu [role=option],'
            + '[class*="Select-menu"] [class*="Select-option"]')];
          const el = opts.find(e =>
            (e.textContent || '').replace(/\\s+/g, ' ').trim()
              === label);
          if (!el) return null;
          const out = {tag: el.tagName,
            cls: (el.className || '').toString().slice(0, 120),
            role: el.getAttribute('role') || '',
            n: opts.length};
          el.scrollIntoView({block: 'center'});
          for (const t of ['mousedown', 'mouseup', 'click'])
            el.dispatchEvent(new MouseEvent(t,
              {bubbles: true, cancelable: true, view: window}));
          return out;
        }""", seed_mod.PARTNER_A)
        print("partner menu mousedown dispatch", where, hit,
              flush=True)
        if hit:
            pg.wait_for_timeout(1000)
            state = _partner_state(pg)
            print("partner after menu dispatch", where, state,
                  flush=True)
            return _partner_is_picked(state)
    except Exception as e:
        print("partner menu dispatch fail", where,
              str(e)[:500], flush=True)
    return False


def _pick_partner_by_category_input(pg, where):
    """Pick Partner A via the react-select input#<seed CAT>.

    CI 51728068443: plain click on the input timed out 4000ms
    on every attempt (the visible control is the wrapper, the
    input hidden/covered inside it -- 77368 CI 51722875438),
    JS focus+click opened no menu (option search found None),
    and Escape+value verification could never pass a real
    chip. Attempts, each ending in the committed gate
    (chip + value='' + menu closed + no 'Please select'),
    never stacking a second strategy on a live chip:
    (1) type-filter: focus, type Partner A, click/mousedown
        the filtered menu option, else Enter, else
        ArrowDown+Enter (77368 Fix10 order);
    (2) wrapper-ancestor clicks wrap2/wrap3/wrap4/wrap1
        (wrap2 was 77368's proven opener), then menu option;
    (3) focus + ArrowDown, then menu option / Enter only if
        Partner A is the first menu option;
    (4) force-click input, then menu option;
    (5) DOM click wrapper, then input, each + menu option.
    Escape-reset between attempts ONLY with no live chip."""
    cat = getattr(seed_mod, "CAT", None)
    if not cat:
        print("partner category id missing from seed", flush=True)
        return False
    state = _partner_state(pg)
    if state is None:
        print("partner input absent", where, f"input#{cat}",
              flush=True)
        return False
    print("partner input probe", where, f"input#{cat}", state,
          flush=True)
    if _partner_is_picked(state):
        if _partner_verified(pg, where + "-already"):
            print("partner already picked (committed)", where,
                  flush=True)
            return True
        print("partner chip not committed; clearing + repicking",
              where, _partner_state(pg), flush=True)
        _clear_partner_chip(pg, where)

    loc = pg.locator(f"input#{cat}").first

    def focus_input():
        try:
            loc.focus(timeout=3000)
        except Exception as e:
            print("partner input focus fail", where,
                  str(e).splitlines()[0][:200], flush=True)
            loc.evaluate("e => e.focus()")
        pg.wait_for_timeout(500)
        print("partner input focused", where,
              _partner_state(pg), flush=True)

    def commit_from_menu(name):
        """Menu should be open: menu-option commit first, then
        keyboard only where it cannot land on Partner B."""
        pg.wait_for_timeout(800)
        state = _partner_state(pg)
        print("partner menu probe", where, name, state, flush=True)
        if _partner_is_picked(state):
            return True
        if _click_partner_menu_option(pg, where + "-" + name):
            return True
        state = _partner_state(pg)
        menu = state.get("menuOptions") or [] if state else []
        typed = bool(state and (state.get("value") or "").strip())
        # Enter is safe only filtered to Partner A alone, or
        # with Partner A first in an unfiltered menu.
        if menu and all(m == seed_mod.PARTNER_A for m in menu):
            keys = [("Enter",), ("ArrowDown", "Enter")]
        elif typed or (menu and menu[0] == seed_mod.PARTNER_A):
            keys = [("Enter",)]
        else:
            keys = []
        for key_seq in keys:
            state = _partner_state(pg)
            if _partner_is_picked(state):
                return True
            if not ((state.get("value") or "").strip()
                    or state.get("menuOptions")):
                print("partner filter/menu gone before", key_seq,
                      where, name, state, flush=True)
                break
            for key in key_seq:
                pg.keyboard.press(key)
                pg.wait_for_timeout(900)
                print("partner after key", where, name, key,
                      _partner_state(pg), flush=True)
            if _partner_is_picked(_partner_state(pg)):
                return True
        return _partner_is_picked(_partner_state(pg))

    def type_filter():
        state = _partner_state(pg)
        if state.get("readOnly") or state.get("disabled"):
            raise RuntimeError(f"partner input not editable: {state}")
        focus_input()
        if (state.get("value") or "").strip():
            pg.keyboard.press("Control+a")
            pg.keyboard.press("Backspace")
            pg.wait_for_timeout(500)
        pg.keyboard.type(seed_mod.PARTNER_A, delay=40)
        pg.wait_for_timeout(1000)
        dump_dom(pg, f"aoc-filter-{where}")
        _log_partner_dom(pg, where + "-filter")
        return commit_from_menu("type-filter")

    def click_marked(mark, force=False):
        _log_partner_dom(pg, where + "-" + mark)
        mloc = pg.locator(f"[data-parity-partner='{mark}']").first
        try:
            mloc.scroll_into_view_if_needed(timeout=3000)
        except Exception as e:
            if not force:
                raise
            print("partner scroll fail (force-clicking anyway)",
                  where, mark, str(e).splitlines()[0][:200],
                  flush=True)
        mloc.click(timeout=4000, force=force)
        return commit_from_menu(mark)

    def focus_arrowdown():
        focus_input()
        pg.keyboard.press("ArrowDown")
        return commit_from_menu("focus-arrowdown")

    def dom_click(mark):
        _log_partner_dom(pg, where + "-dom-" + mark)
        pg.evaluate("""(mark) => {
          const el = document.querySelector(
            "[data-parity-partner='" + mark + "']");
          if (!el) throw new Error('no marked ' + mark);
          el.click();
        }""", mark)
        return commit_from_menu("dom-" + mark)

    attempts = (
        ("type-filter", type_filter),
        ("wrap2-click", lambda: click_marked("wrap2")),
        ("focus-arrowdown", focus_arrowdown),
        ("wrap3-click", lambda: click_marked("wrap3")),
        ("wrap4-click", lambda: click_marked("wrap4")),
        ("wrap1-click", lambda: click_marked("wrap1")),
        ("input-force-click",
         lambda: click_marked("input", force=True)),
        ("wrap-dom-click", lambda: dom_click("wrap2")),
        ("input-dom-click", lambda: dom_click("input")),
    )
    for name, fn in attempts:
        try:
            picked = fn()
        except Exception as e:
            # Full error: Playwright names the interceptor.
            print("partner attempt fail", where, name,
                  str(e)[:1500], flush=True)
            picked = False
        state = _partner_state(pg)
        print("partner attempt", where, name, "chip", picked,
              state, flush=True)
        if picked or _partner_is_picked(state):
            if _partner_verified(pg, where + "-" + name):
                print("partner picked (committed)", where, name,
                      f"input#{cat}", flush=True)
                dump_dom(pg, f"aoc-picked-{where}")
                return True
            print("partner chip via", name,
                  "did not commit; clearing, next attempt",
                  where, _partner_state(pg), flush=True)
            if _partner_is_picked(_partner_state(pg)):
                _clear_partner_chip(pg, where)
            continue
        # Escape-reset only with no live chip to clear.
        try:
            pg.keyboard.press("Escape")
            pg.wait_for_timeout(600)
        except Exception:
            pass
    print("partner pick NOT committed", where, f"input#{cat}",
          _partner_state(pg), flush=True)
    _log_partner_dom(pg, where + "-unverified")
    dump_dom(pg, f"aoc-unverified-{where}")
    return False


def _partner_gate_or_legacy(pg, where):
    """Committed gate for fallback pick routes. With the
    react-select input present, a click/native-select success
    is not a pick until chip + value='' + no 'Please select'
    (CI 51727033582/51728068443 false verifies). Without it
    (Tracker Capture native select), keep the legacy verdict."""
    if _partner_state(pg) is None:
        return True
    return _partner_verified(pg, where)


def select_partner(pg, where):
    """Partner selector may be a <select> (Tracker Capture), a
    @dhis2/ui dropdown button (web Capture), or radio/option list.
    Returns "picked", "absent", or "present-unpicked" -- the three
    must stay distinct: only "absent" on a truly-reached form can
    fire the Tracker Capture fallback gate; "present-unpicked" is
    a harness pick failure and kills. Absence is judged on the
    FULL body text, never dump_dom's 2500-char slice. A dropdown
    left open blocks every later click (the CI trap), so
    Escape-close on unresolved paths with no live chip (Escape
    clears a clearable react-select value, 77368 Fix9); every
    "picked" return passes the committed gate when the
    react-select input is present."""
    dump_dom(pg, f"aoc-probe-{where}")
    body = full_body(pg)
    present = (seed_mod.CATEGORY_NAME in body
               or seed_mod.PARTNER_A in body
               or seed_mod.PARTNER_B in body
               or _partner_state(pg) is not None)
    print("partner probe", where, "present", present,
          "body_len", len(body), flush=True)
    # Category-input route first (CI 51719926901): the select is
    # input#<seed CAT> and label clicks miss it. Verified inside.
    if _pick_partner_by_category_input(pg, where):
        partner_seen.append(where)
        return "picked"
    if _native_select_option(pg, seed_mod.PARTNER_A,
                             f"aoc-native-{where}") \
            and _partner_gate_or_legacy(pg, where + "-native"):
        partner_seen.append(where)
        dump_dom(pg, f"aoc-picked-{where}")
        return "picked"
    out = select_by_option(pg, seed_mod.PARTNER_A, f"aoc-select-{where}")
    if out and out.get("chosen") \
            and _partner_gate_or_legacy(pg, where + "-select"):
        partner_seen.append(where)
        pg.wait_for_timeout(1500)
        dump_dom(pg, f"aoc-picked-{where}")
        return "picked"
    if seed_mod.CATEGORY_NAME in body:
        click_text(pg, [seed_mod.CATEGORY_NAME], f"aoc-open-{where}")
        if click_text(pg, [seed_mod.PARTNER_A], f"aoc-pick-{where}") \
                and _partner_gate_or_legacy(pg, where + "-label"):
            partner_seen.append(where)
            return "picked"
        # Clicking the label text may not open a @dhis2/ui select;
        # retry via the label container's clickable control.
        opened = pg.evaluate("""(label) => {
          // Rendered label is "Implementing partner *" (required
          // marker); strip it or the exact match misses (CI
          // 51719926901 aoc open retry = None).
          const norm = s => (s || '').replace(/\\s+/g, ' ').trim()
            .replace(/\\s*[*:]$/, '');
          const lab = [...document.querySelectorAll(
              'label,div,span,td,th')]
            .find(e => norm(e.textContent) === label);
          if (!lab) return null;
          let box = lab;
          for (let i = 0; i < 6 && box; i++, box = box.parentElement) {
            const ctl = box.querySelector(
              'button,[role=button],select,input');
            if (ctl) { ctl.click();
              return ctl.tagName + ':' + norm(ctl.textContent).slice(0, 60); }
          }
          lab.click(); return 'label-click';
        }""", seed_mod.CATEGORY_NAME)
        print("aoc open retry", where, opened, flush=True)
        pg.wait_for_timeout(1500)
        dump_dom(pg, f"aoc-reopen-{where}")
        if click_text(pg, [seed_mod.PARTNER_A], f"aoc-pick2-{where}") \
                and _partner_gate_or_legacy(pg, where + "-reopen"):
            partner_seen.append(where)
            return "picked"
        if not _partner_is_picked(_partner_state(pg)):
            pg.keyboard.press("Escape")
            pg.wait_for_timeout(1000)
        dump_dom(pg, f"aoc-unresolved-{where}")
        print("partner selector present but Partner A not picked at",
              where, flush=True)
        return "present-unpicked"
    if seed_mod.PARTNER_A in body:
        if click_text(pg, [seed_mod.PARTNER_A], f"aoc-direct-{where}") \
                and _partner_gate_or_legacy(pg, where + "-direct"):
            partner_seen.append(where)
            return "picked"
        if not _partner_is_picked(_partner_state(pg)):
            pg.keyboard.press("Escape")
            pg.wait_for_timeout(1000)
        return "present-unpicked"
    print("partner selector absent at", where, flush=True)
    return "absent"


ADD_EVENT_BUTTONS = [f"New {seed_mod.STAGE_NAME} event", "New Event",
                     "Add event", "New event", "Create new event"]


def _event_form_probe(pg):
    """Snapshot proving (or disproving) the stage event form is up.

    Dashboard and event form share the stage name, profile labels
    and program/OU buttons, so none of those prove anything (CI
    51718202927 mistook the dashboard for the form). The form is
    proven by data-element labels -- Visit reason / Weight kg /
    Temperature / Visit notes, none of which appear on the
    dashboard -- plus its inputs/buttons/partner/date state,
    all logged so the next CI log alone settles what was reached.
    """
    try:
        return pg.evaluate("""(names) => {
          const norm = s => (s || '').replace(/\\s+/g, ' ').trim();
          const visible = e => {
            const r = e.getBoundingClientRect();
            const st = getComputedStyle(e);
            return r.width > 0 && r.height > 0
              && st.display !== 'none' && st.visibility !== 'hidden';
          };
          const body = document.body.innerText || '';
          const buttons = [...document.querySelectorAll(
              'button,a,[role=button],input[type=button],'
              + 'input[type=submit]')]
            .filter(visible)
            .map(e => norm(e.textContent || e.value || ''))
            .filter(t => t);
          const inputs = [...document.querySelectorAll(
              'input,textarea,select')]
            .filter(visible)
            .map(e => ({type: e.type || e.tagName,
                        ph: e.placeholder || '',
                        value: (e.value || '').slice(0, 40),
                        opts: e.tagName === 'SELECT'
                          ? [...e.options].map(o => o.text.trim())
                              .slice(0, 8) : undefined}))
            .slice(0, 30);
          const de = {};
          for (const lab of names.des) de[lab] = body.includes(lab);
          return {
            url: location.href,
            buttons: buttons.slice(0, 40),
            inputs,
            de_present: de,
            de_count: Object.values(de).filter(Boolean).length,
            partner: body.includes(names.category)
              || body.includes(names.partner),
            report_date: /report date|event date/i.test(body),
            save: buttons.some(t =>
              /^(save|complete)\\b/i.test(t)
              && !/^create saved/i.test(t)),
            dashboard: buttons.includes(names.new_stage_event)
              || body.includes('Stages and Events'),
            stage_picker: buttons.includes(names.stage),
          };
        }""", {"des": list(seed_mod.DE_VALUES),
               "category": seed_mod.CATEGORY_NAME,
               "partner": seed_mod.PARTNER_A,
               "stage": seed_mod.STAGE_NAME,
               "new_stage_event": f"New {seed_mod.STAGE_NAME} event"})
    except Exception as e:
        print("event-form probe fail",
              str(e).splitlines()[0][:300], flush=True)
        return {}


def _event_form_ready(probe):
    # >=3 of 4 DE labels (a collapsed section may hide one) plus
    # a save/complete action or the report/event date. The
    # dashboard has 0 DE labels, so this cannot false-positive
    # the way the old heading click did.
    return bool(probe.get("de_count", 0) >= 3
                and (probe.get("save") or probe.get("report_date")))


def open_event_form(pg):
    """From the enrollment dashboard, open the stage event form.

    Proven dashboard buttons (CI 51718202927): "New Parity Visit
    event" (stage-specific, preferred -- no picker), "New Event"
    (quick action, may open a stage picker), "Schedule an event"
    (never: scheduling is not creating). Button-only exact clicks;
    the bare stage name is a heading there and clicking it is a
    no-op. Returns the ready probe, or None if the form never
    appeared -- in which case partner/DE absence means nothing.
    """
    add_attempts = 0
    picker_attempts = 0
    for attempt in range(30):
        probe = _event_form_probe(pg)
        print("event-form probe", attempt, probe, flush=True)
        if _event_form_ready(probe):
            event_form_reached[0] = True
            dump_dom(pg, "event-form")
            # Partner/date may sit in a collapsed Details section
            # above the DEs; expand it before judging absence.
            if not probe.get("partner"):
                if click_button_exact(pg, ["Details"],
                                      "event-details"):
                    probe = _event_form_probe(pg)
                    print("event-form probe after Details", probe,
                          flush=True)
                    dump_dom(pg, "event-form-details")
            return probe
        if probe.get("stage_picker") and picker_attempts < 3 \
                and add_attempts:
            # "New Event" opened a stage picker: its stage entry
            # is a real button, unlike the dashboard heading.
            picker_attempts += 1
            if click_button_exact(pg, [seed_mod.STAGE_NAME],
                                  "event-stage-pick"):
                continue
        if add_attempts < 3 and (attempt == 0 or attempt % 8 == 7):
            add_attempts += 1
            clicked = click_button_exact(pg, ADD_EVENT_BUTTONS,
                                         "add-event")
            print("add-event attempt", add_attempts, "clicked",
                  clicked, flush=True)
            if clicked:
                continue
        pg.wait_for_timeout(1000)
    dump_dom(pg, "event-form-miss")
    return None


_VALIDATION_PATTERNS = ("please select", "a value is required",
                        "is required", "required field",
                        "please enter", "must be specified",
                        "invalid value")


def _validation_lines(pg):
    lines = [ln.strip() for ln in (full_body(pg) or "").splitlines()
             if ln.strip()]
    out = []
    for i, ln in enumerate(lines):
        if any(pat in ln.lower() for pat in _VALIDATION_PATTERNS):
            out.append(lines[max(0, i - 1):i + 2])
    return out


def _dialog_info(pg):
    """Visible modal/dialog text + its button labels, or None.
    CI 51727033582 had NO confirm dialog after Complete (DOM
    unchanged, no tracker POST) -- but other Capture builds ask
    'Complete this event?' and the old code only checked body
    substrings once, 3s after the click, then clicked a
    page-wide 'Complete' that could re-hit the form button."""
    try:
        return pg.evaluate("""() => {
          const norm = x => (x || '').replace(/\\s+/g, ' ').trim();
          const vis = e => {
            const r = e.getBoundingClientRect();
            const st = getComputedStyle(e);
            return r.width > 0 && r.height > 0
              && st.display !== 'none'
              && st.visibility !== 'hidden';
          };
          const dlg = [...document.querySelectorAll(
              '[role=dialog],[role=alertdialog],dialog')]
            .filter(vis)
            .sort((a, b) => {
              const ra = a.getBoundingClientRect();
              const rb = b.getBoundingClientRect();
              return ra.width * ra.height - rb.width * rb.height;
            })[0];
          const body = document.body.innerText || '';
          const phrase = /are you sure|complete this event|complete the event/i
            .test(body);
          if (!dlg && !phrase) return null;
          const root = dlg || document.body;
          return {
            text: norm(root.innerText || '').slice(0, 600),
            buttons: [...root.querySelectorAll(
                'button,[role=button],input[type=button],'
                + 'input[type=submit]')]
              .filter(vis)
              .map(e => norm(e.textContent || e.value || ''))
              .filter(t => t).slice(0, 12),
            scoped: !!dlg,
          };
        }""")
    except Exception as e:
        print("dialog probe fail",
              str(e).splitlines()[0][:200], flush=True)
        return None


def _confirm_dialog(pg, tag):
    """Click the confirm action INSIDE the dialog only (never a
    page-wide Complete/Yes that could land on the form behind
    it). Returns True if a dialog confirm was clicked."""
    info = _dialog_info(pg)
    if not info:
        return False
    print("complete dialog", tag, info, flush=True)
    dump_dom(pg, tag + "-dialog")
    for lab in ("Complete", "Yes", "Confirm", "OK", "Save"):
        if lab not in info.get("buttons", []):
            continue
        loc = pg.locator(
            "[role=dialog],[role=alertdialog],dialog") \
            .get_by_role("button", name=lab, exact=True) \
            if info.get("scoped") else \
            pg.get_by_role("button", name=lab, exact=True)
        if _try_click(pg, loc, tag + "-confirm",
                      f"dialog button {lab!r} exact"):
            return True
    print("complete dialog present but no confirm button clicked",
          tag, info, flush=True)
    return False


def complete_event(pg, tag):
    """Complete/save the filled event form; confirm any modal;
    poll until the save is proven. Complete variants first:
    "Save and exit" alone would leave the event ACTIVE, not
    completed like the Android journey.

    CI 51727033582: Complete clicked, no dialog, no tracker
    POST, DOM unchanged with 'Please select Implementing
    partner', event absent -- and the old code returned True
    because it only looked for 'a value is required'. Now:
    poll ~45s for (a) a confirm dialog -> click inside it,
    (b) validation errors -> fail fast with context,
    (c) tracker POSTs via the network listener, (d) leaving
    the event form, (e) server readback event_present. True
    only when the server has the event, or the form exited
    after a 2xx tracker POST. Anything else is False with the
    final DOM/dialog/validation/tracker evidence logged."""
    pre = _validation_lines(pg)
    if pre:
        print("complete blocked by pre-existing validation", tag,
              pre, flush=True)
        dump_dom(pg, tag + "-pre-validation")
        return False
    mark = len(tracker_net)
    if not click_text(pg, ["Save and complete", "Complete event",
                           "Complete and save", "Complete",
                           "Complete and exit", "Save and exit",
                           "Save"], tag):
        return False
    confirmed = 0
    for poll in range(23):
        pg.wait_for_timeout(2000)
        body = full_body(pg) or ""
        posts = _tracker_posts_since(mark)
        post_ok = any(e["status"] and 200 <= e["status"] < 300
                      for e in posts)
        on_form = "enrollmentEventNew" in pg.url \
            or bool(_event_form_probe(pg).get("save"))
        print("complete poll", tag, poll, "url", pg.url,
              "on_form", on_form, "tracker_posts", posts,
              flush=True)
        if poll == 0:
            dump_dom(pg, tag + "-after")
        # Confirm dialog first: it may sit over a form whose
        # body still contains required-field labels.
        if confirmed < 2 and _confirm_dialog(pg, tag):
            confirmed += 1
            dump_dom(pg, tag + "-after-confirm")
            continue
        validation = _validation_lines(pg)
        if validation and on_form and not post_ok:
            print("complete validation failed", tag, validation,
                  "tracker_posts", posts, flush=True)
            dump_dom(pg, tag + "-validation")
            return False
        # Server readback is the verdict-grade proof; poll it
        # once a POST landed or the form exited (not every
        # poll -- each readback is 2-3 API GETs).
        if post_ok or not on_form:
            try:
                after, detail = seed_mod.get_state(FIRST)
            except Exception as e:
                after, detail = None, {"readback_error": str(e)[:300]}
            print("complete readback", tag, poll, after, detail,
                  flush=True)
            if detail.get("event_present"):
                dump_dom(pg, tag + "-saved")
                return True
            if not on_form and post_ok and poll >= 6:
                # Form exited + POST accepted but readback still
                # empty after ~14s: async import may lag; the
                # caller's final readback judges. Not a silent
                # True on a no-op -- a POST demonstrably fired.
                print("complete form exited + tracker POST ok, "
                      "readback lagging", tag, posts, flush=True)
                return True
        if not on_form and not posts and poll >= 3:
            # Left the form with no POST and no event: a Cancel/
            # navigation, not a save.
            print("complete left form without tracker POST", tag,
                  pg.url, flush=True)
            dump_dom(pg, tag + "-left-form")
            return False
    print("complete timed out: no dialog confirmed, no tracker "
          "POST success, event not on server", tag,
          "url", pg.url, "dialog", _dialog_info(pg),
          "validation", _validation_lines(pg),
          "tracker_posts", _tracker_posts_since(mark), flush=True)
    dump_dom(pg, tag + "-timeout")
    return False

def fill_event_des(pg, tag_prefix):
    """Fill the 4 DEs; returns the first unfillable label or None.
    Caller must already have proven the event form is up, so a
    miss here is a real fill problem, logged with the probe."""
    for label, value in seed_mod.DE_VALUES.items():
        if not fill_label(pg, label, value,
                          tag_prefix + label.split()[0]):
            print("DE fill miss", label, "probe",
                  _event_form_probe(pg), flush=True)
            dump_dom(pg, tag_prefix + "miss")
            return label
    dump_dom(pg, tag_prefix + "filled")
    return None


def tracker_capture_event(pg, tei_id, enrollment_id):
    """GATED FALLBACK: create/complete the same enrollment's
    Parity Visit event in Tracker Capture (dhis-web-tracker-
    capture, bundled in 2.40, AOC-capable). Called ONLY from the
    gate in main: Capture event form truly reached, partner
    selector absent on registration + event forms. The Capture
    event form was left unsaved; if opening it auto-created an
    event row, that existing event is opened and completed here
    instead of adding a second one (stage is non-repeatable).
    Returns True only if Partner A was picked here and the
    complete/save action was taken; final server state is still
    judged by get_state, so a fallback that saves wrong data
    kills exactly like Capture would."""
    print("TRACKER-CAPTURE FALLBACK GATE FIRED tei", tei_id,
          "enrollment", enrollment_id, flush=True)
    website_app[0] = "tracker-capture-fallback"
    json.dump({"website_app": website_app[0],
               "gate": "capture event form reached, partner "
                       "selector absent at registration+event",
               "tei": tei_id, "enrollment": enrollment_id},
              open(f"{EVID}/website-app.json", "w"), indent=2)
    if not tei_id:
        print("tracker-capture fallback: no teiId in Capture URL, "
              "cannot deep-link dashboard", flush=True)
        return False
    tc_url = (seed_mod.BASE
              + "/dhis-web-tracker-capture/index.html#/dashboard"
              + f"?tei={tei_id}&program={seed_mod.PROGRAM}"
              + f"&ou={seed_mod.OU}")
    pg.goto(tc_url, wait_until="domcontentloaded", timeout=120000)
    pg.wait_for_timeout(8000)
    dump_dom(pg, "tc-dashboard")
    # Deep-link params are the documented route; if this build
    # ignores them, select OU/program by name once and re-probe.
    for attempt in range(20):
        probe = _event_form_probe(pg)
        body = full_body(pg)
        print("tc-dashboard probe", attempt, probe,
              "stage_in_body", seed_mod.STAGE_NAME in body,
              flush=True)
        if _event_form_ready(probe) \
                or seed_mod.STAGE_NAME in body:
            break
        if attempt == 5:
            click_text(pg, [seed_mod.OU_NAME], "tc-ou")
            click_text(pg, [seed_mod.PROGRAM_NAME], "tc-program")
            dump_dom(pg, "tc-selected")
        pg.wait_for_timeout(1500)
    else:
        dump_dom(pg, "tc-dashboard-miss")
        print("tracker-capture fallback: dashboard/stage never "
              "appeared", flush=True)
        return False

    partner_state = select_partner(pg, "tracker-capture-dashboard")

    def tc_event_ready():
        probe = _event_form_probe(pg)
        print("tc event-form probe", probe, flush=True)
        return probe if _event_form_ready(probe) else None

    ready = tc_event_ready()
    if not ready:
        # Add-new first (normal path); the modal asks stage / OU /
        # report date / category options before the DE form.
        if click_button_exact(pg, ["Add new", "Add New",
                                   "Add new event", "New event",
                                   "Add Event"], "tc-add-event") \
                or click_text(pg, ["Add new", "Add new event"],
                              "tc-add-event-text"):
            pg.wait_for_timeout(2500)
            dump_dom(pg, "tc-add-modal")
            if not _native_select_option(pg, seed_mod.STAGE_NAME,
                                         "tc-stage-select"):
                select_by_option(pg, seed_mod.STAGE_NAME,
                                 "tc-stage-select2")
            if partner_state != "picked":
                partner_state = select_partner(
                    pg, "tracker-capture-add-event")
            fill_date_if_empty(pg, ["Report date", "Event date",
                                    "Date"], "tc-event-date")
            ready = tc_event_ready()
            if not ready:
                # Modal confirm creates the event and opens its
                # DE form. Exact labels only, in modal order.
                if click_button_exact(
                        pg, ["Create", "OK", "Add", "Save"],
                        "tc-add-confirm"):
                    for _ in range(15):
                        pg.wait_for_timeout(1000)
                        ready = tc_event_ready()
                        if ready:
                            break
                    dump_dom(pg, "tc-event-form")
    if not ready:
        # Existing-event path: Capture may have auto-created the
        # (non-repeatable) stage event; open it via its stage /
        # event row instead of adding another.
        print("tc add-new did not reach DE form; trying existing "
              "event row", flush=True)
        dump_dom(pg, "tc-existing-probe")
        if click_text(pg, [seed_mod.STAGE_NAME], "tc-stage-row"):
            for _ in range(15):
                pg.wait_for_timeout(1000)
                ready = tc_event_ready()
                if ready:
                    break
            dump_dom(pg, "tc-event-form-existing")
    if not ready:
        print("tracker-capture fallback: DE event form never "
              "reached", flush=True)
        return False
    if partner_state != "picked":
        partner_state = select_partner(pg, "tracker-capture-event")
    if partner_state != "picked":
        print("tracker-capture fallback: partner selector",
              partner_state, "there too", flush=True)
        return False
    if not fill_date_if_empty(pg, ["Report date", "Event date",
                                   "Date"], "tc-event-date2"):
        print("tracker-capture fallback: report date not "
              "committed (see date attempt readbacks)", flush=True)
        return False
    missed = fill_event_des(pg, "tc-de-")
    if missed:
        print("tracker-capture fallback: DE not fillable", missed,
              flush=True)
        return False
    if not fill_date_if_empty(pg, ["Report date", "Event date",
                                   "Date"], "tc-event-date-verify"):
        print("tracker-capture fallback: report date did not "
              "stay committed through DE fills", flush=True)
        return False
    pg.wait_for_timeout(2000)
    if not complete_event(pg, "tc-event-complete"):
        print("tracker-capture fallback: complete/save missing or "
              "validation-rejected (see complete validation log)",
              flush=True)
        return False
    return True


def ensure_program_ou(pg):
    """Deep link preselects program+OU (proven in CI capture-home).
    Only touch the pickers if that preselection is missing, and
    always leave them closed: an open OU popover intercepts all
    subsequent clicks."""
    info = dump_dom(pg, "capture-home")
    body = info.get("body") or ""
    if seed_mod.PROGRAM_NAME in body and seed_mod.OU_NAME in body:
        print("program+OU preselected by deep link; pickers untouched",
              flush=True)
        return True
    print("preselection missing; trying pickers", flush=True)
    if seed_mod.PROGRAM_NAME not in body:
        click_text(pg, ["Program"], "program-picker")
        if not click_text(pg, [seed_mod.PROGRAM_NAME], "program-pick"):
            pg.keyboard.press("Escape")
            pg.wait_for_timeout(1000)
    info = dump_dom(pg, "capture-program")
    body = info.get("body") or ""
    if seed_mod.OU_NAME not in body:
        click_text(pg, ["Registering unit", "Organisation unit"],
                   "ou-picker")
        if not click_text(pg, [seed_mod.OU_NAME], "ou-pick"):
            pg.keyboard.press("Escape")
            pg.wait_for_timeout(1000)
    info = dump_dom(pg, "capture-selected")
    body = info.get("body") or ""
    ok = seed_mod.PROGRAM_NAME in body and seed_mod.OU_NAME in body
    print("program+OU selected", ok, flush=True)
    return ok


before = seed_mod.seed(FIRST)
print("website before", before, flush=True)

with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1400, "height": 1000})
    _attach_tracker_net(pg)
    pg.goto(seed_mod.BASE + "/", wait_until="networkidle", timeout=120000)
    pg.wait_for_timeout(3000)
    dump_dom(pg, "login")
    # DHIS2 2.40 login form: j_username / j_password, "Sign in".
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
    click_any(pg, ["button:has-text('Sign in')",
                   "input[type=submit]",
                   "button:has-text('Log in')",
                   "button:has-text('Login')",
                   "button[type=submit]"],
              "login-submit")
    pg.wait_for_timeout(5000)
    dump_dom(pg, "after-login")
    capture_url = (seed_mod.BASE + "/dhis-web-capture/index.html#/"
                   f"?orgUnitId={seed_mod.OU}&programId={seed_mod.PROGRAM}")
    pg.goto(capture_url, wait_until="networkidle", timeout=120000)
    pg.wait_for_timeout(8000)
    if not ensure_program_ou(pg):
        kill("web Capture program/org-unit selection not established "
             "(deep link did not preselect and pickers did not resolve)")
    if MODE != "explore":
        # Search-first, then register (Capture tracker flow). The
        # search submit is "Search by attributes"; the top "Search"
        # button is the already-active tab. Search is journey
        # fidelity, not verdict-critical: log and continue to New.
        if fill_label(pg, "First name", FIRST, "search-first"):
            click_text(pg, ["Search by attributes"], "search-submit")
            pg.wait_for_timeout(3000)
            dump_dom(pg, "search-results")
        else:
            print("search-first fill failed; proceeding to New",
                  flush=True)
        # Exact "New" in bundled 2.40 Capture only opens a menu
        # ("New parity person in Parity Tracker 58142" / "New...",
        # CI 51717299130) over the search form; newer Capture may
        # label the direct action "Create new <tracked entity
        # type>". Either way, open_registration_form clicks the
        # menu item (or "Create new") and waits for the real
        # registration form before any fill below.
        if not click_text(pg, ["New"], "register"):
            if not click_text(pg, ["Create new parity person",
                                   "Create new person", "Create new",
                                   "Register", "Add new"], "register"):
                kill("no register/create action in web Capture")
        if not open_registration_form(pg):
            kill("registration form did not appear after New -> "
                 f"{REGISTER_MENU_ITEM!r} (or Create new); "
                 "search form/menu still up, fills not attempted")
        reg_partner_state = select_partner(pg, "registration")
        print("registration partner state", reg_partner_state,
              flush=True)
        fill_date_if_empty(pg, ["Enrollment date", "Date of enrollment",
                                "Registration date"], "enrollment-date")
        for label, value in (("First name", FIRST),
                             ("Last name", seed_mod.LAST_NAME),
                             ("Age years", seed_mod.AGE),
                             ("Village", seed_mod.VILLAGE)):
            if not fill_label(pg, label, value,
                              "attr-" + label.split()[0]):
                kill(f"registration attribute field not fillable: {label}")
        dump_dom(pg, "reg-filled")
        if not click_text(pg, ["Save and continue", "Save and enroll",
                               "Save parity person", "Save person",
                               "Enroll", "Save"], "enroll-save"):
            kill("no enrollment save action in web Capture")
        pg.wait_for_timeout(5000)
        info = dump_dom(pg, "dashboard")
        body = (info.get("body") or "").lower()
        if "duplicate" in body or "already exists" in body:
            click_text(pg, ["Save anyway", "Continue", "Yes"],
                       "duplicate-confirm")
            pg.wait_for_timeout(5000)
            dump_dom(pg, "dashboard-after-duplicate")
        # Add + complete the stage event. IDs for the gated
        # Tracker Capture fallback come from the dashboard URL
        # (#/enrollment?enrollmentId=..&teiId=..) before leaving it.
        _m = re.search(r"teiId=([A-Za-z0-9]+)", pg.url)
        tei_id = _m.group(1) if _m else None
        _m = re.search(r"enrollmentId=([A-Za-z0-9]+)", pg.url)
        enrollment_id = _m.group(1) if _m else None
        print("dashboard ids tei", tei_id, "enrollment",
              enrollment_id, "url", pg.url, flush=True)
        probe = open_event_form(pg)
        if not probe:
            # Form never opened: partner/DE absence on the
            # dashboard is NOT evidence of AOC unsupported and
            # must NOT fire the fallback gate.
            kill("Capture stage event form never opened after "
                 f"button clicks {ADD_EVENT_BUTTONS} (see "
                 "event-form probe / event-form-miss DOM); "
                 "partner absence not judged, fallback gate "
                 "not fired")
        event_partner_state = select_partner(pg, "event")
        print("event partner state", event_partner_state,
              "registration partner state", reg_partner_state,
              flush=True)
        if event_partner_state == "present-unpicked" \
                or (reg_partner_state == "present-unpicked"
                    and not partner_seen):
            kill("Implementing partner selector present in web "
                 "Capture but Parity Partner A not pickable "
                 f"(registration={reg_partner_state}, "
                 f"event={event_partner_state}); harness pick "
                 "failure, fallback gate not fired")
        if event_partner_state == "absent" and not partner_seen:
            # GATE: registration + truly-reached event form both
            # lack the selector => bundled Capture predates
            # tracker AOC support (100.30). Abandon the unsaved
            # Capture event form; Tracker Capture completes the
            # same enrollment's event. Any failure there kills.
            if not tracker_capture_event(pg, tei_id,
                                         enrollment_id):
                kill("bundled web Capture has no Implementing "
                     "partner selector on registration or the "
                     "truly-reached event form (tracker AOC "
                     "unsupported, pre-100.30), and the gated "
                     "Tracker Capture fallback also failed to "
                     "pick Partner A / complete the event "
                     "(see tc-* DOM dumps)")
        else:
            if not fill_date_if_empty(
                    pg, ["Report date", "Event date", "Date"],
                    "event-date"):
                dump_dom(pg, "event-date-uncommitted")
                kill("Report date present on event form but no "
                     "calendar Today/date-cell (or typed "
                     "fallback) attempt survived blur-commit "
                     "with readback == today and no required "
                     "error (see date attempt readbacks); not "
                     "Completing past a known validation failure")
            missed = fill_event_des(pg, "de-")
            if missed:
                kill("event data element field not fillable on "
                     f"truly-reached event form: {missed} "
                     "(see event-form probe / de-miss DOM)")
            # Re-verify after DE fills: CI 51720725075's date
            # looked filled pre-DE yet Complete validated it
            # empty (sole 'A value is required', event unsaved).
            if not fill_date_if_empty(
                    pg, ["Report date", "Event date", "Date"],
                    "event-date-verify"):
                dump_dom(pg, "event-date-uncommitted")
                kill("Report date did not stay committed through "
                     "DE fills (see date attempt readbacks); not "
                     "Completing past a known validation failure")
            # Re-verify partner after date+DE fills (CI
            # 51727033582: 'Please select Implementing partner'
            # was already in de-filled/before-save, nobody
            # rechecked, Complete silently saved nothing).
            if _partner_validation_error(pg) \
                    or (_partner_state(pg) is not None
                        and not _partner_verified(
                            pg, "event-before-complete")):
                print("partner lost/unset before Complete; "
                      "re-picking", flush=True)
                recheck = select_partner(pg, "event-recheck")
                print("event partner recheck state", recheck,
                      flush=True)
                if recheck != "picked":
                    kill("Implementing partner not selected in "
                         "web Capture event form before Complete "
                         f"(recheck={recheck}, 'Please select' "
                         "validation present); not Completing "
                         "past a known validation failure")
                if not fill_date_if_empty(
                        pg, ["Report date", "Event date", "Date"],
                        "event-date-reverify"):
                    dump_dom(pg, "event-date-uncommitted")
                    kill("Report date did not stay committed "
                         "through partner re-pick; not Completing "
                         "past a known validation failure")
            validation = _validation_lines(pg)
            if validation:
                dump_dom(pg, "before-save-validation")
                kill("validation errors present before Complete "
                     f"in web Capture event form: {validation}; "
                     "not Completing past a known validation "
                     "failure")
            dump_dom(pg, "before-save")
            if not complete_event(pg, "event-complete"):
                kill("event complete/save missing, validation-"
                     "rejected, or saved nothing in web Capture "
                     "event form (see complete poll / dialog / "
                     "validation / tracker-net logs)")
            pg.wait_for_timeout(3000)
            dump_dom(pg, "after-save")
        # Poll server readback (async tracker import may lag the
        # Complete click); final get_state below judges, this
        # only stops a lagging import faking an absent event.
        for poll in range(15):
            after_poll, detail_poll = seed_mod.get_state(FIRST)
            print("readback poll", poll, after_poll, detail_poll,
                  "tracker_posts_total",
                  _tracker_posts_since(0), flush=True)
            if detail_poll.get("event_present"):
                break
            pg.wait_for_timeout(2000)
    b.close()

after, detail = seed_mod.get_state(FIRST)
print("website after", after, "detail", detail,
      "partner_seen", partner_seen, "website_app", website_app[0],
      "capture_event_form_reached", event_form_reached[0],
      flush=True)
json.dump({"website_app": website_app[0],
           "capture_event_form_reached": event_form_reached[0],
           "partner_selector_seen_at": partner_seen},
          open(f"{EVID}/website-app.json", "w"), indent=2)
write_result(before, after)
if MODE != "explore":
    if not partner_seen:
        kill("Implementing partner selector never picked in "
             f"{website_app[0]} registration or event form "
             "(bundled Capture may predate tracker AOC support "
             "100.30; see partner probes)", after)
    if after != seed_mod.RIGHT:
        kill(f"website ({website_app[0]}) final state {after} "
             f"!= right {seed_mod.RIGHT} detail={detail}", after)
    print("KILL-CHECK PASSED website right", after,
          "website_app", website_app[0], flush=True)
