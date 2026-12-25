#!/usr/bin/env python3
"""wger-1197 website arm (kill-check first): de-DE browser, create plan
Parity1197 goals 2000/150/250/70, edit protein to 160, save.
Expect right goals via API. Explore DOM dumps at every stage."""
import os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
import prove_wger1197 as P
from prove_wger1197 import seed, get, get_wait, DESC
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright

before = seed(fixed=False)  # TEMP alpha2 web edit probe
BASE = P.BASE
print("website before", before, BASE, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    ctx = b.new_context(viewport={"width": 1280, "height": 900},
                        locale="de-DE", timezone_id="Europe/Berlin")
    pg = ctx.new_page()
    pg.on("console", lambda m: print("BROWSER CONSOLE", m.type,
                                     m.text[:500], flush=True))
    pg.on("pageerror", lambda e: print("PAGE ERROR", str(e)[:500],
                                       flush=True))
    pg.on("requestfailed", lambda r: print("REQ FAILED", r.method, r.url,
                                            r.failure, flush=True))
    pg.on("response", lambda r: print("RESP", r.status, r.url, flush=True)
          if r.status >= 400 else None)
    pg.goto(BASE + "/de/nutrition/overview/",
            wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "landing")
    # Login page (redirect): id_username/id_password/submit-id-submit
    try:
        fill_any(pg, ["#id_login", "input[name=login]", "#id_username", "input[name=username]"], USER, "web-user")
        fill_any(pg, ["#id_password", "input[name=password]"], PASS, "web-pass")
        click_any(pg, ["#submit-id-submit", "button:has-text('Anmelden')",
                       "input[type=submit]", "button[type=submit]"],
                      "web-login-submit")
        pg.wait_for_timeout(4000); dump_dom(pg, "web-login-after")
    except Exception as e:
        print("login miss", e, flush=True); dump_dom(pg, "login-miss")
    if MODE != "explore":
        # Nutrition section
        try_click(pg, ["a:has-text('Ernährung')", "a:has-text('Nutrition')",
                       "text=Ernährung", "text=Nutrition"], "nutrition")
        pg.wait_for_timeout(3000); dump_dom(pg, "nutrition")
        # Add plan: React overview FAB / speed-dial (unlabeled buttons)
        inv = pg.evaluate("""() => [...document.querySelectorAll('button,a')]
          .map((e,i)=>{const r=e.getBoundingClientRect();return {i,
            t:(e.textContent||'').trim().slice(0,60),
            aria:e.getAttribute('aria-label')||'', title:e.title||'',
            cls:(e.className||'').toString().slice(0,80),
            x:Math.round(r.x),y:Math.round(r.y),
            w:Math.round(r.width),h:Math.round(r.height)}})
          .filter(b=>b.w>0&&b.h>0)""")
        print("BUTTON INVENTORY", inv, flush=True)
        fab = pg.evaluate("""() => {
          const els=[...document.querySelectorAll('button')].filter(e=>{
            const r=e.getBoundingClientRect();
            return r.width>=40&&r.height>=40&&r.x>900&&r.y>500;});
          if(!els.length) return null;
          els.sort((a,b)=>b.getBoundingClientRect().y-a.getBoundingClientRect().y);
          const e=els[0], r=e.getBoundingClientRect();
          e.click(); return {aria:e.getAttribute('aria-label'),
            cls:(e.className||'').toString().slice(0,80),
            x:Math.round(r.x),y:Math.round(r.y)};}""")
        print("FAB click", fab, flush=True)
        pg.wait_for_timeout(2500); dump_dom(pg, "fab-open")
        try_click(pg, ["a:has-text('Neuer Ernährungsplan')",
                       "button:has-text('Neuer Ernährungsplan')",
                       "a:has-text('New nutritional plan')",
                       "button:has-text('New nutritional plan')",
                       "a:has-text('Ernährungsplan hinzufügen')",
                       "a:has-text('Add')", "button:has-text('Add')",
                       "a:has-text('Hinzufügen')"], "add-plan")
        pg.wait_for_timeout(3000); dump_dom(pg, "plan-form")
        def inventory(tag):
            inv = pg.evaluate("""() => ({
              inputs: [...document.querySelectorAll('input,textarea,select,[role=combobox]')]
                .map(e=>({id:e.id,name:e.name,type:e.type||e.tagName,
                  role:e.getAttribute('role')||'',
                  label:(e.labels&&e.labels[0]?e.labels[0].textContent.trim():''),
                  aria:e.getAttribute('aria-label')||'',
                  val:(e.value||'').slice(0,40)})),
              buttons: [...document.querySelectorAll('button')]
                .map(e=>(e.textContent||'').trim().slice(0,50))
                .filter(x=>x).slice(-30),
              body: document.body.innerText.slice(-1600)})""")
            print("INVENTORY", tag, inv, flush=True)
            return inv
        inventory("plan-form")
        # Description (real fill so React state updates)
        try:
            pg.fill("#description", DESC, timeout=5000)
            print("filled description", flush=True)
        except Exception as e:
            print("description fill miss", e, flush=True)
        try:
            pg.click("text=Nur Kalorien verfolgen", timeout=5000)
            pg.wait_for_timeout(1000); print("onlyLogging toggled", flush=True)
        except Exception as e:
            print("onlyLogging toggle miss", str(e)[:200], flush=True)
        # Goals switch reveals macro goal fields
        try:
            pg.click("text=Ziele zu diesem Plan hinzufügen", timeout=5000)
            pg.wait_for_timeout(1500); inventory("goals-on")
        except Exception as e:
            print("goals switch miss", str(e)[:200], flush=True)
            inventory("goals-switch-miss")
        for sel, val in [("#goalEnergy", "2000"), ("#goal_energy", "2000"),
                         ("input[name=goalEnergy]", "2000")]:
            try:
                pg.fill(sel, val, timeout=2000); print("filled", sel, flush=True)
                break
            except Exception:
                pass
        # Fill remaining goal inputs by label text via Playwright labels
        for pat, val in [(r"Energie|Energy", "2000"),
                         (r"Eiwei|Protein", "150"),
                         (r"Kohlenhydrat|Carbohydrate", "250"),
                         (r"Fett|Fat", "70")]:
            try:
                pg.get_by_label(re.compile(pat), exact=False).first.fill(val, timeout=3000)
                print("label filled", pat, val, flush=True)
            except Exception as e:
                print("label fill miss", pat, str(e)[:200], flush=True)
        inventory("before-create-save")
        dump_dom(pg, "before-create-save")
        try_click(pg, ["button:has-text('Abschicken')", "button:has-text('Speichern')",
                       "button:has-text('Save')", "button[type=submit]"], "create-save")
        pg.wait_for_timeout(4000); dump_dom(pg, "after-create")
        inventory("after-create")
        print("after create api", get(), flush=True)
        # Overview card actions probe (hover reveals edit/settings?)
        inventory("overview-after-create")
        try:
            pg.hover(f"text={DESC}", timeout=5000)
            pg.wait_for_timeout(2000); inventory("overview-hover")
            print("OVERVIEW BUTTONS", pg.evaluate("""() =>
              [...document.querySelectorAll('button,a')]
              .map(e=>(e.getAttribute('aria-label')||'')+'|'+
                (e.textContent||'').trim().slice(0,50)+'|'+
                (e.getAttribute('href')||''))
              .filter(x=>x.length>2)"""), flush=True)
        except Exception as e:
            print("overview hover miss", str(e)[:200], flush=True)
        # Open plan detail
        try_click(pg, [f"a:has-text('{DESC}')", f"text={DESC}"], "open-plan")
        pg.wait_for_timeout(3000); dump_dom(pg, "plan-detail")
        inventory("plan-detail")
        # Edit twice: protein 150->160 save, then 160->170 save
        for round_no, val in [(1, "160"), (2, "170")]:
            pg.reload(wait_until="networkidle", timeout=90000)
            pg.wait_for_timeout(5000)
            print("detail reloaded", round_no, pg.url, flush=True)
            try:
                box = pg.locator(
                    "button[aria-label='settings']").first.bounding_box()
                print("settings box", box, flush=True)
                pg.mouse.click(box["x"] + box["width"] / 2,
                               box["y"] + box["height"] / 2)
                print("settings mouse clicked", round_no, flush=True)
            except Exception as e:
                print("settings mouse miss", str(e)[:200], flush=True)
            except Exception as e:
                print("settings click miss", round_no, str(e)[:200],
                      flush=True)
                try_click(pg, ["button:has-text('Bearbeiten')",
                               "a:has-text('Bearbeiten')"], "edit-plan")
            pg.wait_for_timeout(3000)
            if not pg.query_selector("input[name=goalProtein]"):
                for how in ["focus-enter", "js-click", "locator-force"]:
                    try:
                        loc = pg.locator(
                            "button[aria-label='settings']").first
                        if how == "focus-enter":
                            loc.focus(); pg.keyboard.press("Enter")
                        elif how == "js-click":
                            pg.evaluate("""() => document.querySelector(
                              "button[aria-label='settings']").click()""")
                        else:
                            loc.click(force=True, timeout=5000)
                    except Exception as e:
                        print("settings retry miss", how, str(e)[:200],
                              flush=True)
                    pg.wait_for_timeout(4000)
                    print("settings retry", how, "protein input",
                          bool(pg.query_selector(
                              "input[name=goalProtein]")), flush=True)
                    if pg.query_selector("input[name=goalProtein]"):
                        break
            if not pg.query_selector("input[name=goalProtein]"):
                for sel in [f"h1:has-text('{DESC}')", f"text={DESC}",
                            "text=Ziele", "text=Eiweiß —"]:
                    try:
                        pg.click(sel, timeout=3000)
                        print("detail text clicked", sel, flush=True)
                    except Exception as e:
                        print("detail text miss", sel, str(e)[:150],
                              flush=True)
                    pg.wait_for_timeout(2500)
                    print("after text click protein input",
                          bool(pg.query_selector(
                              "input[name=goalProtein]")), flush=True)
                    if pg.query_selector("input[name=goalProtein]"):
                        break
            print("DIALOGS", pg.evaluate("""() =>
                [...document.querySelectorAll('[role=dialog]')]
                .map(d=>({cls:d.className.slice(0,80),
                  text:d.innerText.slice(0,500)}))"""), flush=True)
            print("SETTINGS BOX", pg.evaluate("""() => {
              const b=document.querySelector(
                "button[aria-label='settings']");
              if(!b) return null; const r=b.getBoundingClientRect();
              return {x:r.x,y:r.y,w:r.width,h:r.height,
                html:b.outerHTML.slice(0,300)};}"""), flush=True)
            print("ELEMENT AT SETTINGS", pg.evaluate("""() => {
              const b=document.querySelector(
                "button[aria-label='settings']");
              if(!b) return null; const r=b.getBoundingClientRect();
              const el=document.elementFromPoint(r.x+r.width/2,
                                                 r.y+r.height/2);
              return {disabled:b.disabled, cls:b.className.slice(0,120),
                at:el?el.tagName+'.'+(el.className||'').toString()
                  .slice(0,120):null};}"""), flush=True)
            print("MENU PROBE", pg.evaluate("""() => ({
              menus: [...document.querySelectorAll(
                '[role=menu],[role=menuitem],.MuiMenu-root,.MuiPopover-root')]
                .map(e=>e.innerText.slice(0,400)),
              buttons: [...document.querySelectorAll('button')]
                .map(e=>(e.getAttribute('aria-label')||'')+'|'+
                  (e.textContent||'').trim().slice(0,40))
                .filter(x=>!/Englisch|Spanisch|Franz|Deutsch \/|Bulgar|Katalan|Tschech|Griech|Italien|Korean|Mazedon|Niederl|Norweg|Polnisch|Portug|Rumän|Russisch|Slowak|Slowen|Serbisch|Schwed|Tamil|Thai|Türkisch|Ukrain|Chinese|Traditionell|Übersetze/.test(x))})"""),
                flush=True)
            inventory(f"edit-form-r{round_no}")
            if not pg.query_selector("input[name=goalProtein]"):
                # Direct edit-page navigation (settings click is a no-op
                # in headless runs; probe edit routes from detail URL)
                cur = pg.url
                for cand in [cur.replace("/view/", "/edit/"),
                             cur.rstrip("/") + "/edit/",
                             cur.replace("/view/", "/")]:
                    if cand == cur:
                        continue
                    try:
                        resp = pg.goto(cand, wait_until="networkidle",
                                       timeout=60000)
                        pg.wait_for_timeout(3000)
                        print("EDIT URL PROBE", cand,
                              resp.status if resp else None, pg.url,
                              bool(pg.query_selector(
                                  "input[name=goalProtein]")), flush=True)
                        inventory("edit-url-probe")
                        if pg.query_selector("input[name=goalProtein]"):
                            break
                    except Exception as e:
                        print("edit url probe miss", cand, str(e)[:200],
                              flush=True)
            if not pg.query_selector("input[name=goalProtein]"):
                # FAB speed-dial may carry edit actions
                try:
                    pg.locator("button[aria-label='add']").first.click(
                        timeout=5000)
                    print("fab add clicked", round_no, flush=True)
                except Exception as e:
                    print("fab add miss", str(e)[:200], flush=True)
                pg.wait_for_timeout(2500)
                print("FAB MENU", pg.evaluate("""() =>
                  [...document.querySelectorAll('button,a,[role=menuitem]')]
                  .map(e=>(e.getAttribute('aria-label')||'')+'|'+
                    (e.textContent||'').trim().slice(0,50))
                  .filter(x=>x.length>1)"""), flush=True)
                try_click(pg, ["button:has-text('Bearbeiten')",
                               "[role=menuitem]:has-text('Bearbeiten')",
                               "a:has-text('Bearbeiten')"], "fab-edit")
                pg.wait_for_timeout(3000)
            filled = False
            for sel in ["input[name=goalProtein]", "#goalProtein"]:
                try:
                    pg.fill(sel, val, timeout=3000)
                    print("protein filled", val, sel, flush=True)
                    filled = True; break
                except Exception as e:
                    print("protein fill miss", sel, str(e)[:150], flush=True)
            if not filled:
                aria = pg.evaluate("""() => [...document.querySelectorAll(
                  'button,a')].map(e=>({aria:e.getAttribute('aria-label')||'',
                    t:(e.textContent||'').trim().slice(0,40)}))
                  .filter(b=>b.aria||b.t)""")
                print("EDIT ARIA BUTTONS", round_no, aria, flush=True)
            inventory(f"before-edit-save-r{round_no}")
            try_click(pg, ["button:has-text('Abschicken')",
                           "button:has-text('Speichern')",
                           "button:has-text('Save')",
                           "button[type=submit]"], f"edit-save-r{round_no}")
            pg.wait_for_timeout(4000)
            dump_dom(pg, f"after-edit-save-r{round_no}")
            print("after edit api", round_no, get(), flush=True)
    b.close()
after = get_wait(170, timeout=30) if MODE != "explore" else get()
write_result(before, after)
