#!/usr/bin/env python3
"""wger-1100 website kill-check: add log 100 x5, set weight unit lb if
web form offers it (profile already lb seeded). Expect unit lb."""
import os,sys,json
sys.path.insert(0,os.path.dirname(__file__))
from prove_wger1100 import seed,get,BASE
from common import USER,PASS
from web_common import *  # noqa
from playwright.sync_api import sync_playwright
before=seed(); print("website before",before,flush=True)
with sync_playwright() as p:
    b=p.chromium.launch(headless=True); pg=b.new_page(viewport={"width":1280,"height":900})
    pg.on("response",lambda r: print("RESP",r.status,r.url,flush=True) if "/api/" in r.url else None)
    pg.on("request",lambda r: print("REQ",r.method,r.url,(r.post_data or "")[:600],flush=True) if "/api/" in r.url and r.method!="GET" else None)
    pg.goto(BASE+"/en/user/login",wait_until="networkidle",timeout=90000); pg.wait_for_timeout(2000); dump_dom(pg,"login")
    pg.fill("input[name=username]",USER); pg.fill("input[name=password]",PASS)
    try_click(pg,["input[type=submit]","button[type=submit]","button:has-text('Login')"],"login-submit")
    pg.wait_for_timeout(3000); dump_dom(pg,"after-login")
    pg.goto(BASE+"/en/routine/overview",wait_until="networkidle",timeout=90000); pg.wait_for_timeout(3000); dump_dom(pg,"overview")
    try_click(pg,["text=Parity Routine 1100"],"routine"); pg.wait_for_timeout(4000); dump_dom(pg,"routine")
    print("LINKS",pg.evaluate("() => [...document.querySelectorAll('a,button')].map(e=>({t:(e.textContent||'').trim().slice(0,50),href:e.getAttribute('href'),aria:e.getAttribute('aria-label')})).filter(x=>x.href||x.aria)"),flush=True)
    for lab in ["Day 1","2 Handed Kettlebell Swing"]:
        if try_click(pg,[f"text={lab}"],"click-"+lab):
            pg.wait_for_timeout(3000); dump_dom(pg,"clicked-"+lab)
            print("CONTROLS3",pg.evaluate("() => [...document.querySelectorAll('input,select,button')].map(e=>({name:e.name,type:e.type,value:e.value,t:(e.textContent||'').trim().slice(0,40),aria:e.getAttribute('aria-label'),opts:e.tagName=='SELECT'?[...e.options].map(o=>o.text+':'+o.value):undefined}))"),flush=True)
            pg.goto(BASE+"/en/routine/1/view",wait_until="networkidle",timeout=90000); pg.wait_for_timeout(2000)
    for url in ["/en/routine/1/edit","/en/routine/1/day/1/view","/en/routine/add"]:
        pg.goto(BASE+url,wait_until="networkidle",timeout=90000); pg.wait_for_timeout(3000); dump_dom(pg,"edit-"+url.split("/")[-2])
        print("CONTROLS2",pg.evaluate("() => [...document.querySelectorAll('input,select,button')].map(e=>({name:e.name,id:e.id,type:e.type,value:e.value,t:(e.textContent||'').trim().slice(0,40),aria:e.getAttribute('aria-label'),opts:e.tagName=='SELECT'?[...e.options].map(o=>o.text+':'+o.value):undefined}))"),flush=True)
    pg.goto(BASE+"/en/routine/1/view",wait_until="networkidle",timeout=90000); pg.wait_for_timeout(3000)
    try_click(pg,["a[href$='/add-logs']","[aria-label='Add training log']"],"add-logs"); pg.wait_for_timeout(4000); dump_dom(pg,"add-logs")
    print("CONTROLS",pg.evaluate("""() => [...document.querySelectorAll('input,select')].map(e=>({name:e.name,id:e.id,type:e.type,value:e.value,opts:e.tagName=='SELECT'?[...e.options].map(o=>({t:o.text,v:o.value})):undefined}))"""),flush=True)
    for field,val in [("repetitions","5"),("weight","100")]:
        sel=f"input[name='logs.0.{field}']"
        try:
            pg.click(sel,timeout=4000); pg.keyboard.press("Control+A"); pg.keyboard.type(val,delay=60); pg.keyboard.press("Tab"); print("typed",sel,val,flush=True)
        except Exception as e: print("type miss",sel,str(e)[:200],flush=True)
    # weight unit select if present: choose lb/pound option
    out=pg.evaluate("""() => { const sels=[...document.querySelectorAll('select')];
      const info=sels.map(s=>({name:s.name,id:s.id,opts:[...s.options].map(o=>o.text+':'+o.value)}));
      for (const s of sels){ const o=[...s.options].find(o=>/lb|pound/i.test(o.text));
        if(o && /weight|unit/i.test(s.name+' '+s.id)){ s.focus(); s.value=o.value;
          s.dispatchEvent(new Event('input',{bubbles:true})); s.dispatchEvent(new Event('change',{bubbles:true}));
          return {info, set:s.name+'='+o.value}; } }
      return {info, set:null}; }""")
    print("UNIT SELECT",json.dumps(out),flush=True)
    # React select may need native setter; also try playwright select_option
    try:
        for sel in ["select[name='logs.0.weight_unit']","select[name*='weight_unit']"]:
            if pg.locator(sel).count():
                opts=pg.evaluate(f"() => [...document.querySelector(\"{sel}\").options].map(o=>o.text+':'+o.value)")
                print("opts",sel,opts,flush=True)
                lb=[o.split(':')[-1] for o in opts if 'lb' in o.lower() or 'pound' in o.lower()]
                if lb: pg.select_option(sel,value=lb[0]); print("select_option",sel,lb[0],flush=True)
    except Exception as e: print("select_option miss",str(e)[:300],flush=True)
    dump_dom(pg,"filled")
    print("INPUT VALUES",pg.evaluate("() => [...document.querySelectorAll('input,select')].map(e=>({name:e.name,value:e.value}))"),flush=True)
    dump_dom(pg,"before-save")
    subs=pg.locator("button:text-is('Submit')"); print("submit count",subs.count(),flush=True)
    if subs.count(): subs.last.scroll_into_view_if_needed(); subs.last.click()
    else: try_click(pg,["button:text-is('Save')","button[type=submit]"],"save")
    pg.wait_for_timeout(9000); dump_dom(pg,"after-save")
    print("BODY",pg.evaluate("() => document.body.innerText")[:1500],flush=True)
    b.close()
after=get(); write_result(before,after)
