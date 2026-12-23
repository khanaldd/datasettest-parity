# Parity prove batch4 (LOCAL PREP ONLY — not run, not pushed, NOT PROVEN)

Next 8 READY cases from parity-new-bugs-merged/INDEX.md in INDEX order,
excluding the 26 in ../cases/. All tier A (no tier B needed). Ports 12400–12407.
No verdict.py in this batch (per instruction).

| Case | Tier | Port | Server | Wrong -> Right |
|---|---|---:|---|---|
| nextcloud-deck-1887 | A | 12400 | nextcloud:34.0.1-apache + mariadb:10.11.18 + Deck app | color null -> FF5733 |
| nextcloud-talk-4248 | A | 12401 | nextcloud:28.0.10-apache + spreed | reminder same-weekday -> run+10d 16:48 |
| nextcloud-deck-1720 | A | 12402 | nextcloud:29.0.10-apache + Deck app | `- [ ]` milk/eggs -> `- [x]` |
| paperless-mobile-596 | A | 12403 | paperless-ngx:2.20.13 + postgres:16.13 + redis:7.4.8 | created 2026-03-25 -> 2026-03-26 |
| immich-26280 | A | 12404 | immich-server:v2.7.5 + valkey + pgvector | timeZone UTC shifted -> +06:00 19:49 |
| lespas-105 | A | 12405 | nextcloud:25.0.2-apache | numeric filenames -> original names |
| jtx-1815 | A | 12406 | nextcloud:31.0.4-apache + Tasks app | CREATED reset -> 2020-01-01 preserved |
| nextcloud-talk-2280 | A | 12407 | nextcloud:24.0.3-apache + spreed | 1 file content B -> 2 files A+B |

Pattern: ../batch3 (case.json compose/health/app_script/web_script repo-root
relative under batch4/). Arms: MODE=explore one buggy arm + website seed/login/
DOM dumps; full = buggy x3, fixed x3, second-route (buggy, alt order/route),
website x1. Every screen/step dumps UI/DOM + screenshot to EVIDENCE_DIR;
`*-before-save` / `*-after-save` naming on every save (app + web; web dumps are
`web-before-save*.png` / `web-after-save*.png` via web_common.dump_dom).
API seed/check in each prove_ script (reset same object each arm, raw responses
printed, seed gates raise instead of UI-only proof). Made-up accounts only
(common.py defaults / env override); tokens in memory, never printed.
Companions via COMPANION_APK env: Deck cases = Nextcloud Files SSO APK
(reuse nextcloud-16039 before, in case.json), jtx-1815 = DAVx5 4.4.3.2-ose.

Explore-lock risks (named, not hidden): Deck server-app install route/version
(1.18.2 / 1.13.3) + REST seed shapes + Files SSO over http + card-edit labels;
deck-1720 fixed-APK URL vc1025005 vs stated 1.24.5 mismatch (case.json FLAG,
verify before download); Talk spreed exact-version install, reminder picker/
clock labels, confirmation-dialog wrong-date caveat (record, no retry);
Paperless token endpoint, document consume, correspondent/type/date pickers,
emulator TZ Australia/Perth; Immich admin sign-up, timezone-less JPEG fixture,
v3.0.0 app vs v2.7.5 server, album/photo/info/datetime labels; LesPas picker
name visibility on emulator Android (repro gate), album folder path, upload
wait; jtx DAVx5 account/collection enable, Tasks web drag-move, >=12 recount;
talk-2280 spreed14 vs app15 compat, in-app attach vs share-intent route,
x86_64 libs in universal APKs.
Nothing downloaded/run/emulated/Docker-started/posted/pushed in prep.
Secret scan: see SECRET-SCAN.md.
