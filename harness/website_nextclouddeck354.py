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
        probe=pg.evaluate("""() => [...document.querySelectorAll('*')].map(e=>({tag:e.tagName,cls:(e.className||'').toString().slice(0,80),title:e.title||'',aria:e.getAttribute&&e.getAttribute('aria-label')||'',text:(e.children.length===0?e.textContent.trim().slice(0,60):'')})).filter(x=>/due|date|calendar/i.test(x.cls+' '+x.title+' '+x.aria+' '+x.text)).slice(0,60)""")
        print("DUE PROBE",json.dumps(probe)[:4000],flush=True)
        leaves=pg.evaluate("""() => [...document.querySelectorAll('*')].filter(e=>e.children.length===0 && e.textContent.trim()).map(e=>{const r=e.getBoundingClientRect();return{t:e.textContent.trim().slice(0,70),tag:e.tagName,cls:(e.className||'').toString().slice(0,60),x:Math.round(r.x),y:Math.round(r.y),w:Math.round(r.width),h:Math.round(r.height)};}).filter(x=>x.w>0&&x.h>0)""")
        print("LEAVES",json.dumps(leaves)[:6000],flush=True)
        # click Due date label/field if present
        for sel in ["text=Due date","[aria-label*='Due' i]","input[placeholder*='Due' i]",".card-due-date","text=Select date"]:
            try:
                pg.click(sel,timeout=3000); print("clicked due",sel,flush=True); break
            except Exception as e: print("due click miss",sel,str(e)[:120],flush=True)
        pg.wait_for_timeout(2000); dump_dom(pg,"due-open")
        info=pg.evaluate("""() => [...document.querySelectorAll('input')]
          .map((e,i)=>{const r=e.getBoundingClientRect();return{i,type:e.type,value:e.value,ph:e.placeholder||'',aria:e.getAttribute('aria-label')||'',x:Math.round(r.x),y:Math.round(r.y),w:Math.round(r.width),h:Math.round(r.height)};}).filter(e=>e.w>0&&e.h>0)""")
        print("INPUTS2",json.dumps(info)[:4000],flush=True)
        # fill date/time inputs by type or value shape
        for e in info:
            val=None
            if e["type"]=="date": val="2027-01-15"
            elif e["type"]=="time": val="09:30"
            elif e["type"]=="datetime-local": val="2027-01-15T09:30"
            if val:
                try:
                    loc=pg.locator("input").nth(e["i"]); loc.click(timeout=3000)
                    loc.fill(val,timeout=3000); pg.keyboard.press("Tab")
                    print("filled",e,val,flush=True)
                except Exception as ex: print("fill dt miss",e,ex,flush=True)
        pg.wait_for_timeout(1500); dump_dom(pg,"due-filled")
        # calendar picker: click day 15 if a picker is open and no date input filled
        if not any(e["type"] in ("date","datetime-local") for e in info):
            for sel in ["td:has-text('15')","button:has-text('15')",".mx-calendar td"]:
                try:
                    pg.click(sel,timeout=3000); print("picker day",sel,flush=True); break
                except Exception as ex: print("picker miss",sel,str(ex)[:100],flush=True)
            pg.wait_for_timeout(1500); dump_dom(pg,"due-picked")
        for sel in ["button:has-text('Save')","button:has-text('OK')","button:has-text('Confirm')","text=Save"]:
            try:
                pg.click(sel,timeout=3000); print("save click",sel,flush=True); break
            except Exception as ex: print("save miss",sel,str(ex)[:100],flush=True)
        pg.wait_for_timeout(4000); dump_dom(pg,"after-save")
        print("api after web",get(),flush=True)
    b.close()
after=get(); print("website after",after,flush=True)
write_result(before,after)
