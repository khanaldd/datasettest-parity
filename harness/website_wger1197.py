#!/usr/bin/env python3
"""wger-1197 website arm (kill-check first): de-DE browser, create plan
Parity1197 goals 2000/150/250/70, edit protein to 160, save.
Expect right goals via API. Explore DOM dumps at every stage."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_wger1197 import seed, get, get_wait, BASE, DESC
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright

before = seed(); print("website before", before, flush=True)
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
        fill_any(pg, ["#id_username", "input[name=username]"], USER, "web-user")
        fill_any(pg, ["#id_password", "input[name=password]"], PASS, "web-pass")
        click_any(pg, ["#submit-id-submit", "input[type=submit]",
                       "button[type=submit]"], "web-login-submit")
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
        # Goal type Basic if a select offers it
        try:
            print("goal type select",
                  select_by_option(pg, "Normal|Basic", "goal-type"), flush=True)
            pg.wait_for_timeout(1500); dump_dom(pg, "plan-form-basic")
        except Exception as e:
            print("goal type select miss", e, flush=True)
        for pat, val in [("description|beschreibung", DESC),
                         ("goal_energy|energie", "2000"),
                         ("goal_protein|eiweiß|protein", "150"),
                         ("goal_carbohydrates|kohlenhydrat|carbohydrate", "250"),
                         ("goal_fat|fett|fat", "70")]:
            try:
                fill_by_label(pg, pat, val, pat)
            except Exception as e:
                print("fill miss", pat, e, flush=True)
        dump_dom(pg, "before-create-save")
        try_click(pg, ["button:has-text('Speichern')", "button:has-text('Save')",
                       "button[type=submit]", "input[type=submit]"],
                  "create-save")
        pg.wait_for_timeout(4000); dump_dom(pg, "after-create")
        print("after create api", get(), flush=True)
        # Open plan / edit
        try_click(pg, [f"a:has-text('{DESC}')", f"text={DESC}"], "open-plan")
        pg.wait_for_timeout(3000); dump_dom(pg, "plan-detail")
        try_click(pg, ["a:has-text('Bearbeiten')", "button:has-text('Bearbeiten')",
                       "a:has-text('Edit')", "button:has-text('Edit')"],
                  "edit-plan")
        pg.wait_for_timeout(3000); dump_dom(pg, "edit-form")
        try:
            fill_by_label(pg, "goal_protein|eiweiß|protein", "160", "protein")
        except Exception as e:
            print("protein fill miss", e, flush=True)
        dump_dom(pg, "before-edit-save")
        try_click(pg, ["button:has-text('Speichern')", "button:has-text('Save')",
                       "button[type=submit]", "input[type=submit]"],
                  "edit-save")
        pg.wait_for_timeout(4000); dump_dom(pg, "after-edit-save")
    b.close()
after = get_wait(160, timeout=30) if MODE != "explore" else get()
write_result(before, after)
