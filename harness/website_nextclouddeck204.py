#!/usr/bin/env python3
"""nextcloud-deck-204 website oracle: seed card (due 14:30 UTC) in
Stack A, drag it to Stack B in Deck web UI; duedate must stay 14:30."""
import os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from prove_nextclouddeck204 import seed, get, PORT, BASE
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright

before = seed(with_card=True); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1400, "height": 900})
    pg.goto(BASE + "/login", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); login_generic(pg, USER, PASS, "web-login")
    pg.goto(BASE + "/apps/deck/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(4000); dump_dom(pg, "boards")
    try_click(pg, ["text=Parity Deck 204"], "board"); pg.wait_for_timeout(4000)
    dump_dom(pg, "board")
    dump_dom(pg, "before-save")
    info = pg.evaluate("""() => {
      const els=[...document.querySelectorAll('*')].filter(e=>e.children.length===0 && (e.textContent||'').trim()==='Parity card 204');
      const el=els[0]; const chain=[]; let n=el;
      while(n && chain.length<8){chain.push({tag:n.tagName,cls:n.className,id:n.id}); n=n.parentElement;}
      const stacks=[...document.querySelectorAll('*')].filter(e=>['Stack A','Stack B'].includes((e.textContent||'').trim()) && e.children.length===0)
        .map(e=>({t:e.textContent.trim(),cls:e.className,parent:e.parentElement.className,gp:e.parentElement.parentElement.className}));
      return {chain, stacks};}""")
    print("card DOM chain", info, flush=True)
    card = pg.locator("text=Parity card 204").first
    stackb = pg.locator("text=Stack B").first
    cb = card.bounding_box(); sb = stackb.bounding_box()
    print("drag boxes", cb, sb, flush=True)
    # Drop points inside Stack B column: header, add-card button area,
    # just below header. Empty-stack sortable list is only near top.
    drops = [(sb["x"] + 140, sb["y"] + 60), (sb["x"] + 27, sb["y"] + 11),
             (sb["x"] + 140, sb["y"] + 110), (sb["x"] + 140, sb["y"] + 160)]
    for i, (dx, dy) in enumerate(drops):
        if get().get("stack") == "Stack B":
            break
        cb = pg.locator("text=Parity card 204").first.bounding_box()
        print(f"drag attempt {i} from {cb} to {(dx, dy)}", flush=True)
        pg.mouse.move(cb["x"] + cb["width"] / 2, cb["y"] + cb["height"] / 2)
        pg.wait_for_timeout(500); pg.mouse.down(); pg.wait_for_timeout(1200)
        for s in range(1, 11):
            pg.mouse.move(cb["x"] + cb["width"] / 2 + (dx - cb["x"] - cb["width"] / 2) * s / 10,
                          cb["y"] + cb["height"] / 2 + (dy - cb["y"] - cb["height"] / 2) * s / 10)
            pg.wait_for_timeout(250)
        pg.wait_for_timeout(1200); pg.mouse.up()
        pg.wait_for_timeout(3500); dump_dom(pg, f"after-save-{i}")
        print(f"after drag {i} state", get(), flush=True)
    b.close()
after = get(); write_result(before, after)
