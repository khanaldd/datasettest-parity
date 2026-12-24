#!/usr/bin/env python3
"""lespas-105 website: Files folder upload preserves names (LOCAL PREP ONLY, not run, NOT PROVEN)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_lespas105 import seed, get, BASE, fixtures, NAMES
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright

before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})

    pg.goto(BASE + "/login", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); login_generic(pg, USER, PASS, "web-login")
    pg.goto(BASE + "/apps/files/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(5000)
    # first-run wizard modal blocks clicks (51473484106)
    pg.keyboard.press("Escape"); pg.wait_for_timeout(1000)
    try_click(pg, ["[aria-label='Close']", "button:has-text('Close')"], "wizard-close")
    pg.mouse.click(1245, 25); pg.wait_for_timeout(2000)
    dump_dom(pg, "files")
    # ensure lespas parent folder exists (seed may remove it)
    if pg.locator("text=lespas").count() == 0:
        (try_click(pg, ["text=New file/folder menu", "[aria-label*='new' i]"], "new-parent") or pg.mouse.click(395, 78))
        pg.wait_for_timeout(1500); dump_dom(pg, "new-parent-menu")
        click_any(pg, ["text=New folder", "text=Folder"], "new-parent-folder")
        pg.wait_for_timeout(1500)
        fill_by_label(pg, "name|folder", "lespas", "parent-name")
        (try_click(pg, ["button:has-text('Create')", "button[type=submit]"], "create-parent") or pg.keyboard.press("Enter"))
        pg.wait_for_timeout(3000); dump_dom(pg, "after-parent")
    pg.goto(BASE + "/apps/files/?dir=/lespas", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "lespas-folder")
    if MODE != "explore":
        (try_click(pg, ["text=New file/folder menu", "[aria-label*='new' i]", "button:has-text('New')"], "new") or pg.mouse.click(395, 78))
        pg.wait_for_timeout(1500); dump_dom(pg, "new-menu")
        click_any(pg, ["text=New folder", "text=Folder"], "new-folder")
        pg.wait_for_timeout(1500); dump_dom(pg, "folder-form")
        fill_by_label(pg, "name|folder", "Parity LesPas 105", "folder-name")
        dump_dom(pg, "before-save-folder")
        (try_click(pg, ["button:has-text('Create')", "button[type=submit]"], "create-folder") or pg.keyboard.press("Enter"))
        pg.wait_for_timeout(3000); dump_dom(pg, "after-save-folder")
        pg.goto(BASE + "/apps/files/?dir=/lespas/Parity%20LesPas%20105", wait_until="networkidle", timeout=90000)
        pg.wait_for_timeout(3000); dump_dom(pg, "folder")
        try_click(pg, ["text=New file/folder menu", "[aria-label*='upload' i]", "button:has-text('New')"], "upload-open")
        pg.wait_for_timeout(1500); dump_dom(pg, "upload-menu")
        pg.set_input_files("input[type=file]", fixtures())
        pg.wait_for_timeout(3000); dump_dom(pg, "before-save")
        try_click(pg, ["button:has-text('Upload')", "button:has-text('Confirm')"], "upload")
        pg.wait_for_timeout(8000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
