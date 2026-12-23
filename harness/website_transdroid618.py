#!/usr/bin/env python3
"""Website arm transdroid-618: qBittorrent 4.4.5 WebUI, same task: Add
torrent link, paste same magnet (dn=Parity%20Magnet%20Name%20618).
Expect right: {"name": "Parity Magnet Name 618"}.
Explore-style: dumps DOM controls/screenshots at each step, label/id
fallbacks. Default admin/adminadmin (made-up test account only)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_transdroid618 import seed, get, wait_get, BASE, MAGNET, USER, PASS
from playwright.sync_api import sync_playwright

EVID = os.environ.get("EVIDENCE_DIR", "evidence"); os.makedirs(EVID, exist_ok=True)

def dump_dom(pg, tag):
    info = pg.evaluate("""() => ({
      buttons: [...document.querySelectorAll('button,a,[role=button],input[type=button],input[type=submit]')]
        .map(e=>({t:(e.textContent||e.value||'').trim().slice(0,60),id:e.id,title:e.title||''})),
      inputs: [...document.querySelectorAll('input,textarea,select')]
        .map(e=>({id:e.id,name:e.name,type:e.type||e.tagName,
                  label:(e.labels&&e.labels[0]?e.labels[0].textContent.trim():'')}))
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
    for sel in ["#username", "input[name=username]"]:
        try: pg.fill(sel, USER, timeout=3000); break
        except Exception as e: print("user fill fail", sel, str(e)[:150])
    for sel in ["#password", "input[name=password]", "input[type=password]"]:
        try: pg.fill(sel, PASS, timeout=3000); break
        except Exception as e: print("pass fill fail", sel, str(e)[:150])
    click_any(pg, ["#loginButton", "button:has-text('Login')", "input[type=submit]"], "login")
    pg.wait_for_timeout(3500); dump_dom(pg, "1-main")
    click_any(pg, ["#downloadButton", "button[title*='Add Torrent Link']",
                   "[title*='torrent link' i]", "text=Add Torrent Link"], "add-link")
    pg.wait_for_timeout(2000); dump_dom(pg, "2-add-dialog")
    filled = pg.evaluate("""(magnet) => {
      const els=[...document.querySelectorAll('textarea,input[type=text],input:not([type])')];
      const el=els.find(e=>e.tagName==='TEXTAREA' && (e.offsetWidth||e.offsetHeight))||els.find(e=>/url|magnet|link/i.test(e.id+' '+e.name+' '+(e.placeholder||'')))||els[0];
      if(!el) return null;
      el.focus(); el.value=magnet;
      el.dispatchEvent(new Event('input',{bubbles:true}));
      el.dispatchEvent(new Event('change',{bubbles:true}));
      return {id:el.id,name:el.name};
    }""", MAGNET)
    print("magnet filled", filled, flush=True)
    dump_dom(pg, "3-filled")
    click_any(pg, ["button:has-text('Download')", "button:has-text('Add')",
                   "input[value='Download']", ".ui-dialog button:has-text('OK')"], "confirm")
    pg.wait_for_timeout(3000); dump_dom(pg, "4-after")
    b.close()
after = wait_get(); print("website after", after, flush=True)
json.dump({"tag": "website", "before": before, "after": after},
          open(f"{EVID}/website-result.json", "w"), indent=2)
