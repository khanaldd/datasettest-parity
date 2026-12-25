#!/usr/bin/env python3
"""tasks-1407 website: NC Tasks web duplicate Parity parent (subtasks
recursively), move copy List 1 -> List 2. Expect RELATED-TO preserved."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from nc_web_common import dismiss_nc_wizard
from playwright.sync_api import sync_playwright

def nc_login_tasks(pg, base):
    pg.goto(base + "/login", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); login_generic(pg, USER, PASS, "web-login")
    dismiss_nc_wizard(pg)
    pg.goto(base + "/apps/tasks/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(5000)
    for i in range(4):
        body = pg.inner_text("body")
        if "collaboration platform" not in body and "What's new" not in body:
            break
        if not try_click(pg, ["[aria-label='Close']", "button[aria-label*='close' i]"], "wizard-close"):
            pg.keyboard.press("Escape")
        pg.wait_for_timeout(2000)
    dump_dom(pg, "tasks-home")
    print("BODY tasks-home", pg.inner_text("body")[:1800].replace(chr(10), " | "), flush=True)

def open_list_task(pg, lst, title, nth=0):
    click_any(pg, [f"text={lst}"], "open-list"); pg.wait_for_timeout(3000)
    dump_dom(pg, "list")
    print("BODY list", pg.inner_text("body")[:1800].replace(chr(10), " | "), flush=True)
    pg.get_by_text(title, exact=True).nth(nth).click(); pg.wait_for_timeout(3000)
    dump_dom(pg, "task-detail")
    print("BODY detail", pg.inner_text("body")[-2200:].replace(chr(10), " | "), flush=True)

def detail_menu(pg, tag):
    pg.mouse.click(1215, 75); pg.wait_for_timeout(2000); dump_dom(pg, tag)
    print("BODY", tag, pg.inner_text("body")[-1500:].replace(chr(10), " | "), flush=True)

def move_via_sidebar(pg, target):
    """NC Tasks sidebar calendar selector, or detail-menu Move."""
    # try native/select-like controls in sidebar first
    info = pg.evaluate("""() => [...document.querySelectorAll('select,input,[role=combobox],[role=listbox]')]
      .map(e=>({tag:e.tagName,id:e.id,cls:e.className.slice(0,80),val:e.value||'',
        opts:e.tagName=='SELECT'?[...e.options].map(o=>o.text):undefined,
        r:(()=>{const b=e.getBoundingClientRect();return [b.x,b.y,b.width,b.height]})()}))""")
    print("SIDEBAR CONTROLS", info, flush=True)
    # click a sidebar element showing current list name (right pane)
    for cur in ("List 1", "List 2"):
        loc = pg.get_by_text(cur, exact=True)
        for i in range(loc.count()):
            box = loc.nth(i).bounding_box()
            print("list-text candidate", cur, i, box, flush=True)
            if box and box["x"] > 850:
                loc.nth(i).click(); pg.wait_for_timeout(2000); dump_dom(pg, "list-selector-open")
                print("BODY selector", pg.inner_text("body")[-1500:].replace(chr(10), " | "), flush=True)
                # 51734987201/51735015302: text=List 2 first match is
                # left nav, move never persisted. Click option x>850.
                tloc = pg.get_by_text(target, exact=True)
                for j in range(tloc.count()):
                    tb = tloc.nth(j).bounding_box()
                    print("target candidate", target, j, tb, flush=True)
                    if tb and tb["x"] > 850:
                        tloc.nth(j).click(); pg.wait_for_timeout(4000)
                        return True
    detail_menu(pg, "move-menu")
    if try_click(pg, ["text=Move task", "text=Move", "text=Move to list"], "move-item"):
        pg.wait_for_timeout(2000); dump_dom(pg, "move-targets")
        print("BODY move-targets", pg.inner_text("body")[-1500:].replace(chr(10), " | "), flush=True)
        if try_click(pg, [f"text={target}"], "move-target"):
            pg.wait_for_timeout(4000); return True
    return False

from prove_tasks1407 import seed, get, BASE
before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    nc_login_tasks(pg, BASE)
    if MODE != "explore":
        open_list_task(pg, "List 1", "Parity parent")
        detail_menu(pg, "parent-menu")
        dump_dom(pg, "before-save")
        if not try_click(pg, ["text=Duplicate task", "text=Duplicate", "text=Copy task"], "duplicate"):
            raise RuntimeError("website gate: no Duplicate in NC Tasks detail menu")
        pg.wait_for_timeout(5000); dump_dom(pg, "after-duplicate")
        print("BODY after-dup", pg.inner_text("body")[:2000].replace(chr(10), " | "), flush=True)
        # copy is second Parity parent row (or current detail if auto-opened)
        try:
            pg.get_by_text("Parity parent", exact=True).nth(1).click()
            pg.wait_for_timeout(3000)
        except Exception as e:
            print("open copy nth1 miss", e, flush=True)
        dump_dom(pg, "copy-detail")
        print("BODY copy", pg.inner_text("body")[-2000:].replace(chr(10), " | "), flush=True)
        ok = move_via_sidebar(pg, "List 2")
        print("move ok", ok, flush=True)
        pg.wait_for_timeout(5000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
