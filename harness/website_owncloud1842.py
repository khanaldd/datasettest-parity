#!/usr/bin/env python3
"""owncloud-1842 website arm: share parity-share-1842.txt by public
link with password Hello&World (ownCloud 9.1 web UI).
Expect right={'share_password_auth': 'Hello&World accepted, Hello rejected'}."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_owncloud1842 import seed, get, BASE, FN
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
    pg.wait_for_timeout(3000); dump_dom(pg, "files")
    if MODE != "explore":
        # File row share action (ownCloud 9.1: a.action-share in row)
        info = pg.evaluate("""() => [...document.querySelectorAll('a,button')]
            .map(e=>({t:(e.textContent||'').trim().slice(0,60),id:e.id,
                      cls:e.className,href:e.getAttribute('href')||''}))
            .filter(x=>/share/i.test(x.t+' '+x.cls+' '+x.id)).slice(0,30)""")
        print("share controls", info, flush=True)
        # Share action is hover-hidden (51734512357 Playwright click
        # timeouts); JS-click it in the file row.
        print("js share click", pg.evaluate("""(fn) => {
            const rows=[...document.querySelectorAll('tr')];
            const row=rows.find(r=>(r.textContent||'').includes(fn))||document;
            const a=row.querySelector('a.action-share,[class*=action-share]');
            if(a){ a.click(); return a.className; } return null; }""", FN),
            flush=True)
        pg.wait_for_timeout(3000); dump_dom(pg, "share-panel")
        # Link share tab / enable link sharing checkbox
        try_click(pg, ["text=Link", "a:has-text('Link')",
                       "[data-tabid='shareTabView']"], "link-tab")
        pg.wait_for_timeout(2000); dump_dom(pg, "link-tab")
        print("share panel inputs", pg.evaluate("""() =>
            [...document.querySelectorAll('input')].map(e=>({id:e.id,
              name:e.name,type:e.type,checked:!!e.checked,
              label:(e.labels&&e.labels[0]?e.labels[0].textContent.trim():'')}))"""),
            flush=True)
        check_by_label(pg, "link|share.*link|public", True, "link-enable")
        pg.wait_for_timeout(3000); dump_dom(pg, "link-enabled")
        check_by_label(pg, "password", True, "password-enable")
        pg.wait_for_timeout(2000); dump_dom(pg, "password-enabled")
        try:
            fill_by_label(pg, "password", "Hello&World", "password")
        except Exception as e:
            print("password fill miss", e, flush=True)
            fill_any(pg, ["input[type=password]"], "Hello&World", "password2")
        dump_dom(pg, "before-save")
        try_click(pg, ["button:has-text('Save')", "input[value='Save']",
                       "button:has-text('Set password')",
                       "button:has-text('Confirm')", "text=Save"], "save")
        pg.wait_for_timeout(4000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
