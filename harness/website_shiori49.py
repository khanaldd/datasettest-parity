#!/usr/bin/env python3
"""shiori-49 website arm (LOCAL PREP ONLY). Shiori web UI: new bookmark
example.com with archive+ebook+public+tags. MODE=explore: login+dump only.
Server 'create archive by default' stays OFF (compose env) so the explicit
web checkbox is what is tested; if v1.7.2 web UI lacks it, explore shows it."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_shiori49 import seed, get, get_settled, BASE, URL, USER, PASS
from playwright.sync_api import sync_playwright

EVID = os.environ.get("EVIDENCE_DIR", "evidence"); os.makedirs(EVID, exist_ok=True)
MODE = os.environ.get("MODE", "full")
before = seed(); print("website before", before)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/", wait_until="networkidle", timeout=60000)
    pg.wait_for_timeout(2500); pg.screenshot(path=f"{EVID}/web-0.png"); print(pg.content()[:8000])
    # login form (labels/ids vary by version; try common selectors)
    for sel, val in [("input[name=username], input#username, input[type=text]", USER),
                     ("input[name=password], input#password, input[type=password]", PASS)]:
        try: pg.fill(sel, val, timeout=5000)
        except Exception as e: print("login fill fail", sel, e)
    print("login controls", pg.evaluate("() => [...document.querySelectorAll('button,input,a')].map(e=>({tag:e.tagName,type:e.type||'',id:e.id,name:e.name||'',text:(e.textContent||e.value||'').trim().slice(0,60),href:e.href||'',cls:e.className||'',title:e.title||''}))"))
    for sel in ["input[type=submit]", "button:has-text('Login')", "button:has-text('Sign in')", "button[type=submit]", "text=Log In", "a:has-text('Log In')", "text=Login", "text=Sign in"]:
        try: pg.click(sel, timeout=4000); break
        except Exception as e: print("login click fail", sel, e)
    pg.keyboard.press("Enter")
    pg.wait_for_timeout(3000); pg.screenshot(path=f"{EVID}/web-home.png"); print(pg.content()[:8000])
    if MODE != "explore":
        for sel in ["a[title='Add new bookmark']", "text=New bookmark", "button:has-text('New')", "a:has-text('New')", "[aria-label*='add' i]"]:
            try: pg.click(sel, timeout=4000); break
            except Exception as e: print("new click fail", sel, e)
        pg.wait_for_timeout(2000); pg.screenshot(path=f"{EVID}/web-new.png"); print(pg.content()[:12000])
        filled = pg.evaluate("""(url) => {
          const inputs=[...document.querySelectorAll('input,textarea')];
          const info=inputs.map(i=>({id:i.id,name:i.name,type:i.type,
            label:(i.labels&&i.labels[0]?i.labels[0].textContent:'')}));
          function set(el,v){ if(!el) return false; el.focus(); el.value=v;
            el.dispatchEvent(new Event('input',{bubbles:true}));
            el.dispatchEvent(new Event('change',{bubbles:true})); el.blur(); return true; }
          const byLabel=re=>inputs.find(i=>re.test(i.id+' '+i.name+' '+(i.labels&&i.labels[0]?i.labels[0].textContent:'')));
          const out={info};
          out.url=set(byLabel(/url/i)||inputs.find(i=>i.type=='url'||i.type=='text'), url);
          out.tags=set(byLabel(/tag/i), 'parity, reading');
          for (const [k,re] of [['archive',/archive/i],['ebook',/ebook/i],['public',/public/i]]) {
            const cb=inputs.find(i=>i.type=='checkbox'&&re.test(i.id+' '+i.name+' '+(i.labels&&i.labels[0]?i.labels[0].textContent:'')));
            out[k]=cb?{id:cb.id,checked:cb.checked} : null;
            if(cb&&!cb.checked) cb.click();
          }
          return out;
        }""", URL)
        print("filled", filled)
        # JS set hit search box (51336028746); fill dialog by placeholder
        try: pg.fill("input[placeholder^='Url']", URL, timeout=5000)
        except Exception as e: print("url placeholder fill fail", e)
        try: pg.fill("input[placeholder^='Comma']", "parity, reading", timeout=5000)
        except Exception as e: print("tags placeholder fill fail", e)
        pg.wait_for_timeout(1000); pg.screenshot(path=f"{EVID}/web-filled.png")
        print("save controls", pg.evaluate("() => [...document.querySelectorAll('button,input,a')].map(e=>({tag:e.tagName,type:e.type||'',id:e.id,name:e.name||'',text:(e.textContent||e.value||'').trim().slice(0,60),href:e.href||'',cls:e.className||'',title:e.title||''}))"))
        for sel in ["a.custom-dialog-button.main", "a:has-text('OK')", "button:has-text('Save')", "a:has-text('Save')", "input[type=submit]", "button[type=submit]"]:
            try: pg.click(sel, timeout=4000); break
            except Exception as e: print("save click fail", sel, e)
        pg.wait_for_timeout(3000); pg.screenshot(path=f"{EVID}/web-after.png")
    b.close()
after = get_settled() if MODE != "explore" else get()
print("website after", after)
json.dump({"tag": "website", "before": before, "after": after},
          open(f"{EVID}/website-result.json", "w"), indent=2)
