#!/usr/bin/env python3
"""opentasks-923 website: NC Tasks web, task start 19:00 completed 20:00
2026-07-15 Europe/Berlin. Expect COMPLETED 18:00Z.
51716932933: firstrun wizard overlay blocked add-task input.
Route follows proven jtx-1583 website pattern + detail-pane dumps."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_opentasks923 import seed, get, BASE, TITLE, DATE
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from nc_web_common import dismiss_nc_wizard
from playwright.sync_api import sync_playwright

before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    ctx = b.new_context(viewport={"width": 1280, "height": 900},
                        timezone_id="Europe/Berlin")
    pg = ctx.new_page()
    pg.goto(BASE + "/login", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); login_generic(pg, USER, PASS, "web-login")
    dismiss_nc_wizard(pg)
    pg.goto(BASE + "/apps/tasks/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(5000)
    for i in range(4):
        body = pg.inner_text("body")
        if "collaboration platform" not in body and "What's new" not in body:
            break
        print("wizard overlay", i, flush=True)
        pg.mouse.click(919, 191)
        pg.wait_for_timeout(2500)
    dump_dom(pg, "tasks")
    print("BODY tasks", pg.inner_text("body")[:1500], flush=True)
    if MODE != "explore":
        click_any(pg, ["text=Parity923"], "list")
        pg.wait_for_timeout(3000); dump_dom(pg, "list-detail")
        # Add-task input at top: placeholder Add a task to "Parity923"...
        inp = pg.locator("input[placeholder*='Add a task' i]").first
        inp.click(); inp.fill(TITLE); pg.keyboard.press("Enter")
        pg.wait_for_timeout(3000); dump_dom(pg, "created")
        print("BODY created", pg.inner_text("body")[:1500], flush=True)
        pg.get_by_text(TITLE, exact=True).first.click()
        pg.wait_for_timeout(3000); dump_dom(pg, "task-detail")
        print("BODY detail", pg.inner_text("body")[:3000], flush=True)

        def set_field(label, value, tag):
            """Click a detail row label, then fill any date/text input
            that appears; dump DOM/body at each step for locking."""
            print("SETFIELD", label, value, flush=True)
            try_click(pg, [f"text={label}"], tag + "-label")
            pg.wait_for_timeout(2000); dump_dom(pg, tag + "-open")
            print("BODY", tag, pg.inner_text("body")[-2000:], flush=True)
            for pat in [label.lower(), "date", "time"]:
                try:
                    fill_by_label(pg, pat, value, tag + "-fill")
                    pg.wait_for_timeout(1000)
                    pg.keyboard.press("Enter")
                    pg.wait_for_timeout(2000)
                    dump_dom(pg, tag + "-filled")
                    print("BODY filled", tag, pg.inner_text("body")[-1500:],
                          flush=True)
                    return True
                except Exception as e:
                    print("fill miss", tag, pat, e, flush=True)
            return False

        set_field("Start date", DATE + " 19:00", "start")
        set_field("Completed", DATE + " 20:00", "completed")
        dump_dom(pg, "before-save")
        print("BODY before-save", pg.inner_text("body")[:3000], flush=True)
        pg.mouse.click(500, 400); pg.wait_for_timeout(4000)
        dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
