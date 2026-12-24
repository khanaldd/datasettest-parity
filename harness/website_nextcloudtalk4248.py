#!/usr/bin/env python3
"""talk-4248 website: custom reminder target+10d 16:48 (LOCAL PREP ONLY, not run, NOT PROVEN)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import prove_nextcloudtalk4248 as _p
from prove_nextcloudtalk4248 import seed, get, BASE, ROOM, MSG, target_wrong
_p._msg_cur = MSG + " website"
MSG = _p._msg_cur
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright

before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 720})

    target, wrong = target_wrong()
    print("website target", target, "wrong", wrong, flush=True)
    pg.goto(BASE + "/login", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); login_generic(pg, USER, PASS, "web-login")
    pg.goto(BASE + "/apps/spreed/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(5000); dump_dom(pg, "spreed")
    for _ in range(4):
        if try_click(pg, ["button:text-is('Skip')", "[aria-label='Close']"], "firstrun-skip"):
            pg.wait_for_timeout(1500); dump_dom(pg, "spreed-after-skip"); continue
        pg.keyboard.press("Escape"); pg.wait_for_timeout(1200)
        dump_dom(pg, "spreed-after-esc")
        if pg.locator("text=Nextcloud on all your devices").count():
            pg.mouse.click(923, 175); pg.wait_for_timeout(1500)
            dump_dom(pg, "spreed-after-x"); continue
        break
    if MODE != "explore":
        click_any(pg, [f"text={ROOM}"], "room"); pg.wait_for_timeout(4000); dump_dom(pg, "room")
        pg.locator("div[contenteditable='true']").last.click(timeout=8000)
        pg.keyboard.type(MSG)
        dump_dom(pg, "before-save-message")
        pg.keyboard.press("Enter")
        pg.wait_for_timeout(4000); dump_dom(pg, "after-save-message")
        # Exact message only (51497774942: substring hover + last action
        # button set reminder on buggy-1 message, readback checks website)
        loc = pg.get_by_text(MSG, exact=True).last
        loc.scroll_into_view_if_needed(timeout=8000)
        box = loc.bounding_box(); print("website msg box", box, flush=True)
        if box and box["y"] > 600:
            # Full run: msg at bottom, toolbar collides with scroll btn
            pg.mouse.move(600, 450); pg.mouse.wheel(0, 500)
            pg.wait_for_timeout(1200)
            box = loc.bounding_box(); print("website msg box2", box, flush=True)
        if box:
            pg.mouse.move(box["x"] + 40, box["y"] + box["height"] / 2)
        pg.wait_for_timeout(1000); dump_dom(pg, "hover")
        if box:
            for fx in (0.5, 0.8, 1.0):
                pg.mouse.move(box["x"] + box["width"] * fx, box["y"] + 10)
                pg.wait_for_timeout(600)
            pg.wait_for_timeout(1000); dump_dom(pg, "hover2")
        cands = pg.evaluate("""(y)=>{const bs=[...document.querySelectorAll('button')].map(b=>({aria:b.getAttribute('aria-label')||'',x:b.getBoundingClientRect().x,y:b.getBoundingClientRect().y}));
          return bs.filter(b=>b.x>400 && Math.abs(b.y-y)<120);}""", box["y"] if box else 300)
        print("action candidates", cands, flush=True)
        pg.evaluate("""(y)=>{let bs=[...document.querySelectorAll('button')].filter(b=>/^actions$|more actions|message actions/i.test(b.getAttribute('aria-label')||'')&&b.getBoundingClientRect().x>400);
          if(!bs.length) bs=[...document.querySelectorAll('button')].filter(b=>b.getBoundingClientRect().x>820&&Math.abs(b.getBoundingClientRect().y-(y+40))<60);
          bs.sort((a,b)=>Math.abs(a.getBoundingClientRect().y-y)-Math.abs(b.getBoundingClientRect().y-y));
          if(bs.length) bs[0].click();}""", box["y"] if box else 300)
        pg.wait_for_timeout(1500); dump_dom(pg, "actions")
        pg.hover("text=Set reminder"); pg.wait_for_timeout(1500)
        try_click(pg, ["text=Set reminder"], "remind")
        pg.wait_for_timeout(2000); dump_dom(pg, "remind-menu")
        dump_dom(pg, "custom-form")
        iso = target.strftime("%Y-%m-%dT16:48")
        r = pg.evaluate("""(v)=>{const i=[...document.querySelectorAll('input')].find(x=>/202/.test(x.value)); const st=Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype,'value').set; st.call(i,v); i.dispatchEvent(new Event('input',{bubbles:true})); i.dispatchEvent(new Event('change',{bubbles:true})); return i.value;}""", iso)
        print("custom datetime set", iso, "->", r, flush=True)
        dump_dom(pg, "before-save")
        click_any(pg, ["text=Set custom reminder"], "save")
        pg.wait_for_timeout(5000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
