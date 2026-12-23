#!/usr/bin/env python3
"""lagrange-288 website arm (LOCAL PREP ONLY): BookOrbit web player, play
Parity Test Book into track 3/4 equivalent, pause. Expect progress >50%.
Explore: seed+login+DOM only. Web player shape is a pack gate."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_lagrange288 import seed, get, BASE, LPASS
from common import USER
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright

before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/login", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); login_generic(pg, USER, LPASS, "web-login")
    dump_dom(pg, "home")
    if MODE != "explore":
        # 51457950114: onboarding tour overlay; dismiss, open library.
        pg.keyboard.press("Escape"); pg.wait_for_timeout(1000)
        for i in range(3):
            if not try_click(pg, ["button:has-text('Next')"], f"tour-next{i}"):
                break
            pg.wait_for_timeout(800)
        pg.keyboard.press("Escape"); pg.wait_for_timeout(1000)
        dump_dom(pg, "tour-done")
        if try_click(pg, ["text=Parity Library"], "library"):
            pg.wait_for_timeout(5000); dump_dom(pg, "library")
        # 51458584162: library empty until scan/processing finishes
        # (~1 min); reload until the book appears.
        for i in range(10):
            if "Parity Test Book" in pg.content():
                break
            pg.wait_for_timeout(10000)
            pg.reload(wait_until="networkidle"); pg.wait_for_timeout(2000)
            dump_dom(pg, f"library-wait{i}")
        out = pg.evaluate("""() => {
          const els = [...document.querySelectorAll('a,div,img,[title]')]
            .filter(e => ((e.textContent||'') + ' ' + (e.title||'') + ' ' +
              (e.alt||'')).includes('Parity Test'));
          const info = els.slice(0,8).map(e => ({tag:e.tagName,
            cls:(e.className||'').toString().slice(0,80), title:e.title,
            href:e.href||'', text:(e.textContent||'').trim().slice(0,60)}));
          const link = els.find(e => e.tagName === 'A');
          const target = link || els[els.length-1];
          if (target) { target.scrollIntoView(); target.click(); }
          return {info, clicked: !!target};
        }""")
        print("book js click", out, flush=True)
        pg.wait_for_timeout(3000)
        pg.wait_for_timeout(3000); dump_dom(pg, "book")
        click_any(pg, ["button:has-text('Play')", "[aria-label*='play' i]"], "play")
        pg.wait_for_timeout(3000); dump_dom(pg, "playing")
        # seek to ~80% via range input if present, else track 4 entry
        if not try_click(pg, ["text=Track 4", "text=track04"], "track4"):
            pg.evaluate("""() => { const r=document.querySelector('input[type=range]');
              if(r){ r.value=r.max*0.8; r.dispatchEvent(new Event('input',{bubbles:true}));
                     r.dispatchEvent(new Event('change',{bubbles:true})); } }""")
        pg.wait_for_timeout(4000); dump_dom(pg, "seeked")
        dump_dom(pg, "before-save")
        click_any(pg, ["button:has-text('Pause')", "[aria-label*='pause' i]"], "pause")
        pg.wait_for_timeout(6000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
