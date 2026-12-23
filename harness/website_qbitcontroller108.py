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
    # Magnet URL field: textarea/input in dialog.
    filled = pg.evaluate("""(magnet) => {
      const els=[...document.querySelectorAll('textarea,input[type=text],input:not([type])')];
      const el=els.find(e=>/url|magnet|link/i.test((e.id||'')+' '+(e.name||'')+' '+(e.placeholder||'')))||els[0];
      if(!el) return null;
      el.focus(); el.value=magnet;
      el.dispatchEvent(new Event('input',{bubbles:true}));
      el.dispatchEvent(new Event('change',{bubbles:true}));
      return {id:el.id,name:el.name};
    }""", MAGNET)
    print("magnet filled", filled, flush=True)
    # Category select -> parity-cat; management mode -> Automatic/Default if present.
    sel_info = pg.evaluate("""() => {
      const out=[];
      for (const s of document.querySelectorAll('select')) {
        const opts=[...s.options].map(o=>o.text.trim());
        const cat=opts.findIndex(o=>o=='parity-cat');
        const auto=opts.findIndex(o=>/^(Automatic|Default)$/i.test(o));
        if (cat>=0){ s.selectedIndex=cat; s.dispatchEvent(new Event('change',{bubbles:true})); }
        else if (auto>=0 && /tmm|management|mode/i.test((s.id||'')+' '+(s.name||''))){
          s.selectedIndex=auto; s.dispatchEvent(new Event('change',{bubbles:true})); }
        out.push({id:s.id,name:s.name,opts,chosen:s.options[s.selectedIndex]?.text});
      }
      return out;
    }""")
    print("selects", sel_info, flush=True)
    dump_dom(pg, "3-filled")
    click_any(pg, ["#downloadButton + *", "button:has-text('Download')",
                   "button:has-text('Add')", "input[value='Download']",
                   ".ui-dialog button:has-text('OK')"], "confirm")
    pg.wait_for_timeout(3000); dump_dom(pg, "4-after")
    b.close()
after = wait_get(); print("website after", after, flush=True)
json.dump({"tag": "website", "before": before, "after": after},
          open(f"{EVID}/website-result.json", "w"), indent=2)
