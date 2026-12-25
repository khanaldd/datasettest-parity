#!/usr/bin/env python3
"""wger-790 website arm: same task on web - open seeded routine/day,
set session Start 09:00 / End 10:00 in SessionForm TimePickers, Submit.
Expect right={'session_times': 'actual'}. Explore dumps DOM/links."""
import os, sys, json
sys.path.insert(0, os.path.dirname(__file__))
from prove_wger790 import seed, get, BASE, ROUTINE
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright

before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1400, "height": 1000})
    pg.goto(BASE + "/en/user/login", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "landing")
    try:
        login_generic(pg, USER, PASS, "web-login")
    except Exception as e:
        print("login miss", e, flush=True)
    pg.wait_for_timeout(3000); dump_dom(pg, "after-login")
    links = pg.evaluate("""() => [...document.querySelectorAll('a')]
        .map(a=>({t:a.textContent.trim().slice(0,60), href:a.getAttribute('href')}))""")
    print("LINKS", json.dumps(links)[:4000], flush=True)
    if MODE != "explore":
        # open routine overview, then the seeded routine
        pg.goto(BASE + "/en/routine/overview", wait_until="networkidle", timeout=90000)
        pg.wait_for_timeout(3000); dump_dom(pg, "overview")
        try_click(pg, [f"text={ROUTINE}", f"a:has-text('{ROUTINE}')"], "routine")
        pg.wait_for_timeout(3000); dump_dom(pg, "routine")
        links = pg.evaluate("""() => [...document.querySelectorAll('a,button')]
            .map(a=>({t:a.textContent.trim().slice(0,60), href:a.getAttribute('href')}))""")
        print("ROUTINE LINKS", json.dumps(links)[:6000], flush=True)
        pg.wait_for_timeout(5000); dump_dom(pg, "routine-rendered")
        clickables = pg.evaluate("""() => [...document.querySelectorAll('button,a,[role=button]')]
            .map(e=>({t:e.textContent.trim().slice(0,40), aria:e.getAttribute('aria-label')||'',
                      title:e.title||'', href:e.getAttribute('href'),
                      x:Math.round(e.getBoundingClientRect().x), y:Math.round(e.getBoundingClientRect().y)}))
            .filter(e=>e.y>80 && e.y<700)""")
        print("CLICKABLES", json.dumps(clickables)[:5000], flush=True)
        # Day 1 header icon (add log/session) at right of the day bar
        out = pg.evaluate("""() => {
          const els=[...document.querySelectorAll('*')].filter(e=>e.textContent.trim()==='Day 1');
          if(!els.length) return 'no-day';
          let el=els[0];
          for(let i=0;i<6 && el;i++){
            const btns=[...el.querySelectorAll('button,a,[role=button]')];
            if(btns.length){ btns[btns.length-1].click(); return 'clicked-'+btns.length+'-level'+i; }
            el=el.parentElement;
          }
          return 'no-btn'; }""")
        print("day icon click", out, flush=True)
        if out in ("no-day", "no-btn"):
            pg.mouse.click(875, 225); print("day icon coord click", flush=True)
        pg.wait_for_timeout(3500); dump_dom(pg, "after-day-icon")
        # navigate toward day/session form
        for n, lab in enumerate(["Add session", "Session", "Log",
                                 "Add entry", "Today"]):
            if try_click(pg, [f"text={lab}", f"button:has-text('{lab}')",
                              f"a:has-text('{lab}')"], f"nav{n}-{lab}"):
                pg.wait_for_timeout(2500); dump_dom(pg, f"nav{n}")
                body = pg.evaluate("() => document.body.innerText")
                if "Start" in body and "End" in body and "Submit" in body:
                    break
        dump_dom(pg, "session-form")
        # fill Start/End MUI time pickers by label
        for lab, val in [("Start", "09:00 AM"), ("End", "10:00 AM")]:
            done = False
            for sel in [f"input[aria-label='{lab}']",
                        f"label:has-text('{lab}') + div input",
                        f"div:has(> label:has-text('{lab}')) input"]:
                try:
                    el = pg.locator(sel).first
                    el.click(timeout=3000)
                    pg.keyboard.press("Control+A")
                    pg.keyboard.type(val, delay=60)
                    pg.keyboard.press("Tab")
                    print("filled picker", lab, sel, flush=True)
                    done = True; break
                except Exception as e:
                    print("picker miss", lab, sel, str(e)[:140], flush=True)
            if not done:
                # JS: find input whose label text matches
                out = pg.evaluate("""([lab, val]) => {
                  const labs=[...document.querySelectorAll('label')];
                  const l=labs.find(x=>x.textContent.trim()===lab);
                  if(!l) return 'no-label';
                  const inp=l.parentElement.querySelector('input') ||
                            document.getElementById(l.htmlFor);
                  if(!inp) return 'no-input';
                  inp.focus(); document.execCommand('selectAll',false,null);
                  document.execCommand('insertText',false,val);
                  inp.dispatchEvent(new Event('input',{bubbles:true}));
                  inp.dispatchEvent(new Event('change',{bubbles:true}));
                  inp.blur(); return inp.value; }""", [lab, val])
                print("picker js", lab, out, flush=True)
            pg.wait_for_timeout(800); dump_dom(pg, f"filled-{lab}")
        dump_dom(pg, "before-save")
        click_any(pg, ["button:has-text('Submit')", "button[type=submit]",
                       "text=Submit"], "submit")
        pg.wait_for_timeout(4000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
