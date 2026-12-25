#!/usr/bin/env python3
"""wger-1084 website: log same routine exercises for today in wger web UI.
Expect log date today. Login via /en/user/login (51718106024: generic
login on landing page silently stayed logged out)."""
import os, sys, json
sys.path.insert(0, os.path.dirname(__file__))
from prove_wger1084 import seed, get, BASE
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright

before = seed(); print("website before", before, flush=True)

def links(pg, tag):
    try:
        out = pg.evaluate("""() => [...document.querySelectorAll('a')]
          .map(e=>({t:(e.textContent||'').trim().slice(0,60), href:e.getAttribute('href')}))
          .filter(x=>x.href && !x.href.startsWith('#')).slice(0,80)""")
        print("LINKS", tag, json.dumps(out)[:5000], flush=True)
    except Exception as e:
        print("links fail", tag, e, flush=True)

with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/en/user/login", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(2000); dump_dom(pg, "login")
    pg.fill("input[name=username]", USER)
    pg.fill("input[name=password]", PASS)
    dump_dom(pg, "before-save")
    try_click(pg, ["input[type=submit]", "button[type=submit]",
                   "button:has-text('Login')", "button:has-text('Log in')"], "login-submit")
    pg.wait_for_timeout(3000); dump_dom(pg, "after-login"); links(pg, "after-login")
    pg.goto(BASE + "/en/routine/overview", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "routine-overview"); links(pg, "overview")
    if try_click(pg, ["text=Parity Routine 1084"], "routine"):
        pg.wait_for_timeout(4000); dump_dom(pg, "routine"); links(pg, "routine")
    # Log entry UI (React in routine view): dump then try common labels
    for label in ["Log", "Add log", "New entry", "Add entry"]:
        if try_click(pg, [f"button:has-text('{label}')", f"a:has-text('{label}')",
                          f"text={label}"], f"open-{label}"):
            pg.wait_for_timeout(2500); dump_dom(pg, f"after-{label}"); links(pg, label)
            break
    dump_dom(pg, "before-save2")
    for pat, val in [("repetition|reps", "9"), ("weight", "42")]:
        try: fill_by_label(pg, pat, val, pat)
        except Exception as e: print("fill miss", pat, e, flush=True)
    try_click(pg, ["button:has-text('Save')", "input[type=submit]",
                   "button[type=submit]"], "save-log")
    pg.wait_for_timeout(3500); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
