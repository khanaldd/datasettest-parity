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
    # after-create already opens card detail (51735320166)
    dump_dom(pg,"card-detail")
    for lab in ["Parity","Urgent"]:
        try:
            pg.click("input[placeholder*='Assign a tag']",timeout=5000)
            pg.keyboard.type(lab,delay=50); pg.wait_for_timeout(1500); dump_dom(pg,f"tag-{lab}-typed")
            # dropdown option exact text (last match = dropdown, not board nav)
            loc=pg.locator(f"text='{lab}'"); print("tag options",lab,loc.count(),flush=True)
            if loc.count(): loc.last.click()
            pg.wait_for_timeout(2000); dump_dom(pg,f"picked-{lab}")
        except Exception as e: print("tag miss",lab,str(e)[:300],flush=True)
    def edit_desc(text,tag):
        try_click(pg,["[aria-label='Edit description']","button:has-text('Edit description')"],tag+"-edit")
        pg.wait_for_timeout(2000); dump_dom(pg,tag+"-editor")
        # textarea / contenteditable
        tas=pg.locator("textarea"); print(tag,"textareas",tas.count(),flush=True)
        done=False
        for i in range(tas.count()):
            try:
                if tas.nth(i).is_visible():
                    tas.nth(i).click(); pg.keyboard.press("Control+End")
                    pg.keyboard.type(text,delay=30); done=True; break
            except Exception as e: print(tag,"ta miss",i,str(e)[:150],flush=True)
        if not done:
            ce=pg.locator("[contenteditable='true']")
            print(tag,"contenteditable",ce.count(),flush=True)
            if ce.count():
                try: ce.last.click(timeout=5000); pg.keyboard.type(text,delay=30)
                except Exception as e: print(tag,'ce miss',str(e)[:200],flush=True)
        dump_dom(pg,"before-save-"+tag)
        try_click(pg,["button:has-text('Save')","text=Save"],tag+"-save")
        pg.wait_for_timeout(3000); dump_dom(pg,tag+"-after-save")
    edit_desc("First line for parity check","desc1")
    pg.keyboard.press("Escape"); pg.wait_for_timeout(2000); dump_dom(pg,"board-again")
    try_click(pg,[f"text={CARD}"],"reopen"); pg.wait_for_timeout(3000); dump_dom(pg,"reopened")
    edit_desc("\nUpdated after review","desc2")
    b.close()
after=get(); write_result(before,after)
