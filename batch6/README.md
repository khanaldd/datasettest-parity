# Parity prove batch6 (LOCAL PREP ONLY — not run, not pushed, NOT PROVEN)

8 READY cases from parity-new-bugs-merged/INDEX.md (82 ready: 27A+55B),
excluding the 34 in ../cases/, avoiding nextcloud/immich/jtx/lespas/deck/
talk/paperless families (batch5-likely). Remaining tier A first
(kashcal-292/363), then tier B in INDEX order. Ports 12600–12607.
No verdict.py in this batch (per instruction).

| Case | Tier | Port | Server | Wrong -> Right |
|---|---|---:|---|---|
| kashcal-292 | A | 12600 | nextcloud:32.0.10-apache + Calendar app | Room 1/old note in cal2 -> Room 2/edited note |
| kashcal-363 | A | 12601 | nextcloud:32.0.10-apache + Calendar app | duplicate CATEGORIES absent -> parity-tag |
| readyou-398 | B | 12602 | miniflux:2.0.44 + postgres:15.3 + nginx feed-fixture | unread [A,B,C] -> [] |
| komelia-105 | B | 12603 | komga:1.23.6 | book2 progress absent/page0 -> page1 IN_PROGRESS |
| wger-1084 | B | 12604 | wger/server:2.4 digest + pg/redis/nginx | log date earlier -> today |
| keepit-22 | B | 12605 | keepit:1.0.0 | checklist items 1 -> 3 |
| opentasks-923 | B | 12606 | nextcloud:31.0.8 digest + Tasks 0.17.0 gate | COMPLETED 20:00Z -> 18:00Z |
| tasks-719 | B | 12607 | nextcloud:31.0.8 digest + Tasks gate | PERCENT-COMPLETE 0 -> 100 |

Pattern: ../batch4 (case.json compose/health/app_script/web_script repo-root
relative under batch6/). Arms: MODE=explore one buggy arm + website
seed/login/DOM dumps; full = buggy x3, fixed x3, second-route (buggy, alt
order/route), website x1. Every screen/step dumps UI/DOM + screenshot to
EVIDENCE_DIR; `*-before-save` / `*-after-save` naming on every save (app +
web). API seed/check in each prove_ script (reset same object each arm, raw
responses printed, seed gates raise instead of UI-only proof). Made-up
accounts only (common.py defaults / env override); tokens/keys in memory,
never printed. Companion: opentasks-923 DAVx5 4.4.3.2-ose via COMPANION_APK
(case.json). All harness .py compile (py_compile); nothing executed.

Explore-lock risks (named, not hidden): KashCal Calendar-app install/version
pin + web edit/duplicate/categories affordances, tag field labels, NC-vs-
Radicale CATEGORIES gate (363); ReadYou Fever enable/API-key route shapes,
feed-fixture fetch (FEED_DIR), Fever endpoint trailing slash, mark-menu
labels; Komelia Komga claim route, CBZ fixture in media volume (MEDIA_DIR),
library scan, reader next/exit controls, duplicate-size APK pair SHA check;
wger register/token + routine/log API shapes, exercise stock data, web port
8000 proxy assumption, copy-previous UI, APK release-tag URL form FLAG
(1.10.0 vs v1.10.0, case.json); keepIT auth/list API discovery, clipboard
seeding route, beta buggy APK, package/tag URL verify; OpenTasks DAVx5
account setup + sync trigger, Tasks web 0.17.0 install + completion-time
editor, device TZ Europe/Berlin + fixed CEST date 2026-07-15; Tasks.org
cleartext exact-tag gate (http refused = REJECT, no https waiver), era UI
labels, Tasks web complete control.
Nothing downloaded/run/emulated/Docker-started/posted/pushed in prep.
Secret scan: see SECRET-SCAN.md.
