#!/usr/bin/env python3
"""kitshn-338 Tandoor web shopping website (LOCAL PREP ONLY, not run, NOT PROVEN).
Explore: DOM dumps only. before-save/after-save dumps around save."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_kitshn338 import seed, get, PORT
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright
WEB = f"http://127.0.0.1:{PORT}/"
before = seed(); print("website before", str(before)[:900], flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(WEB, wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "landing")
    try: login_generic(pg, USER, PASS, "web-login")
    except Exception as e: print("login miss (explore)", e, flush=True)
    # Tandoor welcome onboarding blocks routes (51320159193).
    for _ in range(3):
        if try_click(pg, ["button:has-text('Skip')", "text=Skip"], "welcome-skip"):
            pg.wait_for_timeout(2000); dump_dom(pg, "after-skip"); break
        pg.wait_for_timeout(1000)
    if MODE != "explore":
        try_click(pg, ["text=Shopping List", "text=Shopping"], "shopping"); dump_dom(pg, "shopping")
        dump_dom(pg, "form")
        # Single free-text entry: "e.g. 100 g Potatoes"
        pg.evaluate("""() => { const el=[...document.querySelectorAll('input')]
          .find(e=>e.type=='text'); if (el) { el.focus();
            el.value='2 tbsp olive oil';
            el.dispatchEvent(new Event('input',{bubbles:true}));
            el.dispatchEvent(new Event('change',{bubbles:true})); } }""")
        pg.wait_for_timeout(1500); dump_dom(pg, "typed")
        dump_dom(pg, "before-save")
        pg.keyboard.press("Enter")
        try_click(pg, ["button:has-text('Save')", "button:has-text('Add')", "button[type=submit]"], "save")
        pg.wait_for_timeout(3000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
