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
    # select2 search
    try_click(pg, [".select2-selection", ".wc-order-search", "input.select2-search__field"], "search-box")
    pg.keyboard.type("Parity Tax Product"); pg.wait_for_timeout(2500)
    dump_dom(pg, "search-results")
    try_click(pg, [".select2-results__option:has-text('Parity Tax Product')",
                   "li:has-text('Parity Tax Product')"], "pick-product")
    pg.wait_for_timeout(1000); dump_dom(pg, "picked")
    try_click(pg, ["#btn-ok", "button:has-text('Add')", ".wc-backbone-modal button.button-primary"], "confirm-add")
    pg.wait_for_timeout(3000); dump_dom(pg, "item-added")
    # quantity 2 (select same product twice == qty 2 on one line in admin)
    qty = pg.query_selector(".order_line_items .quantity input, input.quantity, .line_cost")
    print("qty element", qty, flush=True)
    q = pg.query_selector("tr.item .quantity input, .order_line_items input[type=number]")
    if q:
        q.click(); q.fill("2"); pg.keyboard.press("Tab"); pg.wait_for_timeout(1000)
    dump_dom(pg, "qty2")
    try_click(pg, ["button.calculate-action", "text=Recalculate"], "recalculate")
    pg.wait_for_timeout(3000); dump_dom(pg, "before-save")
    # Create order
    try_click(pg, ["#publish", "button:has-text('Create')", "input#publish"], "create")
    pg.wait_for_timeout(5000); dump_dom(pg, "after-save")
    b.close()
after = get()
print("website after", after, flush=True)
write_result(before, after)
