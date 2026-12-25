#!/usr/bin/env python3
"""wger-576 website arm / kill-check. Browser TZ America/New_York.
Same task: plan Parity576 (seeded via API if web create not found in
explore; core oracle = log ingredient in web UI), log 100g Parity576 Oats.
Expect hours_off=0 (web sends correct instant, per reporter evidence)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import prove_wger576 as P
from prove_wger576 import seed, get, BASE, PLAN, ING, auth_client
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright

before = seed(); print("website before", str(before)[:800], flush=True)
# Seed plan via API so web arm can log even if plan-create UI differs;
# print result so explore shows whether endpoint shape is right.
c = auth_client()
plan_id = None
for ep in ("/api/v2/nutritionplan/",):
    code, out = c.json("POST", ep, {"description": PLAN, "only_logging": True})
    print("seed plan", ep, code, str(out)[:400], flush=True)
    if isinstance(out, dict):
        plan_id = out.get("id")

# React bundle /static/react/main.js 404s: static volume unpopulated
# (51721192965). collectstatic into shared volume before browsing.
import subprocess
compose = os.path.join(os.path.dirname(__file__), "..", "cases",
                       "wger-576", "docker", "compose.yml")
r = subprocess.run(["docker", "compose", "-f", compose, "exec", "-T", "web",
                    "./manage.py", "collectstatic", "--noinput"],
                   capture_output=True, text=True, timeout=600)
print("collectstatic rc", r.returncode, (r.stdout or "")[-500:],
      (r.stderr or "")[-500:], flush=True)

with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    ctx = b.new_context(viewport={"width": 1280, "height": 900},
                        timezone_id="America/New_York")
    pg = ctx.new_page()
    pg.on("console", lambda m: print("CONSOLE", m.type, m.text[:300], flush=True))
    pg.on("requestfailed", lambda r: print("REQFAIL", r.url[:200], r.failure, flush=True))
    pg.on("response", lambda r: print("RESP", r.status, r.url[:160], flush=True)
          if r.status >= 400 or "/api/" in r.url else None)
    # Direct nutrition URL -> login redirect with next (51716742261:
    # landing page register form ate the generic login).
    pg.goto(BASE + "/en/user/login", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(2500); dump_dom(pg, "login-page")
    fill_any(pg, ["#id_username", "input[name=username]"], USER, "web-user")
    fill_any(pg, ["#id_password", "input[name=password]"], PASS, "web-pass")
    click_any(pg, ["#submit-id-submit", "input[type=submit]",
                   "button[type=submit]"], "web-submit")
    pg.wait_for_timeout(4000); dump_dom(pg, "post-login")
    pg.goto(BASE + "/en/nutrition/overview/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(8000)
    if plan_id:
        pg.goto(BASE + f"/en/nutrition/{plan_id}/view/",
                wait_until="networkidle", timeout=90000)
        pg.wait_for_timeout(8000); dump_dom(pg, "plan-view")
        print("HTML", pg.content()[:3000], flush=True)
    dump_dom(pg, "after-login")
    # Plan view renders (screenshot 51722696742): red FAB bottom-right
    # is log-ingredient. Click via MUI Fab selector, else coordinates.
    print("FABDOM", pg.evaluate("""() => {
      return [...document.querySelectorAll('div,span,svg,a')].map(e=>{
        const r=e.getBoundingClientRect();
        return {tag:e.tagName,
          cls:((e.className&&e.className.baseVal!==undefined)
               ?e.className.baseVal:(e.className||'')).slice(0,100),
          aria:e.getAttribute('aria-label'), title:e.getAttribute('title'),
          rect:[r.x,r.y,r.width,r.height]};})
        .filter(o=>o.rect[0]>1050 && o.rect[2]>20 && o.rect[2]<120
                    && o.rect[3]>20 && o.rect[3]<120); }"""), flush=True)
    pg.evaluate("window.scrollTo(0, document.body.scrollHeight)")
    pg.wait_for_timeout(1500); dump_dom(pg, "plan-scrolled")
    clicked = pg.evaluate("""() => {
      const info=[...document.querySelectorAll('button,[role=button],a')]
        .map(b=>{const r=b.getBoundingClientRect();
          return {t:b.textContent.trim().slice(0,30),cls:b.className.slice(0,60),
                  x:r.x,y:r.y,w:r.width,h:r.height};})
        .filter(o=>o.y>window.innerHeight-160 && o.w>0);
      console.log('BOTTOM-ELS '+JSON.stringify(info));
      const el=document.elementFromPoint(window.innerWidth-44,
                                       window.innerHeight-62);
      console.log('ATPOINT '+(el?el.outerHTML.slice(0,300):'none'));
      let n=el;
      while(n && n.tagName!=='BODY'){
        if(n.tagName==='BUTTON'||n.getAttribute('role')==='button'){
          n.click(); return 'clicked-'+n.tagName+'-'+n.className.slice(0,40);}
        n=n.parentElement;}
      if(el){el.click(); return 'clicked-el-'+el.tagName;}
      return 0; }""")
    print("fab clicked", clicked, flush=True)
    if not clicked:
        pg.mouse.click(1228, 848)
    pg.wait_for_timeout(3000); dump_dom(pg, "log-form")
    # ingredient search/typeahead
    filled = None
    for sel in ["input[placeholder*='ingredient' i]", "input[name*='ingredient' i]",
                "input[type='search']", "input[role='combobox']"]:
        try:
            pg.fill(sel, "Parity576", timeout=3000); filled = sel; break
        except Exception as e:
            print("ing fill miss", sel, str(e)[:120], flush=True)
    if filled:
        pg.wait_for_timeout(3000); dump_dom(pg, "ing-search")
        try_click(pg, [f"text={ING}", f"li:has-text('{ING}')",
                       "[role='option']:has-text('Parity576')"], "ing-pick")
        pg.wait_for_timeout(2000); dump_dom(pg, "ing-picked")
    # amount
    for sel in ["input[name*='amount' i]", "input[placeholder*='amount' i]",
                "input[name*='weight' i]"]:
        try:
            pg.fill(sel, "100", timeout=3000); print("amount filled", sel, flush=True); break
        except Exception as e:
            print("amount fill miss", sel, str(e)[:120], flush=True)
    # datetime: fixed goal if field exists
    dt_val = pg.evaluate("""() => {
      const els=[...document.querySelectorAll('input')];
      const dt=els.find(e=>['datetime-local','date','time'].includes(e.type)
        || /date|time/i.test(e.id+' '+e.name));
      return dt?{id:dt.id,name:dt.name,type:dt.type,value:dt.value}:null; }""")
    print("datetime field", dt_val, flush=True)
    if dt_val and dt_val["type"] == "datetime-local":
        pg.evaluate("""() => { const els=[...document.querySelectorAll('input')];
          const dt=els.find(e=>e.type=='datetime-local');
          dt.focus(); dt.value='2025-06-15T16:00';
          dt.dispatchEvent(new Event('input',{bubbles:true}));
          dt.dispatchEvent(new Event('change',{bubbles:true})); dt.blur(); }""")
        P._goal = ("2025-06-15", "16:00")
    elif dt_val and dt_val.get("value"):
        v = dt_val["value"]
        print("datetime default value", v, flush=True)
        if "T" in v:
            P._goal = (v.split("T")[0], v.split("T")[1][:5])
    print("web goal", P._goal, flush=True)
    dump_dom(pg, "before-save")
    try_click(pg, ["button:has-text('Save')", "button[type=submit]",
                   "input[type=submit]", "button:has-text('Log')"], "save")
    pg.wait_for_timeout(4000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
