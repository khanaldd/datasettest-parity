#!/usr/bin/env python3
"""dhis2-77368 website arm (LOCAL PREP ONLY, not run, NOT PROVEN).
RUN FIRST (mode=website) as kill-check: web Capture must block
completing the X=No event without mandatory Y, then save Y=BETA.
If web saves completed-without-Y, the oracle is dead and the case
has no valid diff on this shape - stop, do not burn app arms.
Same goal as app: X=No + T/U/V/W/A1/A2, complete; fill Y=Beta only
if blocked. Capture launch URL discovered via /api/apps."""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from prove_dhis277368 import seed, get, client, wait_event, BASE, FILL
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright

before = seed()
print("website before", before, flush=True)
code, apps = client().json("GET", "/api/apps")
capture_url = BASE + "/dhis-web-capture/"
if isinstance(apps, list):
    for a in apps:
        print("app", a.get("name"), a.get("launchUrl"), flush=True)
        if "capture" in (a.get("name") or "").lower() \
                and a.get("launchUrl"):
            capture_url = a["launchUrl"]
            if capture_url.startswith("/"):
                capture_url = BASE + capture_url
print("capture_url", capture_url, flush=True)


def fill_field(pg, label, val, tag):
    """Fill input/select in the form group whose label contains text."""
    out = pg.evaluate("""([label, val]) => {
      const labs = [...document.querySelectorAll('label,div,span')]
        .filter(e => (e.textContent||'').includes(label)
                     && e.children.length < 6);
      for (const lab of labs) {
        let box = lab;
        for (let i = 0; i < 5 && box; i++, box = box.parentElement) {
          const inp = box.querySelector(
            'input:not([type=hidden]):not([type=checkbox])'
            + ':not([type=radio]), textarea');
          if (inp) { inp.focus(); inp.value = val;
            inp.dispatchEvent(new Event('input',{bubbles:true}));
            inp.dispatchEvent(new Event('change',{bubbles:true}));
            inp.blur(); return {ok:true, id:inp.id}; }
        }
      }
      return {ok:false};
    }""", [label, val])
    print("fill_field", tag, label, out, flush=True)
    if not out.get("ok"):
        # Fall back to real typing via label-associated control.
        try:
            pg.get_by_label(label, exact=False).first.fill(val,
                                                           timeout=4000)
            print("fill_field via get_by_label", tag, flush=True)
            return
        except Exception as e:
            print("get_by_label miss", tag, str(e)[:200], flush=True)
        raise RuntimeError(f"web field not found {label}")
    pg.wait_for_timeout(600)


def click_text(pg, text, tag, timeout=6000):
    try:
        pg.get_by_text(text, exact=False).first.click(timeout=timeout)
        print("clicked text", tag, text, flush=True)
        pg.wait_for_timeout(2000)
        return True
    except Exception as e:
        print("click_text miss", tag, text, str(e)[:200], flush=True)
        return False


with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1400, "height": 1000})
    pg.goto(BASE + "/", wait_until="domcontentloaded", timeout=120000)
    pg.wait_for_timeout(3000)
    dump_dom(pg, "login")
    fill_any(pg, ["#j_username", "input[name=j_username]",
                  "input[name=username]", "input[type=text]"],
             "admin", "web-user")
    fill_any(pg, ["#j_password", "input[name=j_password]",
                  "input[type=password]"], "district", "web-pass")
    click_any(pg, ["#submit", "button:has-text('Log in')",
                   "button:has-text('Login')", "input[type=submit]",
                   "button[type=submit]"], "web-login-submit")
    pg.wait_for_timeout(5000)
    dump_dom(pg, "after-login")
    pg.goto(capture_url, wait_until="domcontentloaded", timeout=120000)
    pg.wait_for_timeout(8000)
    dump_dom(pg, "capture-home")
    if MODE != "explore":
        # Org unit + program selection (order varies by Capture build).
        click_text(pg, "ParityOrg77368", "orgunit")
        dump_dom(pg, "after-orgunit")
        click_text(pg, "Parity77368", "program")
        pg.wait_for_timeout(4000)
        dump_dom(pg, "after-program")
        if not click_text(pg, "Parity Person 77368", "tei", 4000):
            # Search box for the TEI attribute.
            for sel in ["input[placeholder*='Search' i]",
                        "input[type=search]", "input[type=text]"]:
                try:
                    pg.fill(sel, "Parity Person 77368", timeout=4000)
                    pg.keyboard.press("Enter")
                    break
                except Exception as e:
                    print("tei search fill miss", sel, str(e)[:150],
                          flush=True)
            pg.wait_for_timeout(4000)
            dump_dom(pg, "tei-search")
            click_text(pg, "Parity Person 77368", "tei2")
        pg.wait_for_timeout(4000)
        dump_dom(pg, "dashboard")
        # Create event in the stage.
        for txt in ("ParityStage77368", "Add new", "Create new event",
                    "New event", "Add"):
            if click_text(pg, txt, "stage-" + txt, 4000):
                dump_dom(pg, "after-" + txt.replace(" ", "-"))
                if "X trigger" in pg.evaluate(
                        "() => document.body.innerText"):
                    break
        pg.wait_for_timeout(3000)
        dump_dom(pg, "event-form")
        body = pg.evaluate("() => document.body.innerText")
        if "X trigger" not in body:
            raise RuntimeError("web gate: event form (X trigger) not "
                               "reached; see DOM dumps")
        # X = No (radio/option near the X label).
        if not click_text(pg, "No", "x-no", 4000):
            raise RuntimeError("web gate: no No control for X")
        pg.wait_for_timeout(2000)
        dump_dom(pg, "x-answered")
        for _k, lab, val in FILL:
            fill_field(pg, lab, val, lab)
        dump_dom(pg, "before-complete")
        # Complete attempt WITHOUT Y: web must block (kill-check).
        for txt in ("Complete", "Save and exit", "Save"):
            if click_text(pg, txt, "complete-" + txt, 4000):
                break
        pg.wait_for_timeout(4000)
        dump_dom(pg, "after-complete-attempt")
        mid = get()
        print("website after attempt without Y (must NOT be "
              "COMPLETED with y=null):", mid, flush=True)
        json.dump({"mid": mid},
                  open(f"{EVID}/website-mid.json", "w"), indent=2)
        if mid["status"] == "COMPLETED" and mid["y"] is None:
            raise RuntimeError("WEBSITE KILL-CHECK FAILED: web Capture "
                               "saved completed without mandatory Y; "
                               "no valid oracle on this shape")
        # Blocked as expected: fill Y=Beta, complete again.
        if not click_text(pg, "Beta", "y-beta", 4000):
            click_text(pg, "Parity77368 Y choice", "y-open", 4000)
            pg.wait_for_timeout(2000)
            dump_dom(pg, "y-options")
            if not click_text(pg, "Beta", "y-beta2", 6000):
                select_by_option(pg, "Beta", "y-select")
        pg.wait_for_timeout(2000)
        dump_dom(pg, "y-filled")
        for txt in ("Complete", "Save and exit", "Save"):
            if click_text(pg, txt, "complete2-" + txt, 4000):
                break
        pg.wait_for_timeout(4000)
        dump_dom(pg, "after-complete2")
    b.close()

after = wait_event("website", timeout=180) if MODE != "explore" else get()
write_result(before, after)
