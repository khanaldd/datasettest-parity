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
    pg.on("console", lambda m: print("CONSOLE", m.type, m.text[:300], flush=True))
    pg.on("pageerror", lambda e: print("PAGEERROR", str(e)[:300], flush=True))
    pg.on("response", lambda r: print("RESP", r.status, r.url, flush=True)
          if "/api/" in r.url else None)
    pg.on("request", lambda r: print("REQ", r.method, r.url, (r.post_data or "")[:500], flush=True)
          if "/api/" in r.url and r.method != "GET" else None)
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
    # Add training log (51720226851: aria-label button -> /routine/1/day/1/add-logs)
    if try_click(pg, ["a[href$='/add-logs']", "[aria-label='Add training log']"],
                 "add-training-log"):
        pg.wait_for_timeout(4000); dump_dom(pg, "add-logs"); links(pg, "add-logs")
    dump_dom(pg, "before-save2")
    # React form: JS value-set (fill_by_label) does not register state
    # (51720983679 Submit no-op). Type via Playwright into both
    # exercises' logs.N.repetitions/weight inputs.
    for n in (0, 1):
        for field, val in [("repetitions", "9"), ("weight", "42")]:
            sel = f"input[name='logs.{n}.{field}']"
            try:
                pg.click(sel, timeout=4000)
                pg.keyboard.press("Control+A"); pg.keyboard.type(val, delay=60)
                pg.keyboard.press("Tab")
                print("typed", sel, val, flush=True)
            except Exception as e:
                print("type miss", sel, str(e)[:200], flush=True)
    print("INPUT VALUES", pg.evaluate(
        "() => [...document.querySelectorAll('input')].map(e=>({name:e.name,value:e.value}))"),
        flush=True)
    dump_dom(pg, "filled")
    # Two Submit buttons (session form top, logs form bottom):
    # click the LAST one (51724964958 first Submit posted session only)
    subs = pg.locator("button:text-is('Submit')")
    print("submit buttons", subs.count(), flush=True)
    if subs.count():
        subs.last.scroll_into_view_if_needed(); subs.last.click()
        print("clicked last Submit", flush=True)
    else:
        try_click(pg, ["button:text-is('Save')", "button[type=submit]"], "save-log")
    pg.wait_for_timeout(9000); dump_dom(pg, "after-save"); links(pg, "after-save")
    print("BODY after-save", pg.evaluate("() => document.body.innerText")[:1500], flush=True)
    b.close()
after = get(); write_result(before, after)
