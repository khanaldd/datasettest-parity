#!/usr/bin/env python3
"""Website arm qbitcontroller-108: qBittorrent 4.6.0 WebUI, same task as app:
add same magnet + category parity-cat, management mode Default/Automatic.
Expect right: {"auto_tmm": true, "save_path": "/downloads/parity-cat"}.
Explore-style: dumps DOM controls/screenshots at each step, label/id
fallbacks. Default admin/adminadmin (made-up test account only)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_qbitcontroller108 import seed, get, wait_get, BASE, MAGNET, USER, PASS
from playwright.sync_api import sync_playwright

EVID = os.environ.get("EVIDENCE_DIR", "evidence"); os.makedirs(EVID, exist_ok=True)

def dump_dom(pg, tag):
    info = pg.evaluate("""() => ({
      buttons: [...document.querySelectorAll('button,a,[role=button],input[type=button],input[type=submit]')]
        .map(e=>({t:(e.textContent||e.value||'').trim().slice(0,60),id:e.id,title:e.title||''})),
      inputs: [...document.querySelectorAll('input,textarea,select')]
        .map(e=>({id:e.id,name:e.name,type:e.type||e.tagName,
                  label:(e.labels&&e.labels[0]?e.labels[0].textContent.trim():''),
                  opts:e.tagName=='SELECT'?[...e.options].map(o=>o.text):undefined}))
    })""")
    print("DOM", tag, json.dumps(info)[:6000], flush=True)
    pg.screenshot(path=f"{EVID}/web-{tag}.png")
    return info

def click_any(pg, sels, tag):
    for sel in sels:
        try:
            pg.click(sel, timeout=4000); print("clicked", tag, sel, flush=True); return sel
        except Exception as e:
            print("click fail", tag, sel, str(e)[:200], flush=True)
    raise RuntimeError(f"click_any failed {tag} {sels}")

before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/", wait_until="networkidle", timeout=60000)
    pg.wait_for_timeout(2500); dump_dom(pg, "0-login")
    # Login form (ids username/password/loginButton in stock WebUI).
    for sel, val in [("#username", USER), ("input[name=username]", USER)]:
        try: pg.fill(sel, val, timeout=3000); break
        except Exception as e: print("user fill fail", sel, str(e)[:150])
    for sel in ["#password", "input[name=password]", "input[type=password]"]:
        try: pg.fill(sel, PASS, timeout=3000); break
        except Exception as e: print("pass fill fail", sel, str(e)[:150])
    click_any(pg, ["#login", "#loginButton", "button:has-text('Login')", "input[type=submit]"], "login")
    pg.wait_for_timeout(3500); dump_dom(pg, "1-main")
    # Add torrent link (toolbar magnet/link button).
    click_any(pg, ["#downloadButton", "button[title*='Add Torrent Link']",
                   "[title*='torrent link' i]", "text=Add Torrent Link"], "add-link")
    pg.wait_for_timeout(2000); dump_dom(pg, "2-add-dialog")
    # Dialog lives in an iframe (51325028360: main-frame fill timed out)
    print("frames", [f.url for f in pg.frames], flush=True)
    filled=None
    for fr in pg.frames:
        try:
            info=fr.evaluate("""() => ({tas:[...document.querySelectorAll('textarea')].map(e=>e.id),
              sels:[...document.querySelectorAll('select')].map(s=>({id:s.id,opts:[...s.options].map(o=>o.text)})),
              btns:[...document.querySelectorAll('button,input[type=button],input[type=submit]')].map(e=>(e.textContent||e.value||'').trim())})""")
            print("frame dom", fr.url, info, flush=True)
        except Exception as e:
            print("frame dom fail", fr.url, str(e)[:150], flush=True); continue
        if not info["tas"]: continue
        try:
            fr.fill("textarea", MAGNET, timeout=4000); filled=fr.url; print("magnet filled in frame", filled, flush=True)
        except Exception as e:
            print("frame fill fail", str(e)[:200], flush=True)
            fr.evaluate("""(m)=>{const t=document.querySelector('textarea');t.focus();t.value=m;
              t.dispatchEvent(new Event('input',{bubbles:true}));t.dispatchEvent(new Event('change',{bubbles:true}));}""", MAGNET)
            filled=fr.url+"-js"
        sel_info=fr.evaluate("""() => {const out=[];
          for(const s of document.querySelectorAll('select')){
            const opts=[...s.options].map(o=>o.text.trim());
            const cat=opts.findIndex(o=>o=='parity-cat');
            if(cat>=0){s.selectedIndex=cat;s.dispatchEvent(new Event('change',{bubbles:true}));}
            out.push({id:s.id,opts,chosen:s.options[s.selectedIndex]?.text});}
          return out;}""")
        print("frame selects", sel_info, flush=True)
        dump_dom(pg, "3-filled")
        for sel in ["button:has-text('Download')","input[value='Download']","button:has-text('Add')"]:
            try:
                fr.click(sel, timeout=4000); print("frame confirm clicked", sel, flush=True); break
            except Exception as e: print("frame confirm fail", sel, str(e)[:150], flush=True)
        break
    if not filled:
        raise RuntimeError("website magnet field not found in any frame")
    pg.wait_for_timeout(3000); dump_dom(pg, "4-after")
    b.close()
after = wait_get(); print("website after", after, flush=True)
json.dump({"tag": "website", "before": before, "after": after},
          open(f"{EVID}/website-result.json", "w"), indent=2)
