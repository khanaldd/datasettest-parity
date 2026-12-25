#!/usr/bin/env python3
"""lespas-40 Nextcloud Files rename conflict website.
Seed both .ParityTrip/photo-A and ParityTrip/photo-B under lespas/;
rename .ParityTrip -> ParityTrip in Files web must conflict / keep
both. Explore: DOM dumps. Made-up account only."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_lespas40 import seed_web, get, PORT
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright
WEB = f"http://127.0.0.1:{PORT}/apps/files/?dir=/lespas"
before = seed_web(); print("website before", str(before)[:900], flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1400, "height": 1000})
    pg.goto(WEB, wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "landing")
    try: login_generic(pg, USER, PASS, "web-login")
    except Exception as e: print("login miss (explore)", e, flush=True)
    pg.goto(WEB, wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "lespas-dir")
    # 51734747780: first-run wizard overlay blocked the file list.
    for i in range(6):
        closed = pg.evaluate("""() => {
          const els=[...document.querySelectorAll('button,a,[role=button]')];
          const el=els.find(e=>/close/i.test(e.className+' '+(e.getAttribute('aria-label')||'')) && (e.offsetWidth||e.offsetHeight));
          if(el){ el.click(); return el.className; } return null; }""")
        print("wizard close try", i, closed, flush=True)
        pg.keyboard.press("Escape"); pg.wait_for_timeout(1200)
        dump_dom(pg, f"wizard{i}")
        if ".ParityTrip" in pg.inner_text("body") and not pg.evaluate(
                "() => !!document.querySelector('.modal-mask,.modal-container,.firstrunwizard')"):
            break
    if MODE != "explore":
        # Row actions for .ParityTrip (NC23: ... menu in the file row)
        opened = pg.evaluate("""() => {
          const rows=[...document.querySelectorAll('tr,[data-file],.file-row')];
          const row=rows.find(r=>r.textContent.includes('.ParityTrip'));
          if(!row) return 'no-row:'+document.body.innerText.slice(0,800);
          const btn=row.querySelector('a.action-menu,button[aria-label*="Actions" i],.action-menu,[class*="action"]');
          if(btn){ btn.click(); return 'clicked:'+(btn.className||btn.tagName); }
          row.dispatchEvent(new MouseEvent('contextmenu',{bubbles:true,cancelable:true}));
          return 'contextmenu'; }""")
        print("row actions", opened, flush=True)
        # Show hidden files via Files settings, then row is visible.
        # Close details sidebar first (51752389826 settings covered).
        print("sidebar close js", pg.evaluate("""() => {
          const sb=document.querySelector('.app-sidebar,#app-sidebar,.sidebar');
          const btns=[...(sb||document).querySelectorAll('button,a')];
          const el=btns.find(e=>/close/i.test((e.getAttribute('aria-label')||'')+' '+e.className));
          if(el){ el.click(); return el.className+' '+(el.getAttribute('aria-label')||''); }
          return 'no-close:'+btns.map(e=>e.className).slice(0,10).join('|'); }"""), flush=True)
        pg.wait_for_timeout(1200)
        dump_dom(pg, "sidebar-closed")
        print("settings js", pg.evaluate("""() => {
          const els=[...document.querySelectorAll('a,button')].filter(e=>e.textContent.trim()==='Settings');
          const el=els.find(e=>e.getBoundingClientRect().y>700) || els[els.length-1];
          if(el){ el.click(); return els.length+' y='+el.getBoundingClientRect().y; }
          return 'none'; }"""), flush=True)
        pg.wait_for_timeout(1500); dump_dom(pg, "files-settings")
        print("settings body", pg.inner_text("body")[:1500], flush=True)
        print("hidden toggle js", pg.evaluate("""() => {
          const el=document.getElementById('showhiddenfilesToggle');
          const lab=document.querySelector('label[for=showhiddenfilesToggle]');
          if(lab){ lab.click(); return 'label'; }
          if(el){ el.click(); return 'input'; } return 'none'; }"""), flush=True)
        pg.wait_for_timeout(1000)
        print("hidden checkbox", pg.evaluate(
            "() => [...document.querySelectorAll('input[type=checkbox]')].map(e=>e.id+'='+e.checked)"), flush=True)
        pg.wait_for_timeout(2000); dump_dom(pg, "hidden-shown")
        print("hidden shown body", pg.inner_text("body")[:1200], flush=True)
        opened2 = pg.evaluate("""() => {
          const rows=[...document.querySelectorAll('tr,[data-file]')];
          const row=rows.find(r=>r.textContent.includes('.ParityTrip'));
          if(!row) return 'no-row';
          const btn=row.querySelector('.fileactions,a.action-menu,button[aria-label*="Actions" i],[class*="action"]');
          if(btn){ btn.click(); return 'clicked:'+(btn.className||btn.tagName); }
          return 'no-btn:'+row.innerHTML.slice(0,300); }""")
        print("row actions2", opened2, flush=True)
        pg.wait_for_timeout(1500); dump_dom(pg, "row-menu2")
        pg.wait_for_timeout(1500); dump_dom(pg, "row-menu")
        # 51736170774: hidden folder not in list; row-actions opened
        # the details sidebar for .ParityTrip. Rename is under the
        # sidebar ... menu (top right).
        pg.mouse.click(1215, 72); pg.wait_for_timeout(1500)
        dump_dom(pg, "sidebar-menu")
        print("sidebar menu body", pg.inner_text("body")[:1500], flush=True)
        if not try_click(pg, ["text=Rename", "a:has-text('Rename')",
                              "[data-action='Rename']"], "rename"):
            # Fallback: click row then F2
            try_click(pg, ["text=.ParityTrip"], "hidden-folder")
            pg.keyboard.press("F2")
        pg.wait_for_timeout(1500); dump_dom(pg, "rename-form")
        filled = pg.evaluate("""() => {
          const els=[...document.querySelectorAll('input')].filter(e=>
            (e.offsetWidth||e.offsetHeight) && !['hidden','checkbox','radio','file','submit','button','password'].includes(e.type));
          const el=els.find(e=>e.value.includes('ParityTrip')) || els[els.length-1];
          if(!el) return null;
          el.focus(); el.select();
          document.execCommand('insertText', false, 'ParityTrip');
          el.dispatchEvent(new Event('input',{bubbles:true}));
          el.dispatchEvent(new Event('change',{bubbles:true}));
          return {id:el.id, name:el.name, value:el.value}; }""")
        print("rename filled", filled, flush=True)
        dump_dom(pg, "before-save")
        pg.keyboard.press("Enter")
        pg.wait_for_timeout(2500); dump_dom(pg, "conflict")
        print("conflict body", pg.inner_text("body")[:2000], flush=True)
        try_click(pg, ["button:has-text('Cancel')", "button:has-text('Keep both')",
                       "button:has-text('OK')"], "keep-both")
        pg.keyboard.press("Escape")
        pg.wait_for_timeout(2500); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
