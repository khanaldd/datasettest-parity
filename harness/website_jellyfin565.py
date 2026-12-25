#!/usr/bin/env python3
"""jellyfin-565 website: Jellyfin web play Parity Movie, seek to ~6:00
(30% of 20min), stop. Expect resume_bucket 6min."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_jellyfin565 import seed, get, PORT, ITEM
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright
WEB = f"http://127.0.0.1:{PORT}/web/index.html"
before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.on("console", lambda m: print("CONSOLE", m.type, m.text[:200], flush=True))
    pg.goto(WEB, wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(8000); dump_dom(pg, "landing")
    print("BODY landing", pg.inner_text("body")[:1500].replace(chr(10), " | "), flush=True)
    # web login form (10.7: #txtManualName/#txtManualPassword, Sign In btn)
    for sel, val in [("#txtManualName", USER), ("#txtManualPassword", PASS)]:
        try:
            pg.fill(sel, val, timeout=5000); print("filled", sel, flush=True)
        except Exception as e:
            print("fill miss", sel, str(e)[:160], flush=True)
            try: login_generic(pg, USER, PASS, "web-login")
            except Exception as e2: print("login_generic miss", str(e2)[:160], flush=True)
            break
    else:
        try_click(pg, ["button:has-text('Sign In')", "button:has-text('Sign in')",
                       ".btnSubmit", "button[type=submit]"], "signin")
    pg.wait_for_timeout(8000); dump_dom(pg, "home")
    print("BODY home", pg.inner_text("body")[:2000].replace(chr(10), " | "), flush=True)
    if MODE != "explore":
        # open item then Play
        if not try_click(pg, [f"text={ITEM}"], "open-item"):
            pg.mouse.click(200, 400); pg.wait_for_timeout(3000)
        pg.wait_for_timeout(4000); dump_dom(pg, "item")
        print("BODY item", pg.inner_text("body")[:2000].replace(chr(10), " | "), flush=True)
        try_click(pg, ["button:has-text('Play')", "[title='Play']",
                       ".btnPlay", "button:has-text('Resume')"], "play")
        pg.wait_for_timeout(10000); dump_dom(pg, "playing")
        state = pg.evaluate("""() => { const v=document.querySelector('video');
          return v?{t:v.currentTime,d:v.duration,paused:v.paused}:null }""")
        print("VIDEO state", state, flush=True)
        # show OSD then click seek slider at 30% (6:00 of 20:00)
        pg.mouse.move(640, 450); pg.wait_for_timeout(1000)
        pg.mouse.click(640, 450); pg.wait_for_timeout(1500)  # pause/show osd
        dump_dom(pg, "osd")
        slider = pg.evaluate("""() => { const els=[...document.querySelectorAll(
          '.osdPositionSlider,input[type=range],[role=slider]')];
          return els.map(e=>{const r=e.getBoundingClientRect();
            return {cls:e.className.slice(0,60),x:r.x,y:r.y,w:r.width,h:r.height}}) }""")
        print("SLIDERS", slider, flush=True)
        dump_dom(pg, "before-save")
        done = False
        for s in slider or []:
            if s["w"] > 200:
                pg.mouse.click(s["x"] + s["w"] * 0.30, s["y"] + s["h"] / 2)
                done = True; break
        if not done:
            # fallback: seek bar near bottom of OSD
            pg.mouse.click(1280 * 0.30, 820)
        pg.wait_for_timeout(3000)
        state = pg.evaluate("""() => { const v=document.querySelector('video');
          return v?{t:v.currentTime,d:v.duration,paused:v.paused}:null }""")
        print("VIDEO after seek", state, flush=True)
        # resume playback briefly so server gets progress, then stop via back
        pg.mouse.click(640, 450); pg.wait_for_timeout(12000)
        state = pg.evaluate("""() => { const v=document.querySelector('video');
          return v?{t:v.currentTime,d:v.duration,paused:v.paused}:null }""")
        print("VIDEO before stop", state, flush=True)
        print("mid get", get(), flush=True)
        pg.keyboard.press("Escape"); pg.wait_for_timeout(2000)
        try_click(pg, ["[title='Back']", ".btnVideoOsdBack", "button:has-text('Back')"], "back")
        pg.wait_for_timeout(6000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
