#!/usr/bin/env python3
"""deck-644 website kill-check: Deck web create card+labels, save,
reopen edit description, save again. Expect labels once each."""
import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from prove_nextclouddeck644 import seed,get,PORT,BOARD,CARD
from common import USER,PASS
from web_common import *  # noqa
from playwright.sync_api import sync_playwright
before=seed(); print("website before",before,flush=True)
with sync_playwright() as p:
    b=p.chromium.launch(headless=True); pg=b.new_page(viewport={"width":1400,"height":1000})
    pg.goto(f"http://127.0.0.1:{PORT}/apps/deck/",wait_until="networkidle",timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg,"landing")
    try: login_generic(pg,USER,PASS,"web-login")
    except Exception as e: print("login miss",e,flush=True)
    pg.wait_for_timeout(3000); dump_dom(pg,"after-login")
    try_click(pg,[f"text={BOARD}"],"board"); pg.wait_for_timeout(4000); dump_dom(pg,"board")
    # add card in To do stack
    try_click(pg,["[aria-label*='Add card' i]","text=Add card","button:has-text('Add card')",".stack--add-card","text=+"],"add-card")
    pg.wait_for_timeout(2000); dump_dom(pg,"add-card-form")
    # title input (autofocused in deck web)
    try:
        pg.fill("#new-stack-input-main",CARD); print("filled new card input",flush=True)
    except Exception as e:
        print("fill miss",e,flush=True)
        pg.click("input[placeholder='Add a new card']"); pg.keyboard.type(CARD,delay=40)
    dump_dom(pg,"title-typed"); dump_dom(pg,"before-save")
    pg.keyboard.press("Enter"); print("pressed Enter to create card",flush=True)
    pg.wait_for_timeout(3000); dump_dom(pg,"after-create")
    # open card
    try_click(pg,[f"text={CARD}"],"open-card"); pg.wait_for_timeout(3000); dump_dom(pg,"card-detail")
    # labels
    try_click(pg,["text=Labels","[aria-label*='label' i]","text=Manage labels"],"labels")
    pg.wait_for_timeout(2000); dump_dom(pg,"label-picker")
    for lab in ["Parity","Urgent"]:
        try_click(pg,[f"text={lab}"],f"pick-{lab}"); pg.wait_for_timeout(1500); dump_dom(pg,f"picked-{lab}")
    pg.keyboard.press("Escape"); pg.wait_for_timeout(1000)
    # description
    try_click(pg,["text=Description",".card-description","[placeholder*='description' i]"],"desc")
    pg.wait_for_timeout(1500); dump_dom(pg,"desc-edit")
    try:
        pg.keyboard.type("First line for parity check",delay=30)
    except Exception as e: print("desc type miss",e,flush=True)
    dump_dom(pg,"before-save2")
    try_click(pg,["button:has-text('Save')","text=Save"],"save-desc")
    pg.wait_for_timeout(3000); dump_dom(pg,"after-save")
    pg.keyboard.press("Escape"); pg.wait_for_timeout(2000); dump_dom(pg,"board-again")
    # reopen + edit + save again (second save)
    try_click(pg,[f"text={CARD}"],"reopen"); pg.wait_for_timeout(3000); dump_dom(pg,"reopened")
    try_click(pg,["text=First line for parity check","text=Description"],"desc2")
    pg.wait_for_timeout(1500); dump_dom(pg,"desc2-edit")
    try:
        pg.keyboard.press("End"); pg.keyboard.type("\nUpdated after review",delay=30)
    except Exception as e: print("desc2 type miss",e,flush=True)
    dump_dom(pg,"before-save3")
    try_click(pg,["button:has-text('Save')","text=Save"],"save2")
    pg.wait_for_timeout(4000); dump_dom(pg,"after-save2")
    b.close()
after=get(); write_result(before,after)
