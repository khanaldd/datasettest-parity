#!/usr/bin/env python3
"""paperless-634 website kill-check/arm: same edit on web UI stores
Status=Paid option id. Paperless Angular UI uses ng-select controls."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_paperlessmobile634 import seed, get, BASE, TITLE, NEW_TITLE, _ids
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright

def ng_pick(pg, label, option, tag):
    """Click the ng-select in the form group labelled `label`, pick option."""
    out = pg.evaluate("""([label]) => {
      const groups = [...document.querySelectorAll('div,fieldset')];
      const g = groups.find(e => {
        const l = e.querySelector(':scope > label, :scope > .form-label, label');
        return l && l.textContent.trim().toLowerCase().startsWith(label.toLowerCase())
               && e.querySelector('ng-select');
      });
      const sel = g ? g.querySelector('ng-select') : null;
      if (!sel) return null;
      sel.scrollIntoView({block:'center'});
      const ctrl = sel.querySelector('.ng-select-container') || sel;
      ctrl.click();
      return {label, text: sel.textContent.trim().slice(0,120)};
    }""", [label])
    print("ng_pick open", tag, out, flush=True)
    pg.wait_for_timeout(1200); dump_dom(pg, tag + "-open")
    # Type to filter if an input exists, then click exact option.
    try:
        inp = pg.locator(".ng-dropdown-panel input, ng-select input").first
        if inp.count():
            inp.fill(option); pg.wait_for_timeout(800)
    except Exception as e:
        print("ng filter miss", tag, e, flush=True)
    dump_dom(pg, tag + "-options")
    clicked = pg.evaluate("""([option]) => {
      const opts = [...document.querySelectorAll('.ng-option')];
      const o = opts.find(e => e.textContent.trim() === option)
             || opts.find(e => e.textContent.trim().startsWith(option));
      if (!o) return {opts: opts.map(e => e.textContent.trim()).slice(0,20)};
      o.click(); return {clicked: o.textContent.trim()};
    }""", [option])
    print("ng_pick choose", tag, clicked, flush=True)
    pg.wait_for_timeout(1000); dump_dom(pg, tag + "-picked")
    return clicked

before = seed(); print("website before", before, "ids", _ids, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 1000})
    pg.goto(BASE + "/login", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); login_generic(pg, USER, PASS, "web-login")
    pg.goto(BASE + f"/documents/{_ids['doc']}", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(4000); dump_dom(pg, "doc")
    if MODE != "explore":
        try_click(pg, ["button:has-text('Edit')", "a:has-text('Edit')"], "edit")
        pg.wait_for_timeout(2000); dump_dom(pg, "form")
        try:
            fill_by_label(pg, "title", NEW_TITLE, "title")
        except Exception as e:
            print("title fill miss", e, flush=True)
        pg.wait_for_timeout(800)
        ng_pick(pg, "Correspondent", "Harbour Cranes Ltd", "correspondent")
        ng_pick(pg, "Document type", "Invoice", "type")
        ng_pick(pg, "Status", "Paid", "status")
        dump_dom(pg, "before-save")
        click_any(pg, ["button:has-text('Save')", "button[type=submit]"], "save")
        pg.wait_for_timeout(5000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
