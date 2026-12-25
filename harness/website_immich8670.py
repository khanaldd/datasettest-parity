#!/usr/bin/env python3
"""immich-8670 web: set typed lat/long on seeded photo. Website arm early
51733765036 blocked by onboarding; direct /photos route + Acknowledge."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import prove_immich8670 as P
from prove_immich8670 import seed, get, PORT, EMAIL
from common import PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright
WEB = f"http://127.0.0.1:{PORT}"
before = seed(); print("website before", before, "asset", P._asset, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(WEB + "/auth/login", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "landing")
    login_generic(pg, EMAIL, PASS, "web-login")
    pg.wait_for_timeout(2000)
    try_click(pg, ["button:has-text('Acknowledge')"], "ack")
    if MODE != "explore":
        pg.goto(WEB + "/photos", wait_until="networkidle", timeout=90000)
        pg.wait_for_timeout(5000); dump_dom(pg, "photos")
        # open seeded photo thumbnail (first asset tile)
        pg.mouse.click(380, 250)  # seeded thumbnail (51734847640 screenshot)
        pg.wait_for_timeout(3000); dump_dom(pg, "photo")
        try_click(pg, ["[aria-label*='Info' i]", "[aria-label*='Details' i]",
                       "button:has-text('Info')"], "info")
        pg.wait_for_timeout(2500); dump_dom(pg, "info")
        # location row / edit affordances vary; try text then aria
        # 51736984737: aria location matched "Show file location";
        # exact "Add a location" button via JS click (below fold).
        print("add-loc js", pg.evaluate("""() => {
          const els=[...document.querySelectorAll('button')];
          const el=els.find(e=>(e.textContent||'').trim()==='Add a location')
                || els.find(e=>/add a location|edit location/i.test(e.textContent||''));
          if(el){ el.scrollIntoView(); el.click(); return el.textContent.trim(); }
          return null; }"""), flush=True)
        pg.wait_for_timeout(3000); dump_dom(pg, "edit-loc-open")
        dump_dom(pg, "loc-form")
        # Fill lat/lon: labelled inputs first, else first two dialog inputs
        filled = pg.evaluate("""() => {
          const els=[...document.querySelectorAll('input')].filter(e=>!['hidden','checkbox','radio','file'].includes(e.type));
          const info=els.map(e=>({id:e.id,name:e.name,type:e.type,ph:e.placeholder||'',
            label:(e.labels&&e.labels[0]?e.labels[0].textContent:''),
            aria:e.getAttribute('aria-label')||''}));
          function set(el,v){ if(!el) return false; el.focus();
            const s=Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype,'value').set;
            s.call(el,v); el.dispatchEvent(new Event('input',{bubbles:true}));
            el.dispatchEvent(new Event('change',{bubbles:true})); return true; }
          const by=re=>els.find(e=>re.test(e.id+' '+e.name+' '+(e.placeholder||'')+' '+(e.getAttribute('aria-label')||'')+' '+(e.labels&&e.labels[0]?e.labels[0].textContent:'')));
          let lat=by(/lat/i), lon=by(/lon|lng/i);
          if(!lat && els.length>=2){ lat=els[els.length-2]; lon=els[els.length-1]; }
          return {info, lat:set(lat,'45.4642'), lon:set(lon,'9.1900')};
        }""")
        print("filled loc", filled, flush=True)
        pg.wait_for_timeout(1000); dump_dom(pg, "before-save")
        try_click(pg, ["button:has-text('Update')", "button:has-text('Save')",
                       "button:has-text('Confirm')", "button[type=submit]"], "update")
        pg.wait_for_timeout(4000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
