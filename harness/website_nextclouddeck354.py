#!/usr/bin/env python3
"""deck-354 website kill-check: Deck web 0.8.3 create card, set due
date/time 09:30 in card detail, save. Expect duedate_time 09:30.
Explore mode dumps DOM/inputs only."""
import os,sys,json
sys.path.insert(0,os.path.dirname(__file__))
from prove_nextclouddeck354 import seed,get,PORT,BOARD,CARD
from common import USER,PASS
from web_common import *  # noqa
from playwright.sync_api import sync_playwright
before=seed(); print("website before",before,flush=True)
with sync_playwright() as p:
    b=p.chromium.launch(headless=True)
    ctx=b.new_context(viewport={"width":1400,"height":1000},timezone_id="UTC")
    pg=ctx.new_page()
    pg.goto(f"http://127.0.0.1:{PORT}/apps/deck/",wait_until="networkidle",timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg,"landing")
    try: login_generic(pg,USER,PASS,"web-login")
    except Exception as e: print("login miss",e,flush=True)
    pg.wait_for_timeout(3000); dump_dom(pg,"after-login")
    try_click(pg,[f"text={BOARD}"],"board"); pg.wait_for_timeout(4000); dump_dom(pg,"board")
    if MODE!="explore":
        # Deck 0.8 web: 'Add card' is a span in stack footer (51772625176)
        clicked=pg.evaluate("""() => {const e=[...document.querySelectorAll('*')].find(x=>x.children.length===0 && x.textContent.trim()==='Add card'); if(e){e.click(); return e.tagName+' '+e.className;} return null;}""")
        print("add card click",clicked,flush=True)
        pg.wait_for_timeout(2000); dump_dom(pg,"add-card-form")
        try:
            pg.click("input[placeholder='Enter a card title']",timeout=5000); pg.keyboard.type(CARD,delay=40)
        except Exception as e:
            print("fill miss",e,flush=True)
            info0=pg.evaluate("""() => [...document.querySelectorAll('input')].map((e,i)=>({i,type:e.type,ph:e.placeholder||'',id:e.id}))""")
            print("INPUTS0",info0,flush=True)
            raise
        dump_dom(pg,"before-save")
        pg.keyboard.press("Enter"); pg.wait_for_timeout(3000); dump_dom(pg,"after-create")
        # card detail may auto-open; else click card
        probe0=pg.evaluate("""() => [...document.querySelectorAll('*')].filter(e=>/card/i.test((e.className||'').toString())).map(e=>{const r=e.getBoundingClientRect();return{tag:e.tagName,cls:(e.className||'').toString().slice(0,90),text:e.textContent.trim().slice(0,60),x:Math.round(r.x),y:Math.round(r.y),w:Math.round(r.width),h:Math.round(r.height)};}).filter(x=>x.w>0&&x.h>0).slice(0,50)""")
        print("CARD PROBE",json.dumps(probe0)[:5000],flush=True)
        opened=pg.evaluate("""(card) => {const es=[...document.querySelectorAll('*')].filter(x=>x.children.length===0 && x.textContent.trim()===card); if(es.length){const e=es[es.length-1]; const r=e.getBoundingClientRect(); return {n:es.length,x:r.x+r.width/2,y:r.y+r.height/2};} return {n:0};}""",CARD)
        # card title click = inline edit; options button opens menu
        try:
            pg.dblclick(".card-upper",timeout=5000); print("card dblclick",flush=True)
            pg.wait_for_timeout(2500); dump_dom(pg,"card-dblclick")
            leaves0=pg.evaluate("""() => [...document.querySelectorAll('*')].filter(e=>e.children.length===0 && e.textContent.trim()).map(e=>{const r=e.getBoundingClientRect();return{t:e.textContent.trim().slice(0,60),x:Math.round(r.x),y:Math.round(r.y),w:Math.round(r.width),h:Math.round(r.height)};}).filter(x=>x.w>0&&x.h>0&&x.x>300)""")
            print("DBL LEAVES",json.dumps(leaves0)[:4000],flush=True)
            side=pg.evaluate("""() => [...document.querySelectorAll('*')].map(e=>{const r=e.getBoundingClientRect();return{tag:e.tagName,cls:(e.className||'').toString().slice(0,80),title:e.title||'',text:e.children.length===0?e.textContent.trim().slice(0,50):'',x:Math.round(r.x),y:Math.round(r.y),w:Math.round(r.width),h:Math.round(r.height)};}).filter(x=>x.w>0&&x.h>0&&x.x>=1000&&x.y<400)""")
            print("SIDEBAR",json.dumps(side)[:7000],flush=True)
        except Exception as e: print("dblclick miss",e,flush=True)
        try:
            pg.click("button.card-options",timeout=5000); print("card options clicked",flush=True)
        except Exception as e:
            print("card options miss",e,flush=True)
            if opened.get("n"): pg.mouse.click(opened["x"],opened["y"])
        pg.wait_for_timeout(2000); dump_dom(pg,"card-menu")
        menu=pg.evaluate("""() => [...document.querySelectorAll('*')].filter(e=>e.children.length===0 && e.textContent.trim()).map(e=>{const r=e.getBoundingClientRect();return{t:e.textContent.trim().slice(0,60),x:Math.round(r.x),y:Math.round(r.y),w:Math.round(r.width),h:Math.round(r.height)};}).filter(x=>x.w>0&&x.h>0&&x.x>300)""")
        print("MENU LEAVES",json.dumps(menu)[:4000],flush=True)
        for lab in ["Edit card","Open card","Details","Edit"]:
            hit=[m for m in menu if m["t"]==lab]
            if hit:
                pg.mouse.click(hit[0]["x"]+hit[0]["w"]/2,hit[0]["y"]+hit[0]["h"]/2)
                print("menu clicked",lab,flush=True); break
        print("open card click",opened,flush=True); pg.wait_for_timeout(3000)
        dump_dom(pg,"card-detail")
        info=pg.evaluate("""() => [...document.querySelectorAll('input')]
          .map((e,i)=>{const r=e.getBoundingClientRect();return{i,type:e.type,value:e.value,ph:e.placeholder||'',aria:e.getAttribute('aria-label')||'',cls:e.className||'',x:Math.round(r.x),y:Math.round(r.y),w:Math.round(r.width),h:Math.round(r.height)};}).filter(e=>e.w>0&&e.h>0)""")
        print("INPUTS",json.dumps(info)[:4000],flush=True)
        # Deck 0.8 sidebar: .datepicker-input + .timepicker-input (51783243799)
        for sel,val in [(".datepicker-input","01/15/2027"),(".timepicker-input","09:30")]:
            try:
                loc=pg.locator(sel); print("due input",sel,loc.count(),loc.first.input_value(),flush=True)
                loc.first.click(timeout=5000); pg.keyboard.press("Control+A")
                pg.keyboard.type(val,delay=50); pg.keyboard.press("Enter")
                pg.wait_for_timeout(1000); pg.keyboard.press("Escape")
                pg.wait_for_timeout(1500); print("due filled",sel,loc.first.input_value(),flush=True)
            except Exception as e: print("due fill miss",sel,e,flush=True)
            dump_dom(pg,"due-"+sel.split("-")[0][1:])
        pg.keyboard.press("Escape"); pg.wait_for_timeout(2000)
        try: pg.click(".details-view .icon-close",timeout=3000)
        except Exception as e: print("close miss",e,flush=True)
        pg.wait_for_timeout(2000); dump_dom(pg,"due-done")
        print("api after due",get(),flush=True)
        pg.wait_for_timeout(4000); dump_dom(pg,"after-save")
        print("api after web",get(),flush=True)
    b.close()
after=get(); print("website after",after,flush=True)
write_result(before,after)
