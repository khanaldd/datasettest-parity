#!/usr/bin/env python3
"""invoiceninja-663 React web expense: same task as app (vendor, amount 75,
category, Mark paid ON + Cash, then OFF, save). Right: payment_type empty.
DOM dumped every step; comboboxes typed + option clicked."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_invoiceninja663 import seed, get, PORT
from common import PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright
WEB = f"http://127.0.0.1:{PORT}/"

def combo(pg, label_pat, value, tag):
    """React combobox: click input near label, type, click matching option."""
    dump_dom(pg, tag + "-pre")
    done = pg.evaluate("""([pat, val]) => {
      const re = new RegExp(pat, 'i');
      const labs = [...document.querySelectorAll('label,div,span')]
        .filter(e => re.test((e.textContent||'').trim()) &&
                     (e.textContent||'').trim().length < 40);
      for (const lab of labs) {
        let box = lab.parentElement;
        for (let i=0;i<4 && box;i++,box=box.parentElement) {
          const inp = box.querySelector('input:not([type=hidden]):not([type=checkbox])');
          if (inp) { inp.focus(); inp.click(); return true; }
        }
      }
      return false; }""", [label_pat, value])
    print("combo focus", tag, done, flush=True)
    pg.wait_for_timeout(800); dump_dom(pg, tag + "-open")
    try:
        pg.keyboard.type(value, delay=60)
    except Exception as e:
        print("combo type miss", tag, e, flush=True)
    pg.wait_for_timeout(1200); dump_dom(pg, tag + "-typed")
    if not try_click(pg, [f"text={value}", f"[role=option]:has-text('{value}')",
                          f"li:has-text('{value}')"], tag + "-option"):
        pg.keyboard.press("ArrowDown"); pg.keyboard.press("Enter")
    pg.wait_for_timeout(1000); dump_dom(pg, tag + "-picked")

def toggle_paid(pg, tag):
    dump_dom(pg, tag + "-pre")
    out = pg.evaluate("""() => {
      const els=[...document.querySelectorAll('button,[role=switch],input[type=checkbox],label,div,span')];
      const lab=els.find(e=>/^mark paid$/i.test((e.textContent||'').trim()));
      if(!lab) return 'no-label';
      let box=lab.parentElement;
      for(let i=0;i<5&&box;i++,box=box.parentElement){
        const sw=box.querySelector('[role=switch],input[type=checkbox],button');
        if(sw){ sw.click(); return 'clicked '+(sw.getAttribute('role')||sw.tagName); }
      }
      lab.click(); return 'clicked-label'; }""")
    print("toggle paid", tag, out, flush=True)
    pg.wait_for_timeout(1200); dump_dom(pg, tag + "-after")

before = seed(); print("website before", str(before)[:900], flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1400, "height": 1000})
    pg.goto(WEB, wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "landing")
    login_generic(pg, "parity@example.invalid", PASS, "web-login")
    pg.wait_for_timeout(3000); dump_dom(pg, "home")
    print("WEB GATE: React UI only (Flutter-web shares buggy code)", flush=True)
    pg.goto(WEB + "expenses", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "expenses")
    if not try_click(pg, ["button:has-text('New Expense')",
                          "a:has-text('New Expense')", "text=New Expense"], "new"):
        pg.goto(WEB + "expenses/create", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "form")
    combo(pg, "vendor", "Parity Vendor", "vendor")
    try:
        fill_by_label(pg, "amount", "75", "amount")
    except Exception as e:
        print("amount fill miss", e, flush=True)
        pg.evaluate("""() => { const els=[...document.querySelectorAll('input')];
          const el=els.find(e=>/amount/i.test(e.id+' '+e.name+' '+(e.placeholder||'')));
          if(el){el.focus();} }""")
        pg.keyboard.type("75")
    dump_dom(pg, "amount-done")
    combo(pg, "category", "Parity Category", "category")
    toggle_paid(pg, "paid-on")
    combo(pg, "payment type", "Cash", "paytype")
    toggle_paid(pg, "paid-off")
    dump_dom(pg, "before-save")
    click_any(pg, ["button:has-text('Save')", "button[type=submit]"], "save")
    pg.wait_for_timeout(5000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
