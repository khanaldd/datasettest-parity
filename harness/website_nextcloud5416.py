#!/usr/bin/env python3
"""nextcloud-5416 Files web create website (LOCAL PREP ONLY, not run, NOT PROVEN).
Explore: DOM dumps only. before-save/after-save dumps around save."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_nextcloud5416 import seed, get, PORT
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright
WEB = f"http://127.0.0.1:{PORT}/apps/files/"
before = seed(); print("website before", str(before)[:900], flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(WEB, wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "landing")
    try: login_generic(pg, USER, PASS, "web-login")
    except Exception as e: print("login miss (explore)", e, flush=True)
    # 51734770484: Nextcloud Hub first-run wizard overlay blocked Files.
    for i in range(6):
        closed = pg.evaluate("""() => {
          const els=[...document.querySelectorAll('button,a,[role=button]')];
          const el=els.find(e=>/close/i.test(e.className+' '+(e.getAttribute('aria-label')||'')) && (e.offsetWidth||e.offsetHeight));
          if(el){ el.click(); return el.className; } return null; }""")
        print("wizard close try", i, closed, flush=True)
        pg.keyboard.press("Escape"); pg.wait_for_timeout(1200)
        if not pg.evaluate("() => !!document.querySelector('.modal-mask,.modal-container,.firstrunwizard')"):
            break
    dump_dom(pg, "after-wizard")
    if MODE != "explore":
        # NC18: + button in breadcrumb bar opens New menu.
        clicked = pg.evaluate("""() => {
          const els=[...document.querySelectorAll('a,button,[role=button]')];
          const el=els.find(e=>/new/i.test((e.getAttribute('aria-label')||'')+' '+e.className+' '+e.id) && (e.offsetWidth||e.offsetHeight))
            || document.querySelector('#new,.new,.button.new,a.new');
          if(el){ el.click(); return el.id+' '+el.className+' '+(el.getAttribute('aria-label')||''); }
          return null; }""")
        print("new button js", clicked, flush=True)
        if not clicked:
            pg.mouse.click(358, 68)  # + circle in breadcrumb (screenshot)
        pg.wait_for_timeout(1500); dump_dom(pg, "new-menu")
        print("new menu body", pg.inner_text("body")[:2000], flush=True)
        if not try_click(pg, ["text=New text document", "text=New text file", "text=New file",
                              "text=Markdown file", "text=Text file"], "new-file"):
            raise RuntimeError("New text file menu item not found (see new-menu dump)")
        pg.wait_for_timeout(2000); dump_dom(pg, "name-form")
        print("name form body", pg.inner_text("body")[:2000], flush=True)
        filled = pg.evaluate("""() => {
          const els=[...document.querySelectorAll('input')].filter(e=>
            (e.offsetWidth||e.offsetHeight) && !['hidden','checkbox','radio','file','submit','button','password'].includes(e.type));
          const el=els[els.length-1];
          if(!el) return null;
          el.focus(); el.select();
          document.execCommand('insertText', false, 'Grüße.md');
          el.dispatchEvent(new Event('input',{bubbles:true}));
          el.dispatchEvent(new Event('change',{bubbles:true}));
          return {id:el.id, name:el.name, value:el.value}; }""")
        print("name filled", filled, flush=True)
        dump_dom(pg, "before-save")
        if not try_click(pg, ["button:has-text('Create')", "button[type=submit]",
                              "input[type=submit]"], "create"):
            pg.keyboard.press("Enter")
        pg.wait_for_timeout(4000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
