#!/usr/bin/env python3
"""woocommerce-12138 website kill-check: WP Admin create order, $16
tax-inclusive product x2, expect total 32.00. Also runs REST probe variants
(diagnostic server math) before resetting for the admin arm."""
import os, sys, json
sys.path.insert(0, os.path.dirname(__file__))
from woocommerce_common import seed, get, probe, BASE, USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright

seed()
print("PROBE RESULTS", json.dumps(probe()), flush=True)
before = seed()  # reset probe orders away
print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1400, "height": 1000})
    pg.goto(BASE + "/wp-login.php", wait_until="networkidle", timeout=90000)
    pg.fill("#user_login", USER); pg.fill("#user_pass", PASS)
    pg.click("#wp-submit"); pg.wait_for_timeout(4000); dump_dom(pg, "admin-home")
    pg.goto(BASE + "/wp-admin/admin.php?page=wc-orders&action=new",
            wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "order-new")
    # Add item(s)
    try_click(pg, ["button.add-line-item", "text=Add item(s)", "text=Add item"], "add-item")
    pg.wait_for_timeout(1500); dump_dom(pg, "add-item-dialog")
    try_click(pg, ["button.add-order-item", "text=Add product(s)", "text=Add product"], "add-product")
    pg.wait_for_timeout(1500); dump_dom(pg, "product-picker")
    # select2 search in backbone modal (coordinate fallback from screenshot)
    pg.mouse.click(575, 520); pg.wait_for_timeout(800)
    pg.keyboard.type("Parity Tax Product"); pg.wait_for_timeout(3000)
    dump_dom(pg, "search-results")
    if not try_click(pg, [".select2-results__option:has-text('Parity Tax Product')",
                   "li:has-text('Parity Tax Product')"], "pick-product"):
        pg.keyboard.press("ArrowDown"); pg.keyboard.press("Enter"); pg.wait_for_timeout(1000)
    dump_dom(pg, "picked")
    # modal quantity = 2 (same product twice)
    q = pg.query_selector(".wc-backbone-modal input[type=number], .wc-backbone-modal .quantity input")
    print("modal qty", q, flush=True)
    if q: q.click(); q.fill("2")
    try_click(pg, ["#btn-ok", ".wc-backbone-modal button.button-primary", "button:has-text('Add')"], "confirm-add")
    pg.wait_for_timeout(3000); dump_dom(pg, "item-added")
    dump_dom(pg, "qty2")

    # Billing address US:CA so tax applies (admin guest has no location)
    pg.evaluate("""() => { const a=[...document.querySelectorAll('a.edit_address')]; if(a[0]) a[0].click(); }""")
    pg.wait_for_timeout(1500); dump_dom(pg, "billing-edit")
    pg.evaluate("""() => {
      const set=(id,v)=>{const e=document.getElementById(id); if(e){e.value=v;
        e.dispatchEvent(new Event('change',{bubbles:true}));}};
      set('_billing_first_name','Parity'); set('_billing_last_name','Customer');
      set('_billing_address_1','1 Parity Way'); set('_billing_city','Parity City');
      set('_billing_postcode','90001'); set('_billing_country','US');
      const st=document.getElementById('_billing_state');
      if(st){ if(st.tagName=='SELECT'){st.value='CA';} else {st.value='CA';}
        st.dispatchEvent(new Event('change',{bubbles:true})); }
    }""")
    pg.wait_for_timeout(1000); dump_dom(pg, "billing-filled")

    try_click(pg, ["button.calculate-action", "text=Recalculate"], "recalculate")
    pg.wait_for_timeout(3000); dump_dom(pg, "before-save")
    # Create order
    try_click(pg, ["#publish", "button:has-text('Create')", "input#publish"], "create")
    pg.wait_for_timeout(5000); dump_dom(pg, "after-save")
    b.close()
after = get()
print("website after", after, flush=True)
write_result(before, after)
