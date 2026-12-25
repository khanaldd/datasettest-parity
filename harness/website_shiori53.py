#!/usr/bin/env python3
"""shiori-53 web: add example.com, server fetches title Example Domain.
Adapted from proven website_shiori49 (51733775127 login-button miss)."""
import os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from prove_shiori53 import seed, get, PORT, URL
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright
WEB = f"http://127.0.0.1:{PORT}/"
before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(WEB, wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(2500); dump_dom(pg, "landing")
    pg.fill("input[name=username]", "shiori", timeout=5000)
    pg.fill("input[name=password]", "gopher", timeout=5000)
    for sel in ["text=Log In", "a:has-text('Log In')", "input[type=submit]",
                "button[type=submit]"]:
        try:
            pg.click(sel, timeout=4000); print("login clicked", sel, flush=True); break
        except Exception as e:
            print("login click fail", sel, str(e)[:120], flush=True)
    pg.wait_for_timeout(3000); dump_dom(pg, "home")
    if MODE != "explore":
        for sel in ["a[title='Add new bookmark']", "text=New bookmark",
                    "button:has-text('New')", "a:has-text('New')"]:
            try:
                pg.click(sel, timeout=4000); print("new clicked", sel, flush=True); break
            except Exception as e:
                print("new click fail", sel, str(e)[:120], flush=True)
        pg.wait_for_timeout(2000); dump_dom(pg, "form")
        try: pg.fill("input[placeholder^='Url']", URL, timeout=5000)
        except Exception as e:
            print("url placeholder fill fail", e, flush=True)
            fill_by_label(pg, "url|link", URL, "url")
        try: pg.fill("input[placeholder^='Comma']", "parity, reading", timeout=5000)
        except Exception as e: print("tags fill fail", e, flush=True)
        # archive + public checkboxes if present (same task as app goal)
        print("checks", pg.evaluate("""() => {
          const els=[...document.querySelectorAll('input[type=checkbox]')];
          const out=els.map(e=>({id:e.id,name:e.name,
            label:(e.labels&&e.labels[0]?e.labels[0].textContent:'')}));
          for (const e of els) {
            const t=(e.id+' '+e.name+' '+(e.labels&&e.labels[0]?e.labels[0].textContent:'')).toLowerCase();
            if (/archive|public/.test(t) && !e.checked) e.click();
          }
          return out; }"""), flush=True)
        pg.wait_for_timeout(1000); dump_dom(pg, "before-save")
        for sel in ["a.custom-dialog-button.main", "a:has-text('OK')",
                    "button:has-text('Save')", "a:has-text('Save')",
                    "input[type=submit]", "button[type=submit]"]:
            try:
                pg.click(sel, timeout=4000); print("save clicked", sel, flush=True); break
            except Exception as e:
                print("save click fail", sel, str(e)[:120], flush=True)
        pg.wait_for_timeout(4000); dump_dom(pg, "after-save")
    b.close()
after = get()
for _ in range(12):  # server title fetch may settle async
    if after.get("title") == "Example Domain":
        break
    time.sleep(5); after = get(); print("website settle", after, flush=True)
write_result(before, after)
