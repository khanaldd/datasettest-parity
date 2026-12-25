#!/usr/bin/env python3
"""tasks-3011 website kill-check/arm: NC Tasks web create task1+new tag
paritytag (no description), task2+description+new tag paritytagtwo;
CalDAV readback CATEGORIES both = right data."""
import os, sys, json
sys.path.insert(0, os.path.dirname(__file__))
from prove_tasks3011 import seed, get, BASE, COLL, T1, T2, TAG1, TAG2
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from nc_web_common import dismiss_nc_wizard
from playwright.sync_api import sync_playwright

def create_web_task(pg, title, desc, tag_name, label):
    # Add-task input in list view
    dump_dom(pg, label + "-0")
    filled = False
    for sel in ["input[placeholder*='task' i]", "input[placeholder*='Add' i]",
                ".task-add input", "input[type=text]"]:
        try:
            pg.fill(sel, title, timeout=4000); filled = True
            print("filled add-task", label, sel, flush=True); break
        except Exception as e:
            print("add fill miss", sel, str(e)[:160], flush=True)
    if not filled:
        raise RuntimeError(f"website add-task input not found {label}")
    pg.keyboard.press("Enter"); pg.wait_for_timeout(3000)
    dump_dom(pg, label + "-created")
    # open task detail
    try:
        pg.get_by_text(title, exact=True).first.click(timeout=8000)
    except Exception as e:
        print("open task miss", label, str(e)[:300], flush=True)
    pg.wait_for_timeout(3000); dump_dom(pg, label + "-detail")
    print("DETAIL BODY", pg.inner_text("body")[:2500].replace("\n", " | "),
          flush=True)
    if desc:
        # description textarea in sidebar
        for sel in ["textarea[placeholder*='description' i]",
                    "textarea[placeholder*='Description' i]", "textarea"]:
            try:
                pg.fill(sel, desc, timeout=4000)
                print("filled desc", sel, flush=True); break
            except Exception as e:
                print("desc fill miss", sel, str(e)[:160], flush=True)
        pg.keyboard.press("Tab"); pg.wait_for_timeout(2000)
        dump_dom(pg, label + "-desc")
    # tag select: NcSelect with placeholder/tags; click then type + enter
    clicked = pg.evaluate("""() => {
      const els=[...document.querySelectorAll(
        'input[placeholder*="tag" i], input[placeholder*="Tag" i], '
        + '[class*="tags"] input, [class*="Tags"] input')];
      const info=els.map(e=>({ph:e.placeholder, cls:e.className}));
      if(els.length){els[0].focus(); els[0].click();}
      return info;}""")
    print("tag inputs", label, clicked, flush=True)
    if not clicked:
        try_click(pg, ["text=Tags", "text=Add tag", "[placeholder*='tag' i]"],
                  label + "-tags-open")
    pg.wait_for_timeout(1000); dump_dom(pg, label + "-tags-open")
    pg.keyboard.type(tag_name); pg.wait_for_timeout(1500)
    dump_dom(pg, label + "-tag-typed")
    print("TAG BODY", pg.inner_text("body")[:2000].replace("\n", " | "),
          flush=True)
    pg.keyboard.press("Enter"); pg.wait_for_timeout(3000)
    dump_dom(pg, label + "-tag-done")
    # close sidebar / back to list
    pg.keyboard.press("Escape"); pg.wait_for_timeout(1000)
    try_click(pg, ["[aria-label='Close']", "button[aria-label*='close' i]"],
              label + "-close")
    pg.wait_for_timeout(1500); dump_dom(pg, label + "-closed")

before = seed()
print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/login", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000)
    login_generic(pg, USER, PASS, "web-login")
    dismiss_nc_wizard(pg)
    pg.goto(BASE + "/apps/tasks/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(5000)
    for i in range(4):
        body = pg.inner_text("body")
        if "collaboration platform" not in body and "What's new" not in body:
            break
        if not try_click(pg, ["[aria-label='Close']",
                              "button[aria-label*='close' i]"], "wizard-close"):
            pg.keyboard.press("Escape")
        pg.wait_for_timeout(2000)
    dump_dom(pg, "tasks-home")
    try_click(pg, [f"text={COLL}"], "open-list")
    pg.wait_for_timeout(3000); dump_dom(pg, "list")
    create_web_task(pg, T1, None, TAG1, "t1")
    create_web_task(pg, T2, "Parity description two", TAG2, "t2")
    dump_dom(pg, "final")
    b.close()
after = get()
print("website after", after, flush=True)
write_result(before, after)
