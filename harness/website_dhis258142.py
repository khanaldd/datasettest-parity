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
would not prove the website can do the task. (Tracker Capture, also
bundled in 2.40 and AOC-capable, is a parent-ruling fallback only;
not used here -- the CI failure below never reached the AOC form,
so it says nothing about AOC support either way.)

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
"""
import datetime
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

# Substring-click traps on the Capture home / dashboard: never let a
# generic label land on these composite buttons.
TRAP_PREFIXES = ("registering unit", "create saved list",
                 "search by attributes", "clear selections")


def kill(reason, after=None):
    out = {"case": "dhis2-58142", "kill_check": "FAILED",
           "reason": reason, "after": after,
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


def fill_label(pg, label, value, tag):
    """Fill the input belonging to a visible form label.

    Capture (@dhis2/ui React) inputs carry no id/name/placeholder
    and their label text is a sibling div, so placeholder and
    label-association fills miss (CI: search-first fill miss).
    Mark the input in the smallest label container via JS, then do
    a real Playwright fill so React state actually updates."""
    marked = pg.evaluate("""(label) => {
      document.querySelectorAll('[data-parity-fill]')
        .forEach(e => e.removeAttribute('data-parity-fill'));
      const norm = s => (s || '').replace(/\\s+/g, ' ').trim()
        .replace(/\\s*\\*$/, '');
      const cands = [...document.querySelectorAll('label,div,span,p')]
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
            loc.fill(value, timeout=4000)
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


def fill_date_if_empty(pg, labels, tag):
    """Enrollment/event date fields: leave a prefilled date alone,
    fill today only if the field is present and empty."""
    today = datetime.date.today().isoformat()
    for label in labels:
        marked = pg.evaluate("""(label) => {
          document.querySelectorAll('[data-parity-fill]')
            .forEach(e => e.removeAttribute('data-parity-fill'));
          const norm = s => (s || '').replace(/\\s+/g, ' ').trim()
            .replace(/\\s*\\*$/, '');
          const cands = [...document.querySelectorAll('label,div,span,p')]
            .filter(e => norm(e.textContent) === label);
          for (const lab of cands) {
            let box = lab;
            for (let i = 0; i < 7 && box; i++, box = box.parentElement) {
              const inps = [...box.querySelectorAll('input')]
                .filter(e => e.offsetParent !== null
                  && !['hidden','checkbox','radio','file','submit',
                       'button'].includes(e.type));
              if (inps.length) {
                inps[0].setAttribute('data-parity-fill', '1');
                return {label, type: inps[0].type,
                        value: inps[0].value || ''};
              }
            }
          }
          return null;
        }""", label)
        print("date probe", tag, label, marked, flush=True)
        if not marked:
            continue
        if marked.get("value"):
            return True
        try:
            pg.locator("[data-parity-fill='1']").fill(today,
                                                      timeout=4000)
            print("date filled", tag, label, today, flush=True)
            return True
        except Exception as e:
            print("date fill fail", tag, label,
                  str(e).splitlines()[0][:300], flush=True)
            return False
    return False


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


def select_partner(pg, where):
    """Partner selector in web Capture may be a <select>, a dropdown
    button, or radio/option list. Try select-by-option, then click
    category label -> Partner A, then direct Partner A click.
    A dropdown left open blocks every later click (the CI trap),
    so Escape-close on any unresolved path."""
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
        # Clicking the label text may not open a @dhis2/ui select;
        # retry via the label container's clickable control.
        opened = pg.evaluate("""(label) => {
          const norm = s => (s || '').replace(/\\s+/g, ' ').trim();
          const lab = [...document.querySelectorAll('label,div,span')]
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
        if click_text(pg, [seed_mod.PARTNER_A], f"aoc-pick2-{where}"):
            partner_seen.append(where)
            return True
        pg.keyboard.press("Escape")
        pg.wait_for_timeout(1000)
        dump_dom(pg, f"aoc-unresolved-{where}")
        print("partner selector present but Partner A not picked at",
              where, flush=True)
        return False
    if seed_mod.PARTNER_A in body:
        if click_text(pg, [seed_mod.PARTNER_A], f"aoc-direct-{where}"):
            partner_seen.append(where)
            return True
        pg.keyboard.press("Escape")
        pg.wait_for_timeout(1000)
    print("partner selector absent at", where, flush=True)
    return False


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
        select_partner(pg, "registration")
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
        # Add + complete the stage event.
        if not click_text(pg, ["Add event", "New event",
                               "Create new event", seed_mod.STAGE_NAME,
                               "Add"], "add-event"):
            kill("no add-event action on enrollment dashboard")
        pg.wait_for_timeout(3000)
        dump_dom(pg, "event-form")
        select_partner(pg, "event")
        fill_date_if_empty(pg, ["Event date", "Report date", "Date"],
                           "event-date")
        for label, value in seed_mod.DE_VALUES.items():
            if not fill_label(pg, label, value,
                              "de-" + label.split()[0]):
                kill(f"event data element field not fillable: {label}")
        dump_dom(pg, "before-save")
        if not click_text(pg, ["Save and complete", "Complete and save",
                               "Complete", "Save and exit", "Save"],
                          "event-complete"):
            kill("no event complete/save action in web Capture")
        pg.wait_for_timeout(3000)
        info = dump_dom(pg, "after-save")
        body = (info.get("body") or "").lower()
        if "are you sure" in body or "complete this event" in body:
            click_text(pg, ["Complete", "Yes", "OK", "Confirm"],
                       "complete-confirm")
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
