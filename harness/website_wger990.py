#!/usr/bin/env python3
"""wger-990 website arm. Same task: add workout log entry for the
seeded exercise, weight 40 reps 8, RiR left empty -> rir null,
log_count 2. 51738390036: generic login on marketing landing
(/en/software/features) never logged in, no log created."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_wger990 import seed, get, BASE, auth_client
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright

before = seed(); print("website before", str(before)[:800], flush=True)
c = auth_client()
code, out = c.json("GET", "/api/v2/routine/?limit=50")
rid = next((r["id"] for r in out.get("results", [])
            if r.get("name") == "Parity Routine 990"), None)
print("routine id", rid, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/en/user/login", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(2500); dump_dom(pg, "login")
    print("login body", pg.inner_text("body")[:1200], flush=True)
    filled = pg.evaluate("""([u, pw]) => {
      const ins=[...document.querySelectorAll('input')].filter(e=>e.offsetWidth||e.offsetHeight);
      const user=ins.find(e=>/user|email/i.test(e.name+' '+e.id+' '+e.type)) || ins[0];
      const pass=ins.find(e=>e.type==='password');
      const set=(el,v)=>{ if(!el) return false; el.focus();
        document.execCommand('selectAll',false,null);
        document.execCommand('insertText',false,v);
        el.dispatchEvent(new Event('input',{bubbles:true}));
        el.dispatchEvent(new Event('change',{bubbles:true})); return el.value.length; };
      return {user:set(user,u), pass:set(pass,pw),
              inputs:ins.map(e=>e.name+'/'+e.id+'/'+e.type)}; }""", [USER, PASS])
    print("login filled", filled, flush=True)
    dump_dom(pg, "login-filled")
    if not try_click(pg, ["button[type=submit]", "input[type=submit]",
                          "button:has-text('Log in')", "button:has-text('Login')"],
                     "login-submit"):
        pg.keyboard.press("Enter")
    pg.wait_for_timeout(4000); dump_dom(pg, "after-login")
    print("after login url", pg.url, pg.inner_text("body")[:1500], flush=True)
    if MODE != "explore":
        # Routine detail (React): try known routes, dump links each.
        for path in [f"/routine/{rid}/view", f"/en/routine/{rid}/view",
                     "/routine/overview", "/en/routine/overview"]:
            pg.goto(BASE + path, wait_until="networkidle", timeout=90000)
            pg.wait_for_timeout(3000)
            dump_dom(pg, "routine-" + path.strip("/").replace("/", "-"))
            print("route", path, pg.url, pg.inner_text("body")[:1200], flush=True)
            if "Parity Routine 990" in pg.inner_text("body"):
                break
        print("links", pg.evaluate(
            "() => [...document.querySelectorAll('a')].map(a=>a.textContent.trim()+' -> '+a.getAttribute('href')).slice(0,60)"),
            flush=True)
        try_click(pg, ["text=Parity Routine 990"], "routine-open")
        pg.wait_for_timeout(3000); dump_dom(pg, "routine-open")
        print("routine body", pg.inner_text("body")[:2500], flush=True)
        print("links2", pg.evaluate(
            "() => [...document.querySelectorAll('a,button')].map(a=>a.textContent.trim()+' -> '+(a.getAttribute('href')||'')).slice(0,80)"),
            flush=True)
        # Add log entry affordances in routine/day view.
        if not try_click(pg, ["text=Add log", "text=Log", "[aria-label*='log' i]",
                              "text=Add entry", "text=Workout log"], "add-log"):
            print("no add-log affordance (see routine-open dump)", flush=True)
        pg.wait_for_timeout(2500); dump_dom(pg, "log-form")
        print("log form body", pg.inner_text("body")[:2500], flush=True)
        print("inputs", pg.evaluate(
            "() => [...document.querySelectorAll('input,select')].map(e=>e.name+'/'+e.id+'/'+e.type+'='+e.value)"),
            flush=True)
        dump_dom(pg, "before-save")
        # 51742989862: Add training log form rendered (Repetitions/
        # Weight/RiR MUI fields) but input query returned []. Fill
        # by label, leave RiR empty, SUBMIT.
        pg.wait_for_timeout(2000)
        for lab, val in [("Repetitions", "8"), ("Weight", "40")]:
            try:
                pg.get_by_label(lab, exact=False).first.fill(val, timeout=5000)
                print("filled", lab, val, flush=True)
            except Exception as e:
                print("label fill miss", lab, str(e)[:200], flush=True)
                # coordinate fallback from screenshot (1280x900)
                x = 200 if lab == "Repetitions" else 440
                pg.mouse.click(x, 740); pg.keyboard.type(val)
        pg.wait_for_timeout(1000); dump_dom(pg, "before-save2")
        try:
            pg.get_by_role("button", name="SUBMIT").last.click(timeout=5000)
            print("submitted via role", flush=True)
        except Exception as e:
            print("submit miss", str(e)[:200], flush=True)
            try_click(pg, ["button:has-text('SUBMIT')", "text=SUBMIT"], "save")
        pg.wait_for_timeout(5000); dump_dom(pg, "after-save")
        print("after save url", pg.url, pg.inner_text("body")[:1200], flush=True)
    b.close()
after = get(); write_result(before, after)
