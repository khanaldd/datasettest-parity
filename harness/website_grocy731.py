#!/usr/bin/env python3
"""grocy-731 website arm (LOCAL PREP ONLY): Grocy web shopping list Weekend,
add new product Parity Oats 731 amount 2. Expect Weekend. Explore: DOM only."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_grocy731 import seed, get, BASE
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright

before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/login", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(2500); dump_dom(pg, "web-login-0")
    fill_any(pg, ["input[name=username]"], "admin", "web-login-user")
    fill_any(pg, ["input[name=password]"], "admin", "web-login-pass")
    click_any(pg, ["#login-button", "button:has-text('OK')"], "web-login-submit")
    pg.wait_for_timeout(3500); dump_dom(pg, "web-login-after")
    pg.goto(BASE + "/shoppinglist", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "shoppinglist")
    if MODE != "explore":
        select_by_option(pg, "Weekend", "list-select")
        try_click(pg, ["text=Weekend"], "weekend-tab")
        pg.wait_for_timeout(1500); dump_dom(pg, "weekend")
        try_click(pg, ["button:has-text('Add')", "a:has-text('Add')",
                       "[aria-label*='add' i]"], "add")
        pg.wait_for_timeout(2000); dump_dom(pg, "add-form")
        # Grocy modal is an iframe (51464959303: page inputs only)
        fr = pg
        for f in pg.frames:
            try:
                n = f.evaluate("() => document.querySelectorAll('input').length")
                print("frame", f.url, "inputs", n, flush=True)
                if "shoppinglist" in f.url and f != pg.main_frame:
                    fr = f
            except Exception as e:
                print("frame probe miss", e, flush=True)
        out = fr.evaluate("""() => {
          const vis = e => e.offsetParent !== null;
          const ins = [...document.querySelectorAll('input,textarea,select')]
            .filter(vis);
          return ins.map(e => ({id:e.id, name:e.name, type:e.type,
            cls:(e.className||'').slice(0,60), val:e.value}));
        }""")
        print("modal inputs", out, flush=True)
        # Product autocomplete + amount by known grocy ids, JS fallback
        filled = fr.evaluate("""() => {
          const set = (el, v) => { if (!el) return false;
            el.focus(); el.value = v;
            el.dispatchEvent(new Event('input',{bubbles:true}));
            el.dispatchEvent(new Event('change',{bubbles:true}));
            el.dispatchEvent(new KeyboardEvent('keyup',{bubbles:true}));
            return true; };
          const prod = document.querySelector('#product_id_text_input')
            || document.querySelector('input[name=product_id]')
            || [...document.querySelectorAll('.modal input[type=text]')]
                 .find(e => e.offsetParent !== null);
          const amt = document.querySelector('#display_amount')
            || document.querySelector('input[name=amount]');
          return {prod: set(prod, 'Parity Oats 731'),
                  prodId: prod && prod.id, amt: set(amt, '2'),
                  amtId: amt && amt.id};
        }""")
        print("modal filled", filled, flush=True)
        pg.wait_for_timeout(2500); dump_dom(pg, "product-typed")
        # autocomplete / create-new-product suggestion if shown
        try_click(pg, ["text=Create new product", "text=/create.*Parity Oats/i",
                       ".autocomplete-suggestion"], "create-suggestion")
        pg.wait_for_timeout(2000); dump_dom(pg, "after-suggestion")
        dump_dom(pg, "before-save")
        saved = fr.evaluate("""() => {
          const btns = [...document.querySelectorAll('button')]
            .filter(e => e.offsetParent !== null);
          const info = btns.map(e => ({t:e.textContent.trim(), id:e.id}));
          const save = btns.find(e => /save/i.test(e.textContent)
            || /save/i.test(e.id));
          if (save) { save.scrollIntoView(); save.click(); }
          return {info, clicked: !!save};
        }""")
        print("save click", saved, flush=True)
        pg.wait_for_timeout(2500); dump_dom(pg, "after-save")
        # 51466257248: unknown-input dialog in frame: Add as new product
        out = fr.evaluate("""() => {
          const btns = [...document.querySelectorAll('button')]
            .filter(e => e.offsetParent !== null);
          const b = btns.find(e => e.textContent.includes('Add as new product')
            && !e.textContent.includes('prefill'));
          if (b) b.click();
          return {clicked: !!b,
                  info: btns.map(e => e.textContent.trim())};
        }""")
        print("add-new-product click", out, flush=True)
        pg.wait_for_timeout(3000); dump_dom(pg, "product-form")
        # product form may be a new frame; select Pantry/Piece + save
        # in every frame that offers them, then save the item again.
        for f in pg.frames:
            try:
                print("frame2", f.url, flush=True)
                for pat in ("Pantry", "Piece"):
                    out = f.evaluate("""(pat) => {
                      for (const sel of document.querySelectorAll('select')) {
                        const i = [...sel.options].findIndex(
                          o => o.text.trim() === pat);
                        if (i >= 0) { sel.selectedIndex = i;
                          sel.dispatchEvent(new Event('change',{bubbles:true}));
                          return {id: sel.id, chosen: pat}; }
                      }
                      return {chosen: null};
                    }""", pat)
                    print("frame select", f.url, pat, out, flush=True)
            except Exception as e:
                print("frame2 miss", e, flush=True)
        dump_dom(pg, "before-save2")
        for f in pg.frames:
            try:
                out = f.evaluate("""() => {
                  const btns = [...document.querySelectorAll('button')]
                    .filter(e => e.offsetParent !== null);
                  const save = btns.find(e => /save/i.test(e.textContent)
                    || /save/i.test(e.id));
                  if (save) { save.scrollIntoView(); save.click(); }
                  return {clicked: !!save,
                          info: btns.map(e => e.textContent.trim())};
                }""")
                print("save2 click", f.url, out, flush=True)
            except Exception as e:
                print("save2 miss", e, flush=True)
        pg.wait_for_timeout(3500); dump_dom(pg, "after-save2")
        # back on item form: save shopping list item
        try:
            out = fr.evaluate("""() => {
              const amt = document.querySelector('#display_amount');
              if (amt) { amt.focus(); amt.value = '2';
                amt.dispatchEvent(new Event('input',{bubbles:true}));
                amt.dispatchEvent(new Event('change',{bubbles:true})); }
              const b = document.querySelector('#save-shoppinglist-button');
              if (b) { b.scrollIntoView(); b.click(); }
              return {clicked: !!b};
            }""")
            print("item save click", out, flush=True)
        except Exception as e:
            print("item save miss", e, flush=True)
        pg.wait_for_timeout(3500); dump_dom(pg, "after-save3")
    b.close()
after = get(); write_result(before, after)
