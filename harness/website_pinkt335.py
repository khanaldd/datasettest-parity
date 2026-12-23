#!/usr/bin/env python3
"""pinkt-335 website arm (LOCAL PREP ONLY). linkding web UI: add bookmark
unread, then edit and uncheck unread. MODE=explore: login + dump only."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_pinkt335 import seed, get, BASE, URL, TITLE, USER, PASS
from playwright.sync_api import sync_playwright

EVID = os.environ.get("EVIDENCE_DIR", "evidence"); os.makedirs(EVID, exist_ok=True)
MODE = os.environ.get("MODE", "full")
before = seed(); print("website before", before)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/login/", wait_until="networkidle", timeout=60000)
    pg.fill("input[name=username]", USER); pg.fill("input[name=password]", PASS)
    pg.click("button[type=submit], input[type=submit]"); pg.wait_for_timeout(2500)
    pg.screenshot(path=f"{EVID}/web-0.png"); print(pg.content()[:6000])
    if MODE != "explore":
        pg.goto(BASE + "/bookmarks/new", wait_until="networkidle", timeout=60000)
        pg.wait_for_timeout(1500); pg.screenshot(path=f"{EVID}/web-new.png"); print(pg.content()[:8000])
        pg.fill("input[name=url]", URL)
        for name, val in [("title", TITLE), ("description", "Read later removal check"),
                          ("tag_string", "parity readlater"), ("tags", "parity readlater")]:
            try: pg.fill(f"input[name={name}], textarea[name={name}]", val, timeout=3000)
            except Exception as e: print("fill skip", name, e)
        try: pg.check("input[name=unread]", timeout=3000)
        except Exception as e:
            print("unread check skip", e)
            try: pg.click("text=Mark as unread", timeout=3000)
            except Exception as e2: print("unread label skip", e2)
        print("buttons", pg.evaluate("() => [...document.querySelectorAll('button,input')].map(e=>({tag:e.tagName,type:e.type,text:(e.textContent||e.value||'').trim(),name:e.name}))"), flush=True)
        pg.evaluate("""()=>{const cb=document.querySelector('input[name=unread]'); if(cb&&!cb.checked) cb.click();
          const b=[...document.querySelectorAll('button,input[type=submit]')].find(e=>(e.textContent||e.value||'').trim()=='Save');
          if(b) b.click(); return !!b;}""")
        pg.wait_for_timeout(3000); pg.screenshot(path=f"{EVID}/web-created.png"); print("created url",pg.url); print("web mid", get())
        # edit the bookmark and uncheck unread
        pg.goto(BASE + "/bookmarks", wait_until="networkidle", timeout=60000)
        if "/login" in pg.url:
            pg.fill("input[name=username]", USER); pg.fill("input[name=password]", PASS)
            pg.click("button[type=submit], input[type=submit]"); pg.wait_for_timeout(2500)
            pg.goto(BASE + "/bookmarks", wait_until="networkidle", timeout=60000)
        pg.wait_for_timeout(1500); pg.screenshot(path=f"{EVID}/web-list.png")
        pg.click(f"text={TITLE}", timeout=10000); pg.wait_for_timeout(1500)
        for sel in ["text=Edit", "a:has-text('Edit')"]:
            try: pg.click(sel, timeout=4000); break
            except Exception as e: print("edit click fail", sel, e)
        pg.wait_for_timeout(1500); pg.screenshot(path=f"{EVID}/web-edit.png"); print(pg.content()[:8000])
        try: pg.uncheck("input[name=unread]", timeout=5000)
        except Exception:
            pg.click("text=Mark as unread", timeout=5000)
        pg.evaluate("""()=>{const b=[...document.querySelectorAll('button,input[type=submit]')].find(e=>(e.textContent||e.value||'').trim()=='Save'); if(b) b.click(); return !!b;}"""); pg.wait_for_timeout(3000)
        pg.screenshot(path=f"{EVID}/web-after.png")
    b.close()
after = get(); print("website after", after)
json.dump({"tag": "website", "before": before, "after": after},
          open(f"{EVID}/website-result.json", "w"), indent=2)
