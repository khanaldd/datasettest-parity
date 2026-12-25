#!/usr/bin/env python3
"""readyou-562 website arm: FreshRSS web, mark articles older than
one day as read. Expect A read, B read, C unread."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_readyou562 import seed, get, BASE
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright
before = seed(); print("website before", str(before)[:800], flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "landing")
    try: login_generic(pg, USER, PASS, "web-login")
    except Exception as e: print("login miss", e, flush=True)
    pg.wait_for_timeout(3000); dump_dom(pg, "home")
    if MODE != "explore":
        # Feed view via article-row Parity Feed link (sidebar feed
        # hidden under Uncategorized in 51734534949), then Mark as
        # read dropdown arrow (button + separate dropdown toggle).
        try_click(pg, ["a:has-text('Parity Feed')", "text=Parity Feed"], "feed")
        pg.wait_for_timeout(3000); dump_dom(pg, "feed")
        links = pg.evaluate("""() => [...document.querySelectorAll('a,button')]
            .map(e=>({t:(e.textContent||'').trim().slice(0,80),id:e.id,
                      cls:e.className,href:e.getAttribute('href')||''}))
            .filter(x=>/mark|read|day|older/i.test(x.t+' '+x.id+' '+x.cls))""")
        print("mark controls", links, flush=True)
        # dropdown toggle next to Mark as read
        pg.evaluate("""() => { const els=[...document.querySelectorAll('a,button')];
            const m=els.find(e=>(e.textContent||'').trim()==='Mark as read');
            if(m){ const t=m.parentElement.querySelector(
                '.dropdown-toggle,[data-toggle],a,button')||m.nextElementSibling;
              (t||m).click(); } }""")
        pg.wait_for_timeout(2000); dump_dom(pg, "mark-menu")
        links = pg.evaluate("""() => [...document.querySelectorAll('a,button,li')]
            .map(e=>({t:(e.textContent||'').trim().slice(0,100),id:e.id,
                      cls:e.className,href:e.getAttribute('href')||''}))
            .filter(x=>/older|day|mark/i.test(x.t))""")
        print("mark menu items", links, flush=True)
        dump_dom(pg, "before-save")
        clicked = pg.evaluate("""() => { const els=[...document.querySelectorAll('a,button,li')];
            const m=els.find(e=>/older than (one|a|1) day/i.test(e.textContent||''));
            if(m){ m.click(); return (m.textContent||'').trim(); } return null; }""")
        print("older-than-day clicked", clicked, flush=True)
        if not clicked:
            click_any(pg, ["text=older than one day",
                           "a:has-text('older than')"], "older-than-day")
        pg.wait_for_timeout(4000); dump_dom(pg, "after-save")
        pg.reload(wait_until="networkidle"); pg.wait_for_timeout(3000)
        dump_dom(pg, "refreshed")
    b.close()
after = get(); write_result(before, after)
