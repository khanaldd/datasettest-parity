# Parity prove batch5 (LOCAL PREP ONLY — not run, not pushed, NOT PROVEN)

Next 8 READY cases from parity-new-bugs-merged/INDEX.md in INDEX order,
excluding the 34 in ../cases/ and the batch4 list (batch4's 8 are a subset
of ../cases/, so 48 READY remained; first 8 taken). 7 tier A + 1 tier B
(readyou-398, honest actions 7). Ports 12500–12507.
No verdict.py in this batch (per instruction).

| Case | Tier | Port | Server | Wrong -> Right |
|---|---|---:|---|---|
| immich-4691 | A | 12500 | immich v1.83.0 stack (proxy) | lpha/ravo/harlie -> Alpha/Bravo/Charlie |
| paperless-mobile-303 | A | 12501 | paperless-ngx:1.17.4 (aux pin gate) | owner null -> owner retained |
| nextcloud-7925 | A | 12502 | nextcloud:20.0.6-apache + postgres:13 | share /ParityA7925 -> /ParityA7925/ParityB7925 |
| jtx-1583 | A | 12503 | nextcloud:31.0.4-apache + Tasks app | RELATED-TO absent -> parent UID |
| jtx-1366 | A | 12504 | nextcloud:31.0.4-apache + Tasks app | DTSTART 00:00 datetime -> VALUE=DATE |
| kashcal-292 | A | 12505 | nextcloud:32.0.10-apache + Calendar app | cal2 Room 1 -> cal2 Room 2 |
| kashcal-363 | A | 12506 | nextcloud:32.0.10-apache + Calendar app | duplicate no CATEGORIES -> tag kept |
| readyou-398 | B | 12507 | miniflux:2.0.44 + postgres:15.3-alpine + feed-fixture | A/B/C unread -> all read |

Pattern: ../batch4 (case.json compose/health/app_script/web_script repo-root
relative under batch5/). Arms: MODE=explore one buggy arm + website seed/login/
DOM dumps; full = buggy x3, fixed x3, second-route (buggy, alt order/route),
website x1. Every screen/step dumps UI/DOM + screenshot to EVIDENCE_DIR;
`*-before-save` / `*-after-save` naming on every save (app + web; web dumps are
`web-before-save*.png` / `web-after-save*.png` via web_common.dump_dom).
API seed/check in each prove_ script (reset same object each arm, raw responses
printed, seed gates raise instead of UI-only proof). Made-up accounts only
(common.py defaults / env override); tokens in memory, never printed.
Companions via COMPANION_APK env: jtx cases = DAVx5 4.4.3.2-ose (in case.json).

Explore-lock risks (named, not hidden): immich v1.83 auth/asset API paths,
album picker grid coords, description close/save label, visible dropped-char
self-correction (type once, record); paperless-303 exact APK URLs UNKNOWN in
pack (resolve before download, case.json FLAG), compose aux db/redis pins
missing in pack, owner-preserved-after-edit gate, inbox swipe/menu labels;
nextcloud-7925 exact APK URLs UNKNOWN in pack, share-record-path vs email-text
gate, share-by-email UI on 3.15.0, mail config (no real mail leaves);
jtx-1583 APK pair unverified + website duplicate route unverified (website
script raises gate if absent), DAVx5 account/collection enable, parent-link
and duplicate labels; jtx-1366 .ose pair unverified (reported beta/gplay),
all-day toggle state in picker, NC Tasks web date-only preservation;
kashcal-292 exact APK URLs not in pack (asset names/sizes only), calendar
selector labels, NC Calendar web move+edit in one save; kashcal-363 NC
tag->CATEGORIES on original gate (reporter on Radicale), duplicate route;
readyou-398 Fever integration enable route/API shape, feed-fixture fetch +
pubDate regeneration (docker/feed/parity.xml placeholder), Fever endpoint
trailing-slash form, mark-all menu labels in 0.9.7.
Nothing downloaded/run/emulated/Docker-started/posted/pushed in prep.
Secret scan: see SECRET-SCAN.md.
