#!/usr/bin/env python3
"""tremotesf-53 website arm (LOCAL PREP ONLY). Transmission 3.00 web UI:
Preferences > Speed, enable alternative speed limits, download 111, upload 222.
Seed is disabled 50/50, so the enable checkbox must be ticked here too."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_tremotesf53 import seed, get
from playwright.sync_api import sync_playwright
EVID = os.environ.get("EVIDENCE_DIR", "evidence"); os.makedirs(EVID, exist_ok=True)
before = seed(); print("website before", before)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto("http://127.0.0.1:12001/transmission/web/", wait_until="networkidle", timeout=60000)
    pg.wait_for_timeout(3000); pg.screenshot(path=f"{EVID}/web-0.png"); print(pg.content()[:4000])
    for sel in ["text=Preferences", "#toolbar-preferences", "button[title*='Preferences']", "[aria-label*='Preferences']", "text=Settings"]:
        try: pg.click(sel, timeout=4000); break
        except Exception as e: print("click fail", sel, e)
    pg.wait_for_timeout(2000); pg.screenshot(path=f"{EVID}/web-prefs.png"); print(pg.content()[:8000])
    for sel in ["text=Speed", "#pref-speed-tab", "button:has-text('Speed')"]:
        try: pg.click(sel, timeout=4000); break
        except Exception as e: print("speed fail", sel, e)
    pg.wait_for_timeout(1500); pg.screenshot(path=f"{EVID}/web-speed.png"); print(pg.content()[:12000])
    filled = pg.evaluate("""() => {
      const inputs=[...document.querySelectorAll('input')];
      const info=inputs.map(i=>({id:i.id,name:i.name,type:i.type,value:i.value,checked:i.checked,label:(i.labels&&i.labels[0]?i.labels[0].textContent:'')}));
      function set(el,v){ if(!el) return false; el.focus(); el.value=v; el.dispatchEvent(new Event('input',{bubbles:true})); el.dispatchEvent(new Event('change',{bubbles:true})); el.blur(); return true;}
      let cb=inputs.find(i=>i.type=='checkbox' && /alt|turtle/i.test(i.id+i.name+(i.labels&&i.labels[0]?i.labels[0].textContent:'')));
      let cbClicked=false;
      if(cb && !cb.checked){ cb.click(); cbClicked=true; }
      let dl=inputs.find(i=>/alt.*down|download.*alt|turtle.*down/i.test(i.id+i.name)) || inputs.filter(i=>i.type=='number'||i.type=='text')[2];
      let ul=inputs.find(i=>/alt.*up|upload.*alt|turtle.*up/i.test(i.id+i.name)) || inputs.filter(i=>i.type=='number'||i.type=='text')[3];
      return {info, cbId:cb&&cb.id, cbClicked, dl:set(dl,'111'), ul:set(ul,'222'), dlId:dl&&dl.id, ulId:ul&&ul.id};
    }""")
    print("filled", filled)
    pg.wait_for_timeout(2500); pg.screenshot(path=f"{EVID}/web-after.png")
    b.close()
after = get(); print("website after", after)
json.dump({"tag": "website", "before": before, "after": after}, open(f"{EVID}/website-result.json", "w"), indent=2)
