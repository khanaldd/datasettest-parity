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
        # No dropdown toggle click: parent-first-button JS hit
        # read_all itself and marked C read (51735820028). Menu
        # item buttons are in DOM; JS-click Older than one day.
        pg.wait_for_timeout(2000); dump_dom(pg, "mark-menu")
        links = pg.evaluate("""() => [...document.querySelectorAll('a,button,li')]
            .map(e=>({t:(e.textContent||'').trim().slice(0,100),id:e.id,
                      cls:e.className,href:e.getAttribute('href')||''}))
            .filter(x=>/older|day|mark/i.test(x.t))""")
        print("mark menu items", links, flush=True)
        dump_dom(pg, "before-save")
        print("mark container html", pg.evaluate("""() => {
            const m=[...document.querySelectorAll('button')]
              .find(e=>(e.textContent||'').trim()==='Older than one day');
            return m ? m.closest('form,div').outerHTML.slice(0,2500) : null; }"""),
            flush=True)
        # Real dropdown open, then real click on Older than one day
        try_click(pg, [".dropdown-toggle", "[class*=dropdown] > a",
                       "button[class*=toggle]"], "dropdown-toggle")
        pg.wait_for_timeout(1500); dump_dom(pg, "dropdown-open")
        clicked = try_click(pg, ["button:has-text('Older than one day')",
                                 "text=Older than one day"], "older-real")
        if not clicked:
            clicked = pg.evaluate("""() => { const m=[...document.querySelectorAll('button')]
                .find(e=>(e.textContent||'').trim()==='Older than one day');
                if(m){ m.form && m.form.requestSubmit ? m.form.requestSubmit(m) : m.click();
                       return 'submit'; } return null; }""")
        print("older-than-day clicked", clicked, flush=True)
        if not clicked:
            click_any(pg, ["text=older than one day",
                           "a:has-text('older than')"], "older-than-day")
        pg.wait_for_timeout(4000); dump_dom(pg, "after-save")
        pg.reload(wait_until="networkidle"); pg.wait_for_timeout(3000)
        dump_dom(pg, "refreshed")
    b.close()
after = get(); write_result(before, after)
