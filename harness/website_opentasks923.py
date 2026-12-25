#!/usr/bin/env python3
"""opentasks-923 website: NC Tasks web, task start 19:00 completed 20:00
2026-07-15 Europe/Berlin. Expect COMPLETED 18:00Z.
51719224239: detail pane has Set start/due date, status dropdown,
% completed; no completed-date row until status=Completed (to verify).
Clicking Set start date sets start=now with date+time text inputs."""
import os, sys, json
sys.path.insert(0, os.path.dirname(__file__))
from prove_opentasks923 import seed, get, BASE, TITLE, DATE
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from nc_web_common import dismiss_nc_wizard
from playwright.sync_api import sync_playwright

def inputs(pg, tag):
    out = pg.evaluate("""() => [...document.querySelectorAll('input,textarea,select')]
      .filter(e => e.offsetParent !== null)
      .map(e => { const r=e.getBoundingClientRect();
        return {id:e.id,name:e.name,type:e.type,value:e.value,
          ph:e.placeholder||'',aria:e.getAttribute('aria-label')||'',
          x:Math.round(r.x),y:Math.round(r.y),w:Math.round(r.width)} })""")
    print("INPUTS", tag, json.dumps(out), flush=True)
    print("BODYTAIL", tag, pg.inner_text("body")[-1800:], flush=True)
    return out

def detail_inputs(pg):
    return [i for i in inputs(pg, "detail") if i["x"] > 900]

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
        pg.mouse.click(919, 191); pg.wait_for_timeout(2500)
    dump_dom(pg, "tasks")
    if MODE != "explore":
        click_any(pg, ["text=Parity923"], "list")
        pg.wait_for_timeout(3000)
        inp = pg.locator("input[placeholder*='Add a task' i]").first
        inp.click(); inp.fill(TITLE); pg.keyboard.press("Enter")
        pg.wait_for_timeout(3000); dump_dom(pg, "created")
        pg.get_by_text(TITLE, exact=True).first.click()
        pg.wait_for_timeout(3000); dump_dom(pg, "task-detail")
        inputs(pg, "task-detail")

        def set_datetime_row(row_label, date_val, time_val, tag):
            if row_label != "Completed":
                try_click(pg, [f"text={row_label}"], tag + "-row")
            pg.wait_for_timeout(2500); dump_dom(pg, tag + "-open")
            di = detail_inputs(pg)
            # date+time inputs are the first two text inputs in pane
            texts_in = [i for i in di if i["type"] in ("text", "date", "time", "")]
            print("ROW INPUTS", tag, texts_in, flush=True)
            locs = pg.locator("input[placeholder='Set date'], input[placeholder='Set time']")
            filled = 0
            for idx in range(locs.count()):
                box = locs.nth(idx).bounding_box()
                if not box or box["x"] < 900:
                    continue
                val = locs.nth(idx).input_value()
                print("pane input", idx, box, repr(val), flush=True)
                want = date_val if filled == 0 else time_val
                # 51733505254: click+Control+A+type reverted (selection
                # failed, append invalid). fill() sets value+input event.
                locs.nth(idx).click(); pg.wait_for_timeout(600)
                dump_dom(pg, tag + f"-popup{filled}")
                try:
                    locs.nth(idx).fill(want)
                except Exception as e:
                    print("fill miss", want, str(e)[:160], flush=True)
                    locs.nth(idx).click(click_count=3)
                    pg.keyboard.type(want, delay=60)
                pg.wait_for_timeout(600)
                print("after fill", tag, want, repr(locs.nth(idx).input_value()), flush=True)
                pg.keyboard.press("Enter"); pg.wait_for_timeout(1200)
                print("after enter", tag, want, repr(locs.nth(idx).input_value()), flush=True)
                filled += 1
                if filled == 2:
                    break
            pg.keyboard.press("Enter"); pg.wait_for_timeout(1500)
            # commit checkmark at right of date/time row, else click pane
            pg.mouse.click(1215, (texts_in[0]["y"]+17) if texts_in else 137); pg.wait_for_timeout(1500)
            pg.keyboard.press("Escape"); pg.wait_for_timeout(1000)
            pg.mouse.click(1050, 700); pg.wait_for_timeout(2000)
            dump_dom(pg, tag + "-filled"); inputs(pg, tag + "-filled")

        set_datetime_row("Set start date", "Jul 15, 2026", "7:00 PM", "start")
        # Status -> Completed, then look for completion-date row
        pg.locator("input[placeholder='Select a status']").first.click()
        pg.wait_for_timeout(2000); dump_dom(pg, "status-open")
        inputs(pg, "status-open")
        pg.get_by_text("Completed", exact=True).last.click()
        pg.wait_for_timeout(3000); dump_dom(pg, "status-set")
        inputs(pg, "status-set")
        body = pg.inner_text("body")
        print("BODY after status tail", body[-1800:], flush=True)
        # Blue "Completed today at ..." row opens completion editor
        pg.locator("text=/Completed today at/").last.click()
        pg.wait_for_timeout(2500); dump_dom(pg, "completed-open")
        inputs(pg, "completed-open")
        set_datetime_row("Completed", "Jul 15, 2026", "8:00 PM", "completed")
        dump_dom(pg, "before-save"); inputs(pg, "before-save")
        pg.mouse.click(500, 400); pg.wait_for_timeout(4000)
        dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
