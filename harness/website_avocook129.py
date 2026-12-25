#!/usr/bin/env python3
"""avocook-129 website kill-check: NC Cookbook web edit seeded recipe,
add 2nd ingredient + newline 2nd line in step, save; both kept."""
import os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from prove_avocook129 import seed, get, recipe_id, BASE, NAME, ING2, LINE2
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright

before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/login", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); login_generic(pg, USER, PASS, "web-login")
    pg.goto(BASE + "/apps/cookbook/", wait_until="networkidle",
            timeout=90000)
    pg.wait_for_timeout(6000); dump_dom(pg, "cookbook")
    if MODE != "explore":
        rid = recipe_id(); print("recipe id", rid, flush=True)
        pg.goto(BASE + f"/apps/cookbook/#/recipe/{rid}",
                wait_until="networkidle", timeout=90000)
        pg.wait_for_timeout(5000); dump_dom(pg, "recipe-direct")
        pg.wait_for_timeout(4000); dump_dom(pg, "recipe")
        btns = pg.evaluate("""() => [...document.querySelectorAll(
          'button,a')].map(e => (e.innerText||e.getAttribute('aria-label')
          ||e.title||'').trim()).filter(Boolean)""")
        print("BUTTONS", btns, flush=True)
        clicked = pg.evaluate("""() => { const e = [...document
          .querySelectorAll('button,a,[role=button],div,span')]
          .filter(x => (x.innerText||'').trim() === 'Edit')
          .sort((a,b) => a.innerText.length - b.innerText.length)[0];
          if (e) { e.click(); return e.tagName + ':' + e.className; }
          return null; }""")
        print("edit evaluate click", clicked, flush=True)
        pg.wait_for_timeout(4000)
        if not clicked:
            pg.goto(BASE + f"/apps/cookbook/#/recipe/{rid}/edit",
                    wait_until="networkidle", timeout=90000)
            pg.wait_for_timeout(5000)
        btns = pg.evaluate("""() => [...document.querySelectorAll(
          'button,a,input,textarea')].map(e => e.tagName + ':' +
          (e.innerText||e.placeholder||e.getAttribute('aria-label')
          ||e.name||'').trim().slice(0,60)).filter(x => x.length > 2)""")
        print("EDITOR CONTROLS", btns, flush=True)
        pg.wait_for_timeout(4000); dump_dom(pg, "editor")
        # ingredients textarea / inputs: append second ingredient
        filled_ing = False
        for sel in ["textarea[name*='ingredient' i]",
                    "textarea[placeholder*='ingredient' i]"]:
            try:
                cur = pg.input_value(sel, timeout=3000)
                pg.fill(sel, cur.rstrip() + "\n2 " + ING2, timeout=5000)
                filled_ing = True; break
            except Exception as e:
                print("ing textarea miss", sel, e, flush=True)
        if not filled_ing:
            try_click(pg, ["button:has-text('Add ingredient')",
                           "button:has-text('Add Ingredient')"], "add-ing")
            pg.wait_for_timeout(2000); dump_dom(pg, "ing-form")
            fill_any(pg, ["input[placeholder*='ingredient' i]"],
                     "2 " + ING2, "ing2")
        # instructions: append newline + second line
        filled_step = False
        for sel in ["textarea[name*='instruction' i]",
                    "textarea[placeholder*='instruction' i]",
                    "textarea[name*='step' i]"]:
            try:
                cur = pg.input_value(sel, timeout=3000)
                pg.fill(sel, cur.rstrip() + "\n" + LINE2, timeout=5000)
                filled_step = True; break
            except Exception as e:
                print("step textarea miss", sel, e, flush=True)
        print("filled", filled_ing, filled_step, flush=True)
        dump_dom(pg, "before-save")
        click_any(pg, ["button:has-text('Save')",
                       "button:has-text('Update')"], "save")
        pg.wait_for_timeout(6000); dump_dom(pg, "after-save")
    b.close()
after = get()
for _ in range(5):
    if after.get("second_ingredient"):
        break
    time.sleep(3); after = get()
write_result(before, after)
