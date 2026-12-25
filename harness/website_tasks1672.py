#!/usr/bin/env python3
"""tasks-1672 website ORACLE KILL-CHECK (NOT PROVEN).

Question: can NC Tasks web rename a tag globally (one action that
updates CATEGORIES on existing tasks), as Tasks.org does?
Seed: 'Test task' with CATEGORIES:Test tag already on server.
This script enumerates the real UI: navigation, list menu, filter,
task sidebar tag control, tag chip context menu. It deliberately
does NOT per-task edit the tag: that is a different task/workaround,
not a global rename, and is not an oracle substitute.
Evidence -> evidence/oracle-evidence.json + web-*.png screenshots.
Right data would be both tasks CATEGORIES 'Test tag 2'; if no
rename affordance exists, after stays seeded state = oracle dead."""
import os, sys, json, re
sys.path.insert(0, os.path.dirname(__file__))
from prove_tasks1672 import seed, get, BASE, COLL, OLD_TAG, NEW_TAG, T1
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from nc_web_common import dismiss_nc_wizard
from playwright.sync_api import sync_playwright

EVID = os.environ.get("EVIDENCE_DIR", "evidence")
os.makedirs(EVID, exist_ok=True)
findings = {"seeded_tag": OLD_TAG, "target_tag": NEW_TAG,
            "surfaces": {}, "rename_affordances": []}

def surface(pg, tag):
    info = dump_dom(pg, tag)
    body = pg.inner_text("body")
    btns = [b.get("t", "") for b in info.get("buttons", [])]
    findings["surfaces"][tag] = {
        "url": pg.url, "buttons": btns,
        "body_excerpt": body[:2500]}
    hits = [b for b in btns if re.search(r"rename", b, re.I)]
    if hits:
        findings["rename_affordances"].append({tag: hits})
    print("SURFACE", tag, "buttons", btns, flush=True)
    print("BODY", tag, body[:1500].replace("\n", " | "), flush=True)
    return body

before = seed()
print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/login", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000)
    login_generic(pg, USER, PASS, "web-login")
    dismiss_nc_wizard(pg)
    pg.goto(BASE + "/apps/tasks/", wait_until="networkidle",
            timeout=90000)
    pg.wait_for_timeout(5000)
    for i in range(4):
        body = pg.inner_text("body")
        if "collaboration platform" not in body \
                and "What's new" not in body:
            break
        print("wizard overlay", i, flush=True)
        if not try_click(pg, ["[aria-label='Close']",
                              "button[aria-label*='close' i]"],
                         "wizard-close"):
            pg.keyboard.press("Escape")
        pg.wait_for_timeout(2000)
    surface(pg, "tasks-home")
    # Open seeded list
    try_click(pg, [f"text={COLL}"], "open-list")
    pg.wait_for_timeout(3000)
    surface(pg, "list")
    # List overflow / actions menu (rename calendar lives here)
    for sel in ["button[aria-label*='Actions' i]",
                "button[aria-label*='menu' i]"]:
        try:
            loc = pg.locator(sel)
            print("menu candidates", sel, loc.count(), flush=True)
        except Exception as e:
            print("menu count miss", sel, e, flush=True)
    # Header filter (tags filter surface)
    if try_click(pg, ["button[aria-label*='Filter' i]",
                      "text=Filter"], "filter"):
        pg.wait_for_timeout(2000)
        surface(pg, "filter")
        pg.keyboard.press("Escape"); pg.wait_for_timeout(1000)
    # Open the seeded task -> sidebar tag control
    try:
        pg.get_by_text(T1, exact=True).first.click()
    except Exception as e:
        print("open task miss", e, flush=True)
    pg.wait_for_timeout(3000)
    body = surface(pg, "task-detail")
    findings["task_detail_has_old_tag"] = OLD_TAG in body
    # Tag chip context: right-click any visible old-tag text
    try:
        chip = pg.get_by_text(OLD_TAG, exact=False).first
        chip.click(button="right", timeout=4000)
        pg.wait_for_timeout(2000)
        surface(pg, "tag-rightclick")
        pg.keyboard.press("Escape")
    except Exception as e:
        print("tag rightclick miss", str(e)[:200], flush=True)
        findings["surfaces"]["tag-rightclick"] = {"error": str(e)[:200]}
    # List overflow menu (calendar Edit/Copy/Export/Delete)
    try_click(pg, ["button[aria-label*='Actions' i]"], "list-actions")
    pg.wait_for_timeout(2000)
    surface(pg, "list-menu")
    pg.keyboard.press("Escape"); pg.wait_for_timeout(1000)
    # Filter funnel icon in header (tags filter surface)
    pg.mouse.click(864, 75); pg.wait_for_timeout(2000)
    surface(pg, "filter-icon")
    pg.keyboard.press("Escape"); pg.wait_for_timeout(1000)
    # Task row overflow menu
    pg.mouse.click(865, 128); pg.wait_for_timeout(2000)
    surface(pg, "row-menu")
    pg.keyboard.press("Escape"); pg.wait_for_timeout(1000)
    # Task detail overflow menu (top-right of sidebar)
    pg.mouse.click(1215, 75); pg.wait_for_timeout(2000)
    surface(pg, "detail-menu")
    pg.keyboard.press("Escape"); pg.wait_for_timeout(1000)
    # Tasks settings surface
    if try_click(pg, ["text=Tasks settings"], "tasks-settings"):
        pg.wait_for_timeout(2000)
        surface(pg, "tasks-settings")
        pg.keyboard.press("Escape"); pg.wait_for_timeout(1000)
    # Global search for any rename control anywhere in DOM
    all_text = pg.evaluate(
        "() => [...document.querySelectorAll('button,a,[role=menuitem],"
        "[role=button]')].map(e => (e.textContent||'').trim())"
        ".filter(Boolean)")
    findings["all_controls_final"] = all_text
    findings["rename_controls_final"] = \
        [t for t in all_text if re.search(r"rename", t, re.I)]
    print("ALL CONTROLS", all_text, flush=True)
    b.close()

after = get()
findings["before"] = before
findings["after"] = after
# Calendar/list "Rename" is not a tag rename: only a rename control
# naming tag/category, or appearing on the tag chip itself, counts.
tag_rename = []
for entry in findings["rename_affordances"]:
    for surf, hits in entry.items():
        for h in hits:
            if re.search(r"tag|categor", h, re.I) \
                    or surf == "tag-rightclick":
                tag_rename.append({surf: h})
findings["tag_rename_affordances"] = tag_rename
findings["oracle_global_rename_found"] = bool(tag_rename)
json.dump(findings, open(f"{EVID}/oracle-evidence.json", "w"), indent=2)
print("ORACLE EVIDENCE", json.dumps(findings)[:6000], flush=True)
write_result(before, after)
