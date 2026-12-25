#!/usr/bin/env python3
"""mealie-54 website kill-check/arm: Mealie web recipe servings 4->8,
Add to meal plan, save; readback recipeScale must be 2.0 (PR8701).
Explore-first DOM dumps at every step."""
import os, sys, json
sys.path.insert(0, os.path.dirname(__file__))
from prove_mealie54 import seed, get, BASE, EMAIL, MEALIE_PASS, RECIPE
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright

before = seed()
print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/login", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "login")
    fill_any(pg, ["input[type=email]", "input[name=email]",
                  "input[autocomplete=username]", "input[type=text]"],
             EMAIL, "email")
    fill_any(pg, ["input[type=password]"], MEALIE_PASS, "pass")
    click_any(pg, ["button:has-text('Login')", "button:has-text('Log in')",
                   "button[type=submit]"], "submit")
    pg.wait_for_timeout(5000); dump_dom(pg, "home")
    pg.goto(BASE + "/g/home/r/parity-stew", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(4000); dump_dom(pg, "recipe-direct")
    if RECIPE not in pg.inner_text("body"):
        pg.goto(BASE + "/", wait_until="networkidle", timeout=90000)
        pg.wait_for_timeout(3000); dump_dom(pg, "home2")
    # open recipe card
    try:
        pg.get_by_text(RECIPE, exact=False).first.click(timeout=8000)
    except Exception as e:
        print("recipe click miss", str(e)[:300], flush=True)
        # try group recipe route variants
        for path in ["/g/home/r/parity-stew", "/recipe/parity-stew"]:
            pg.goto(BASE + path, wait_until="networkidle", timeout=60000)
            pg.wait_for_timeout(3000); dump_dom(pg, "recipe-route")
            if RECIPE in pg.inner_text("body"):
                break
    pg.wait_for_timeout(4000); dump_dom(pg, "recipe")
    print("RECIPE BODY", pg.inner_text("body")[:3000].replace("\n", " | "),
          flush=True)
    # Scale chips "As written"/"Serves 4": inspect + click chip element
    chipinfo = pg.evaluate("""() => {
      const els=[...document.querySelectorAll('*')].filter(e=>
        e.children.length==0 && /As written|Serves 4/.test(e.textContent||''));
      return els.map(e=>{let p=e; for(let i=0;i<4&&p.parentElement;i++)p=p.parentElement;
        return {t:e.textContent.trim(), cls:e.className,
          parent:p.outerHTML.slice(0,800)};});}""")
    print("CHIP INFO", json.dumps(chipinfo)[:5000], flush=True)
    for attempt in range(3):
        rect = pg.evaluate("""() => {
          const els=[...document.querySelectorAll('.v-card--link')]
            .filter(e=>(e.textContent||'').trim().startsWith('Serves'));
          if(!els.length) return null;
          const r=els[0].getBoundingClientRect();
          return {x:r.x+r.width/2, y:r.y+r.height/2};}""")
        print("serves rect", rect, flush=True)
        if rect:
            pg.mouse.click(rect["x"], rect["y"])
            pg.wait_for_timeout(2500)
            overlays = pg.evaluate("""() => [...document.querySelectorAll(
              '.v-overlay,.v-menu,[role=menu],[role=listbox]')]
              .map(e=>e.outerHTML.slice(0,3000))""")
            print("OVERLAYS", json.dumps(overlays)[:6000], flush=True)
        clicked = pg.evaluate("""(attempt) => {
          const els=[...document.querySelectorAll('.v-card')]
            .filter(e=>/Serves/.test(e.textContent||'')
              && !e.className.includes('disabled'));
          const info=els.map(e=>({t:e.textContent.trim(), cls:e.className}));
          const target=els[attempt % Math.max(els.length,1)];
          if(target){target.click(); return {clicked:target.textContent.trim(), info};}
          return {clicked:null, info};}""", attempt)
        print("chip click", attempt, json.dumps(clicked)[:2000], flush=True)
        pg.wait_for_timeout(2000); dump_dom(pg, f"chip{attempt}")
        print("CHIP BODY", pg.inner_text("body")[:2500].replace("\n", " | "),
              flush=True)
        body = pg.inner_text("body")
        if any(k in body for k in ["2x", "Scale", "Servings", "1/2"]):
            break
    # scale options / input after chip click
    acted = pg.evaluate("""() => {
      const els=[...document.querySelectorAll(
        'button,[role=option],[role=menuitem],.v-list-item,.v-chip')]
        .filter(e=>e.offsetParent);
      const info=els.map(e=>(e.textContent||'').trim().slice(0,60)).filter(Boolean);
      const inputs=[...document.querySelectorAll('input')].filter(e=>e.offsetParent)
        .map(e=>({type:e.type, val:e.value, ph:e.placeholder,
          label:e.labels&&e.labels[0]?e.labels[0].textContent.trim():''}));
      return {info, inputs};}""")
    print("SCALE CONTROLS", json.dumps(acted)[:5000], flush=True)
    filled = pg.evaluate("""() => {
      const inputs=[...document.querySelectorAll('input')].filter(e=>
        e.offsetParent && ['text','number',''].includes(e.type));
      for(const e of inputs){
        const lab=((e.labels&&e.labels[0]?e.labels[0].textContent:'')
          +' '+e.placeholder).toLowerCase();
        if(/serv|scale|yield/.test(lab) || e.value=='4' || e.value=='1'){
          e.focus(); e.select(); return {lab, val:e.value};}}
      return null;}""")
    print("servings input", filled, flush=True)
    if filled:
        pg.keyboard.type("8"); pg.wait_for_timeout(1000)
        dump_dom(pg, "servings-typed")
        pg.keyboard.press("Enter"); pg.wait_for_timeout(1500)
    else:
        for opt in ["2x", "2 x", "Double", "8"]:
            if try_click(pg, [f"text={opt}"], "scale-opt"):
                break
        pg.wait_for_timeout(1500)
    dump_dom(pg, "servings-set")
    print("SERVINGS BODY", pg.inner_text("body")[:2000].replace("\n", " | "),
          flush=True)
    pg.evaluate("window.scrollTo(0,0)"); pg.wait_for_timeout(1000)
    dump_dom(pg, "recipe-top")
    opened = try_click(pg, ["text=Add to Meal Plan", "text=Add to meal plan"],
                       "add-plan")
    if not opened:
        pg.mouse.click(1235, 426)
        pg.wait_for_timeout(2000); dump_dom(pg, "overflow")
        print("OVERFLOW BODY", pg.inner_text("body")[:3000].replace("\n", " | "),
              flush=True)
        opened = try_click(pg, ["text=Add to Meal Plan",
                                "text=Add to meal plan",
                                "text=Add to Meal Planner",
                                "text=Add to Plan"],
                           "add-plan2")
    if not opened:
        pg.mouse.click(1145, 426)
        pg.wait_for_timeout(2000); dump_dom(pg, "list-icon")
        print("LISTICON BODY", pg.inner_text("body")[:3000].replace("\n", " | "),
              flush=True)
    pg.wait_for_timeout(3000); dump_dom(pg, "plan-dialog")
    print("DIALOG BODY", pg.inner_text("body")[:3000].replace("\n", " | "),
          flush=True)
    # Add-to-Plan dialog may carry recipeScale/servings input (PR8701)
    dlg = pg.evaluate("""() => {
      const inputs=[...document.querySelectorAll('input')].filter(e=>e.offsetParent)
        .map(e=>({type:e.type, val:e.value, ph:e.placeholder,
          label:e.labels&&e.labels[0]?e.labels[0].textContent.trim():''}));
      const btns=[...document.querySelectorAll('button')].filter(e=>e.offsetParent)
        .map(e=>(e.textContent||'').trim()).filter(Boolean);
      return {inputs, btns};}""")
    print("PLAN DIALOG CONTROLS", json.dumps(dlg)[:4000], flush=True)
    filled = pg.evaluate("""() => {
      const inputs=[...document.querySelectorAll('input')].filter(e=>
        e.offsetParent && ['text','number',''].includes(e.type));
      for(const e of inputs){
        const lab=((e.labels&&e.labels[0]?e.labels[0].textContent:'')
          +' '+e.placeholder).toLowerCase();
        if(/scale|serv|yield|quantity/.test(lab)){
          e.focus(); e.select(); return {lab, val:e.value};}}
      return null;}""")
    print("plan scale input", filled, flush=True)
    if filled:
        # scale field: 2 (8/4); servings field: 8. Decide by label/value.
        val = "8" if "serv" in filled["lab"] else "2"
        pg.keyboard.type(val); pg.wait_for_timeout(1000)
        dump_dom(pg, "plan-scale-typed")
    # entry type Dinner if selectable
    try_click(pg, ["text=Dinner"], "dinner")
    pg.wait_for_timeout(1000); dump_dom(pg, "plan-dialog2")
    try_click(pg, ["button:has-text('Save')", "button:has-text('Add')",
                   "button:has-text('Confirm')", "button:has-text('Create')"],
              "save-plan")
    pg.wait_for_timeout(4000); dump_dom(pg, "after-save")
    b.close()
after = get()
print("website after", after, flush=True)
write_result(before, after)
