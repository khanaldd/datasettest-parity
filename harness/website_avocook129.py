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
        fields = pg.evaluate("""() => [...document.querySelectorAll(
          'input,textarea')].map((e,i) => ({i, tag:e.tagName,
          value:e.value, ph:e.placeholder||'', id:e.id||'',
          name:e.name||''}))""")
        print("FIELDS", fields, flush=True)
        # instructions textarea containing first line
        filled_step = False
        for f in fields:
            if f["tag"] == "TEXTAREA" and "ParityFirstLine" in f["value"]:
                pg.locator("input,textarea").nth(f["i"]).fill(
                    f["value"].rstrip() + "\n" + LINE2, timeout=5000)
                filled_step = True; break
        # ingredient: click Add after first-ingredient input, fill new
        filled_ing = False
        adds = pg.evaluate("""() => [...document.querySelectorAll('button')]
          .map((e,i) => ({i, t:(e.innerText||'').trim()}))
          .filter(x => x.t === 'Add')""")
        print("ADD BUTTONS", adds, flush=True)
        for a in adds:
            pg.evaluate("(i) => document.querySelectorAll('button')[i].click()", a["i"])
            pg.wait_for_timeout(1500)
            fields2 = pg.evaluate("""() => [...document.querySelectorAll(
              'input,textarea')].map((e,i) => ({i, tag:e.tagName,
              value:e.value, ph:e.placeholder||''}))""")
            print("FIELDS2", fields2, flush=True)
            empties = [f for f in fields2 if f["tag"] == "INPUT"
                       and not f["value"] and not f["ph"]
                       and f["i"] > 20]
            if empties:
                pg.locator("input,textarea").nth(
                    empties[-1]["i"]).fill("2 " + ING2, timeout=5000)
                filled_ing = True; break
        print("filled", filled_ing, filled_step, flush=True)
        dump_dom(pg, "before-save")
        saved = pg.evaluate("""() => { const e = [...document
          .querySelectorAll('button')].filter(x =>
          ['Save','Update'].includes((x.innerText||'').trim()))
          .sort((a,b)=>b.getBoundingClientRect().y-
                       a.getBoundingClientRect().y)[0];
          if (e) { e.click(); return e.innerText; } return null; }""")
        print("save evaluate", saved, flush=True)
        if not saved:
            raise RuntimeError("website gate: no Save button")
        pg.wait_for_timeout(6000); dump_dom(pg, "after-save")
    b.close()
after = get()
for _ in range(5):
    if after.get("second_ingredient"):
        break
    time.sleep(3); after = get()
write_result(before, after)
