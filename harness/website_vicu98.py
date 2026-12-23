#!/usr/bin/env python3
"""vicu-98 website arm (LOCAL PREP ONLY, not run): Vikunja web, same task.
Create task due tomorrow 13:05, save. Expect due_time 13:05. MODE=explore: seed+login+DOM dumps only, no save."""
import os, sys, datetime
sys.path.insert(0, os.path.dirname(__file__))
from prove_vicu98 import seed, get, TITLE, PORT
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright

BASE = f"http://127.0.0.1:{PORT}"
before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/login", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); login_generic(pg, USER, PASS, "web-login")
    pg.goto(BASE + "/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "home")
    if MODE != "explore":
        try_click(pg, ["text=Parity Project"], "project")
        pg.wait_for_timeout(2000); dump_dom(pg, "project")
        fill_by_label(pg, "task|title|add", TITLE, "title")
        # 51437801886: Enter does not create; click + ADD.
        if not try_click(pg, ["button:has-text('ADD')", "button:has-text('Add')"], "add-task"):
            pg.keyboard.press("Enter")
        pg.wait_for_timeout(3000); dump_dom(pg, "created")
        pg.reload(wait_until="networkidle"); pg.wait_for_timeout(2500)
        dump_dom(pg, "reloaded")
        pg.reload(wait_until="networkidle"); pg.wait_for_timeout(2500); dump_dom(pg, "reloaded")
        click_any(pg, [f"text={TITLE}", f"a:has-text('{TITLE}')", f"button:has-text('{TITLE}')"], "open-task")
        pg.wait_for_timeout(2000); dump_dom(pg, "task-detail")
        # 51447539163: due via SET DUE DATE -> picker (Tomorrow quick
        # select, hh:mm inputs, CONFIRM). No Save button for due.
        if not try_click(pg, ["button:has-text('SET DUE DATE')",
                              "text=SET DUE DATE"], "due-open"):
            click_any(pg, ["text=Due Date", "text=Click here to set a due date"],
                      "due-open")
        pg.wait_for_timeout(1500); dump_dom(pg, "due-picker")
        click_any(pg, ["text=Tomorrow"], "due-tomorrow")
        pg.wait_for_timeout(1000)
        out = pg.evaluate("""() => {
          const ins = [...document.querySelectorAll('input')]
            .filter(i => i.offsetParent !== null);
          const info = ins.map(i => ({type:i.type, value:i.value,
            cls:i.className, ph:i.placeholder}));
          const nums = ins.filter(i => /^\\d{1,2}$/.test(i.value || ''));
          if (nums.length >= 2) {
            const set = (el, v) => { el.focus(); el.value = v;
              el.dispatchEvent(new Event('input',{bubbles:true}));
              el.dispatchEvent(new Event('change',{bubbles:true})); };
            set(nums[nums.length-2], '13');
            set(nums[nums.length-1], '05');
          }
          return {info, nums: nums.map(i=>i.value)};
        }""")
        print("due time set", out, flush=True)
        pg.wait_for_timeout(800); dump_dom(pg, "before-save")
        click_any(pg, ["button:has-text('CONFIRM')", "text=CONFIRM"], "due-confirm")
        pg.wait_for_timeout(3500); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
