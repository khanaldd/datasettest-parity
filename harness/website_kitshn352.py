#!/usr/bin/env python3
"""kitshn-352 website arm (LOCAL PREP ONLY, not run, NOT PROVEN).
Same task as app; expect right={'shopping_entries_exclude': ['salt', 'water']}. Explore: DOM dumps only."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_kitshn352 import seed, get, BASE
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright
WEB_LABELS = ['Parity Stew', 'Add to shopping', 'Add']
before = seed(); print("website before", str(before)[:800], flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "landing")
    try: login_generic(pg, USER, PASS, "web-login")
    except Exception as e: print("login miss (explore)", e, flush=True)
    # Tandoor welcome onboarding blocks routes (51320159193).
    for _ in range(3):
        if try_click(pg, ["button:has-text('Skip')", "text=Skip"], "welcome-skip"):
            pg.wait_for_timeout(2000); dump_dom(pg, "after-skip"); break
        pg.wait_for_timeout(1000)
    if MODE != "explore":
        try_click(pg, ["text=Parity Stew"], "recipe")
        pg.wait_for_timeout(2500); dump_dom(pg, "recipe-open")
        # Check only non-ignored ingredients (flour/tomato/onion);
        # salt/water ignore_shopping must stay unchecked on web.
        out = pg.evaluate("""() => {
          const rows=[...document.querySelectorAll('tr,li,div')];
          const res=[];
          for (const name of ['flour','tomato','onion']) {
            const row=rows.find(e=>e.textContent.trim().endsWith(name) &&
              e.querySelector('input[type=checkbox]'));
            if (row) { const cb=row.querySelector('input[type=checkbox]');
              if (!cb.checked) cb.click(); res.push(name+':'+cb.checked); }
            else res.push(name+':norow');
          }
          return res; }""")
        print("web ingredient checks", out, flush=True)
        pg.wait_for_timeout(1500); dump_dom(pg, "checked")
        # Shopping action is an icon button; dump html then click by
        # aria/title/text, else buttons near ingredient list.
        btns = pg.evaluate("""() => [...document.querySelectorAll('button,a')]
          .map((e,i)=>({i,t:(e.textContent||'').trim().slice(0,60),
            aria:e.getAttribute('aria-label')||'',title:e.title||'',
            html:e.outerHTML.slice(0,220)}))""")
        print("web buttons", btns, flush=True)
        clicked = pg.evaluate("""() => {
          const els=[...document.querySelectorAll('button,a')];
          const el=els.find(e=>/shopping|cart/i.test(
            (e.getAttribute('aria-label')||'')+' '+(e.title||'')+' '+
            e.textContent+' '+e.outerHTML));
          if (el) { el.click(); return el.outerHTML.slice(0,220); }
          return null; }""")
        print("web shopping clicked", clicked, flush=True)
        pg.wait_for_timeout(2500); dump_dom(pg, "shopping-dialog")
        try_click(pg, ["button:has-text('Add')", "text=Add",
                       "button:has-text('Confirm')"], "confirm-add")
        pg.wait_for_timeout(3000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
