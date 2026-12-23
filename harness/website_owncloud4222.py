#!/usr/bin/env python3
"""owncloud-4222 website arm (LOCAL PREP ONLY): ownCloud web Files, copy
parity-notes same folder (keep both), rename, move to Archive 4222.
Explore: seed+login+DOM only."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_owncloud4222 import seed, get, BASE
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright

before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); login_generic(pg, USER, PASS, "web-login")
    dump_dom(pg, "home")
    # First-run "safe home" dialog blocks file clicks (51323348249)
    for _ in range(3):
        try: pg.keyboard.press("Escape")
        except Exception: pass
        pg.wait_for_timeout(800)
        closed=pg.evaluate("""()=>{const els=[...document.querySelectorAll('a,button,span,div')];
          const x=els.find(e=>['×','x','Close'].includes((e.textContent||'').trim())&&e.offsetParent);
          if(x){x.click();return x.textContent.trim();} return null;}""")
        print("dialog close",closed,flush=True)
        if not pg.locator("text=A safe home for all your data").count(): break
    dump_dom(pg, "home-dismissed")
    if MODE != "explore":
        pg.goto(BASE + "/apps/files/?dir=/Parity%20Files%204222",
                wait_until="networkidle", timeout=90000)
        pg.wait_for_timeout(3000)
        pg.wait_for_timeout(2500); dump_dom(pg, "in-folder")
        row = pg.locator("tr:has-text('parity-notes'), [data-file='parity-notes']").first
        # ownCloud web: ... actions menu in row (51331366390 screenshot)
        box=row.bounding_box(); print("row box",box,flush=True)
        if box:
            # select checkbox first: toolbar may expose Copy/Move
            pg.mouse.move(box["x"]+30, box["y"]+box["height"]/2); pg.wait_for_timeout(800)
            pg.mouse.click(box["x"]+30, box["y"]+box["height"]/2); pg.wait_for_timeout(1500)
            dump_dom(pg, "selected")
            print("selected dom", pg.evaluate("() => [...document.querySelectorAll('a,button,li')].map(e=>(e.textContent||'').trim()).filter(x=>x).slice(0,80)"), flush=True)
            pg.mouse.move(box["x"]+box["width"]*0.82, box["y"]+box["height"]/2); pg.wait_for_timeout(800)
            pg.mouse.click(box["x"]+box["width"]*0.82, box["y"]+box["height"]/2); pg.wait_for_timeout(1500)
        print("menu dom", pg.evaluate("() => [...document.querySelectorAll('a,li')].map(e=>(e.textContent||'').trim()).filter(x=>x).slice(0,60)"), flush=True)
        pg.wait_for_timeout(1500); dump_dom(pg, "file-menu")
        print("actions click", pg.evaluate("""()=>{const els=[...document.querySelectorAll('a,button,li,span')];
          const a=els.filter(e=>(e.textContent||'').trim()=='Actions'&&e.offsetParent).pop();
          if(a){a.click();return true;} return false;}"""), flush=True)
        pg.wait_for_timeout(1500); dump_dom(pg, "actions-menu")
        print("actions dom", pg.evaluate("() => [...document.querySelectorAll('a,li')].map(e=>(e.textContent||'').trim()).filter(x=>x).slice(-40)"), flush=True)
        click_any(pg, ["text=Copy", "a:has-text('Copy')", "li:has-text('Copy')"], "copy")
        pg.wait_for_timeout(2000); dump_dom(pg, "copy-dest")
        dump_dom(pg, "before-save")
        click_any(pg, ["button:has-text('Copy')", "button:has-text('Paste')",
                       "button:has-text('Keep both')", "button[type=submit]"], "copy-confirm")
        pg.wait_for_timeout(3000); dump_dom(pg, "after-save")
        # rename copy then move (labels explore-locked)
        for action, val in [("Rename", "parity-notes-copy"), ("Move", None)]:
            row = pg.locator("tr:has-text('parity-notes (1)'), "
                             "tr:has-text('parity-notes-copy')").first
            box=row.bounding_box(); print(action,"row box",box,flush=True)
            if box:
                pg.mouse.move(box["x"]+box["width"]*0.82, box["y"]+box["height"]/2); pg.wait_for_timeout(800)
                pg.mouse.click(box["x"]+box["width"]*0.82, box["y"]+box["height"]/2); pg.wait_for_timeout(1500)
                pg.evaluate("""()=>{const els=[...document.querySelectorAll('a,button,li,span')];
                  const a=els.filter(e=>(e.textContent||'').trim()=='Actions'&&e.offsetParent).pop();
                  if(a) a.click(); return !!a;}"""); pg.wait_for_timeout(1200)
            pg.wait_for_timeout(1200); dump_dom(pg, action.lower() + "-menu")
            click_any(pg, [f"text={action}"], action.lower())
            pg.wait_for_timeout(1500); dump_dom(pg, action.lower() + "-form")
            if val:
                fill_by_label(pg, "name", val, "new-name")
            else:
                try_click(pg, ["text=Archive 4222"], "dest-archive")
            dump_dom(pg, "before-save-" + action.lower())
            click_any(pg, ["button:has-text('OK')", f"button:has-text('{action}')",
                           "button[type=submit]"], action.lower() + "-confirm")
            pg.wait_for_timeout(3000); dump_dom(pg, "after-save-" + action.lower())
    b.close()
after = get(); write_result(before, after)
