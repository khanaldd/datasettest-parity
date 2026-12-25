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

before = seed(fixed=True); BASE = P.BASE
print("website before", before, BASE, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    ctx = b.new_context(viewport={"width": 1280, "height": 900},
                        locale="de-DE", timezone_id="Europe/Berlin")
    pg = ctx.new_page()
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
        try_click(pg, ["button:has-text('Speichern')", "button:has-text('Save')",
                       "button[type=submit]"], "create-save")
        pg.wait_for_timeout(4000); dump_dom(pg, "after-create")
        inventory("after-create")
        print("after create api", get(), flush=True)
        # Open plan detail
        try_click(pg, [f"a:has-text('{DESC}')", f"text={DESC}"], "open-plan")
        pg.wait_for_timeout(3000); dump_dom(pg, "plan-detail")
        inventory("plan-detail")
        # Edit: button/menu Bearbeiten/Edit, else overflow icon buttons
        if not try_click(pg, ["button[aria-label='settings']",
                              "button:has-text('Bearbeiten')",
                              "a:has-text('Bearbeiten')",
                              "button:has-text('Edit')",
                              "a:has-text('Edit')"], "edit-plan"):
            inv = pg.evaluate("""() => [...document.querySelectorAll('button')]
              .map((e,i)=>{const r=e.getBoundingClientRect();return {i,
                aria:e.getAttribute('aria-label')||'',
                t:(e.textContent||'').trim().slice(0,40),
                x:Math.round(r.x),y:Math.round(r.y)}})
              .filter(b=>b.aria||b.t)""")
            print("EDIT BUTTON INVENTORY", inv, flush=True)
        pg.wait_for_timeout(3000); dump_dom(pg, "edit-form")
        inventory("edit-form")
        # Settings may open a menu; click Bearbeiten/Edit menu item, or retry
        for attempt in range(3):
            if pg.query_selector("#description"):
                break
            mi = pg.evaluate("""() => [...document.querySelectorAll(
              '[role=menuitem],li,button,a')]
              .map(e=>(e.textContent||'').trim().slice(0,60))
              .filter(x=>/bearbeiten|edit|löschen|delete|einstellung/i.test(x))""")
            print("EDIT MENU ITEMS", attempt, mi, flush=True)
            aria = pg.evaluate("""() => [...document.querySelectorAll('button,a')]
              .map(e=>({aria:e.getAttribute('aria-label')||'',
                t:(e.textContent||'').trim().slice(0,40),
                href:e.getAttribute('href')||''}))
              .filter(b=>b.aria||/bearbeiten|edit|plan/i.test(b.t))""")
            print("EDIT ARIA BUTTONS", attempt, aria, flush=True)
            if not try_click(pg, ["[role=menuitem]:has-text('Bearbeiten')",
                                  "li:has-text('Bearbeiten')",
                                  "button:has-text('Bearbeiten')",
                                  "[role=menuitem]:has-text('Edit')"],
                             "edit-menu-item"):
                pg.evaluate("""() => {const b=document.querySelector(
                  "button[aria-label='settings']"); if(b) b.click();}""")
                print("settings re-click via JS", flush=True)
            pg.wait_for_timeout(3000); inventory(f"edit-form-{attempt}")
        filled = False
        for sel in ["input[name=goalProtein]", "#goalProtein"]:
            try:
                pg.fill(sel, "160", timeout=3000)
                print("protein filled 160", sel, flush=True); filled = True
                break
            except Exception as e:
                print("protein fill miss", sel, str(e)[:150], flush=True)
        if not filled:
            try:
                pg.locator("input").filter(
                    has=pg.locator("xpath=..")).first.fill("160", timeout=1000)
            except Exception:
                pass
        inventory("before-edit-save")
        dump_dom(pg, "before-edit-save")
        try_click(pg, ["button:has-text('Speichern')", "button:has-text('Save')",
                       "button[type=submit]"], "edit-save")
        pg.wait_for_timeout(4000); dump_dom(pg, "after-edit-save")
    b.close()
after = get_wait(160, timeout=30) if MODE != "explore" else get()
write_result(before, after)
