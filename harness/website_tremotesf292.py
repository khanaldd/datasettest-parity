#!/usr/bin/env python3
import json,time,os,sys
sys.path.insert(0,os.path.dirname(__file__))
from prove_tremotesf292 import seed,get
from playwright.sync_api import sync_playwright
EVID=os.environ.get("EVIDENCE_DIR","evidence"); os.makedirs(EVID,exist_ok=True)
before=seed(); print("website before",before)
with sync_playwright() as p:
    b=p.chromium.launch(headless=True)
    pg=b.new_page(viewport={"width":1280,"height":900})
    pg.goto("http://127.0.0.1:12000/transmission/web/",wait_until="networkidle",timeout=60000)
    pg.wait_for_timeout(3000); pg.screenshot(path=f"{EVID}/web-0.png"); print(pg.content()[:4000])
    # Preferences / settings gear
    pg.click("#toolbar-overflow",timeout=5000); pg.wait_for_timeout(1500); pg.screenshot(path=f"{EVID}/web-overflow.png"); print("OVERFLOW",pg.evaluate("() => [...document.querySelectorAll('button,a,[role=menuitem]')].map(e=>({t:e.textContent.trim(),id:e.id,cls:e.className}))"))
    for sel in ["text=Preferences","#toolbar-preferences","button[title*='Preferences']","[aria-label*='Preferences']","text=Settings"]:
        try: pg.click(sel,timeout=4000); break
        except Exception as e: print("click fail",sel,e)
    pg.wait_for_timeout(2000); pg.screenshot(path=f"{EVID}/web-prefs.png"); print(pg.content()[:8000])
    # Speed tab
    for sel in ["text=Speed","#pref-speed-tab","button:has-text('Speed')"]:
        try: pg.click(sel,timeout=4000); break
        except Exception as e: print("speed fail",sel,e)
    pg.wait_for_timeout(1500); pg.screenshot(path=f"{EVID}/web-speed.png"); print(pg.content()[:12000])
    # Fill alt speed inputs by id/name/label heuristics
    filled=pg.evaluate("""() => {
      const inputs=[...document.querySelectorAll('input')];
      const info=inputs.map(i=>({id:i.id,name:i.name,type:i.type,value:i.value,label:(i.labels&&i.labels[0]?i.labels[0].textContent:'')}));
      function set(el,v){ if(!el) return false; el.focus(); el.value=v; el.dispatchEvent(new Event('input',{bubbles:true})); el.dispatchEvent(new Event('change',{bubbles:true})); el.blur(); return true;}
      let dl=inputs.find(i=>/alt.*down|download.*alt|turtle.*down/i.test(i.id+i.name)) || inputs.filter(i=>i.type=='number'||i.type=='text')[2];
      let ul=inputs.find(i=>/alt.*up|upload.*alt|turtle.*up/i.test(i.id+i.name)) || inputs.filter(i=>i.type=='number'||i.type=='text')[3];
      return {info, dl:set(dl,'111'), ul:set(ul,'222'), dlId:dl&&dl.id, ulId:ul&&ul.id};
    }""")
    print("filled",filled)
    pg.wait_for_timeout(2500); pg.screenshot(path=f"{EVID}/web-after.png")
    b.close()
after=get(); print("website after",after)
json.dump({"tag":"website","before":before,"after":after},open(f"{EVID}/website-result.json","w"),indent=2)
