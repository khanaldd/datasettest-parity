#!/usr/bin/env python3
"""lissen-296 website arm (LOCAL PREP ONLY, not run, NOT PROVEN).
Same task as app; expect right={'latest_episode_isFinished': True}. Explore: DOM dumps only."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_lissen296 import seed, get, BASE
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright
WEB_LABELS = ['Mark as finished']
before = seed(); print("website before", str(before)[:800], flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "landing")
    try: login_generic(pg, USER, PASS, "web-login")
    except Exception as e: print("login miss (explore)", e, flush=True)
    if MODE != "explore":
        # 51733960413: text=Parity Podcast hit library selector.
        # Recently Added cover at ~208,595.
        pg.mouse.click(208, 595)
        pg.wait_for_timeout(3000); dump_dom(pg, "podcast")
        # 51734976903: episode rows have beenhere (mark finished) icon
        # buttons, no text label. Click each; Incomplete filter then
        # hides finished rows.
        dump_dom(pg, "before-save")
        for n in range(4):
            out = pg.evaluate("""() => { const b=[...document.querySelectorAll('button')].find(e=>e.textContent.includes('beenhere') && (()=>{let r=e; for(let i=0;i<5&&r;i++){r=r.parentElement; if(r && /Parity Episode/.test(r.textContent) && r.textContent.length<300) return !r.textContent.includes('Finished');} return true;})()); if(b){b.click(); return true;} return false; }""")
            print("mark finished click", n, out, flush=True)
            pg.wait_for_timeout(2500); dump_dom(pg, f"marked-{n}")
        dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
