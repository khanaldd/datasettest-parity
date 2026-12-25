#!/usr/bin/env python3
"""nextcloud-talk-5420 Talk web: create group with bob, mention @bob,
delete space after mention, re-add space, type body, send.
Keyboard typing (not JS fill) so mention autocomplete triggers."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_nextcloudtalk5420 import seed, get, PORT, BASE, ROOM
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright

before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/login", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); login_generic(pg, USER, PASS, "web-login")
    pg.goto(BASE + "/apps/spreed/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(5000); dump_dom(pg, "spreed")
    if MODE != "explore":
        # 51721760976: What's-new modal overlays; entry button reads
        # 'Create a new conversation', not 'New conversation'.
        # 51731736070: aria Close clicked but What's-new wizard stayed
        # and intercepted the create button. Exact-text Close + Escape.
        # Modal Close is the SECOND aria-label=Close (first is a banner
        # x); exact-text Close does not exist (51732473205).
        for _ in range(3):
            if try_click(pg, ["button[aria-label='Close'] >> nth=1",
                              "button[aria-label='Next']"], "close-modal"):
                break
            pg.keyboard.press("Escape"); pg.wait_for_timeout(800)
        pg.wait_for_timeout(1500); dump_dom(pg, "spreed-after-close")
        click_any(pg, ["button:has-text('Create a new conversation')",
                       "button:has-text('New conversation')",
                       "[aria-label*='new conversation' i]"], "new")
        pg.wait_for_timeout(2000); dump_dom(pg, "new-form")
        fill_by_label(pg, "name", ROOM, "name")
        # 51733273231: participant search filled the header contacts
        # menu; real flow is Add participants button -> picker search.
        click_any(pg, ["button:has-text('Add participants')"], "add-participants")
        pg.wait_for_timeout(2000); dump_dom(pg, "picker")
        # 51735494982 full: keyboard.type raced picker focus, bob
        # never listed. Focus last visible text input explicitly,
        # type slow, retry pick once after re-typing.
        for attempt in range(2):
            pg.evaluate("""() => { const els=[...document.querySelectorAll(
              'input[type=text],input:not([type])')].filter(e =>
              e.offsetParent !== null && !e.disabled);
              const el = els[els.length-1]; if (el) { el.focus(); } }""")
            pg.keyboard.type("bob", delay=120); pg.wait_for_timeout(3000)
            dump_dom(pg, "bob-results")
            # 51743927811: bob listed in modal but text=bob also
            # matches sidebar conversation (full mode) -> strict
            # timeout. Click exact-text bob inside modal area x>300.
            picked = pg.evaluate("""() => {
              const els=[...document.querySelectorAll('*')].filter(e =>
                e.children.length===0 &&
                (e.textContent||'').trim()==='bob' &&
                e.offsetParent!==null);
              const inModal=els.filter(e =>
                e.getBoundingClientRect().x>300);
              const el=inModal[inModal.length-1]||els[els.length-1];
              if(!el) return null;
              const r=el.getBoundingClientRect();
              return {x:r.x,y:r.y,n:els.length}; }""")
            print("pick-bob modal rect", picked, flush=True)
            if picked:
                # 51755074929: JS .click() did not select bob
                # (Participants stayed 1). Real mouse click on row.
                pg.mouse.click(picked["x"] + 30, picked["y"] + 8)
                pg.wait_for_timeout(2000); break
            pg.keyboard.press("Control+a"); pg.keyboard.press("Backspace")
        else:
            raise RuntimeError("harness gate: bob participant not listed")
        pg.wait_for_timeout(1000); dump_dom(pg, "bob-picked")
        try_click(pg, ["button:has-text('Done')", "button:has-text('Add')",
                       "button:has-text('OK')"], "picker-done")
        pg.wait_for_timeout(1000); dump_dom(pg, "before-save-room")
        click_any(pg, ["button:has-text('Create conversation')",
                       "button:has-text('Create')", "button:has-text('Done')"], "create")
        pg.wait_for_timeout(4000); dump_dom(pg, "room")
        # Message box: click then keyboard-type @ to trigger suggestions.
        click_any(pg, ["textarea", "[contenteditable='true']",
                       "input[placeholder*='message' i]"], "msg-box")
        # 51752366927: "@"+Enter picked parity (self), not bob.
        # 51753738740: "@bob"+Enter raced, stored '@bo ...'.
        # Retry loop: type @bob slow, wait, Enter, verify editor
        # holds a bob chip (no '@' left); clear and retry if not.
        for attempt in range(3):
            pg.keyboard.type("@bob", delay=180)
            pg.wait_for_timeout(4000)
            dump_dom(pg, "mention-suggest")
            # 51756463546: suggestion bob visible but unhighlighted,
            # Enter inserted newline. Mouse-click suggestion row
            # (exact bob, bottom popup y>650, x 300-750).
            rect = pg.evaluate("""() => {
              const els=[...document.querySelectorAll('*')].filter(e =>
                e.children.length===0 &&
                (e.textContent||'').trim()==='bob' &&
                e.offsetParent!==null);
              const cand=els.map(e=>e.getBoundingClientRect())
                .filter(r=>r.y>650&&r.x>300&&r.x<750);
              return cand.length?{x:cand[0].x,y:cand[0].y}:null; }""")
            print("mention suggestion rect", rect, flush=True)
            if rect:
                pg.mouse.click(rect["x"] + 20, rect["y"] + 8)
            else:
                pg.keyboard.press("Tab")
            pg.wait_for_timeout(2500); dump_dom(pg, "mention-inserted")
            editor = pg.evaluate("""() => { const e=document.querySelector(
              "[contenteditable='true']");
              return e ? {text:e.innerText, html:e.innerHTML} : {}; }""")
            print("editor after mention", editor, flush=True)
            # 51760038230 screenshot: chip inserted, innerText is
            # '@bob' (chip label). Accept bob + mention markup, or
            # bob text with no plain '@bo' race remnant in html.
            if "bob" in editor.get("text", "") and (
                    "mention" in editor.get("html", "").lower()
                    or "data-" in editor.get("html", "")):
                break
            pg.keyboard.press("Control+a"); pg.keyboard.press("Backspace")
            pg.wait_for_timeout(1000)
        else:
            raise RuntimeError(f"harness gate: mention chip not inserted {editor!r}")
        # 51734125655: fast typing raced chip rendering, stored
        # '@heck the timetable'. Slow type with delays.
        pg.keyboard.press("End"); pg.wait_for_timeout(500)
        pg.keyboard.press("Backspace"); pg.wait_for_timeout(1000)
        pg.keyboard.type(" please check the timetable", delay=90)
        pg.wait_for_timeout(1000); dump_dom(pg, "before-save")
        click_any(pg, ["button[aria-label*='send' i]", "[aria-label*='send' i]",
                       "button:has-text('Send')"], "send")
        pg.wait_for_timeout(4000); dump_dom(pg, "after-save")
    b.close()
after = get(require=(MODE != "explore")); write_result(before, after)
