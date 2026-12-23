# Parity prove batch9 (LOCAL PREP ONLY — not run, not pushed, NOT PROVEN)

All remaining READY cases in parity-new-bugs-merged/INDEX.md (82 ready:
27A+55B) excluding the 65 in ../cases/ = **17 cases, all READY-B**, taken
in INDEX order. Ports 12900–12920 (21 host ports; k9 cases x3 IMAP/web/SMTP).
No verdict.py (per instruction: harness, no verdict). With batch9 prepped,
every INDEX READY case is now either in ../cases/ (65) or batch9/cases/ (17).

| Case | Tier | Port(s) | Server | Wrong -> Right |
|---|---|---:|---|---|
| nextcloud-talk-5420 | B | 12900 | nextcloud:32.0.0 + spreed | plain bob, no mention param -> mention param for bob |
| lespas-40 | B | 12901 | nextcloud:23.0.0 | photo B missing/overwritten -> photos A+B present |
| immich-8670 | B | 12902 | immich-server:v3.3.6 | lat/long null -> 45.4642/9.1900 |
| nextcloud-notes-1104 | B | 12903 | nextcloud:17.0.10 + Notes 3.6.4 | title dash stripped -> dash kept |
| nextcloud-deck-204 | B | 12904 | nextcloud:17.0.10 + Deck 0.6.4 | duedate 00:00 -> 14:30 UTC |
| nextcloud-5416 | B | 12905 | nextcloud:18.0.4 + postgres:12 | gr??e.md -> grüße.md |
| nextcloud-notes-1205 | B | 12906 | nextcloud:20.0.9 + Notes 4.0.4 | # Test.md -> Test.md |
| lespas-174 | B | 12907 | nextcloud:29.0.4 | getlastmodified ~now -> 2024-06-08T12:10 |
| paperless-mobile-120 | B | 12908 | paperless-ngx:1.12.2 | title 29 -> Kassenbon_2023-02-23_05.29 |
| invoiceninja-663 | B | 12909 | invoiceninja:5.10.4 + mariadb:11.4 | payment_type_id Cash -> empty/null |
| k9-1250 | B | 12910,12911,12912 | dovecot + roundcube + mailpit | \Answered absent -> present |
| waterfly-779 | B | 12913 | fireflyiii/core:version-6.6.2 | date UTC wall (2h early) -> Europe/Oslo +02:00 |
| kitshn-338 | B | 12914 | recipes:2.5.3 + postgres:16-alpine | food oil/unit olive -> olive oil/tbsp |
| piwigo-139 | B | 12915 | linuxserver/piwigo:13.3.0 + mariadb | 1 of 3 tags -> all 3 tags |
| piwigo-166 | B | 12916 | linuxserver/piwigo:13.3.0 + mariadb | EXIF missing -> seeded EXIF present |
| k9-954 | B | 12917,12918,12919 | dovecot + roundcube + mailpit | attachment absent -> present |
| shiori-53 | B | 12920 | shiori:v1.8.0 | title = URL -> Example Domain |

Pattern: batch8 (case.json compose/health/app_script/web_script repo-root
relative under batch9/). Packs copied from merged, ports renumbered
everywhere except verbatim bug-report.txt (untouched, old ports inside);
compose secret assignments normalized to made-up env defaults, YAML parses
17/17, no :latest, no APK files. kitshn-338 apk-before/after.md renamed
.txt; docker/seed.md added where absent (nextcloud-notes-1104, kitshn-338);
notes-1205/paperless-120/nextcloud-5416 compose admin env completed.
APK url null in case.json where pack had no exact asset URL (do not guess):
talk-5420, lespas-40, notes-1104, deck-204, nextcloud-5416, notes-1205,
lespas-174, paperless-120, waterfly-779, kitshn-338, piwigo-139, shiori-53.

Arms: MODE=explore one buggy arm + website seed/login/DOM dumps; full =
buggy x3, fixed x3, second-route (buggy, alt route/order where coded),
website x1. Every screen/step dumps UI/DOM + screenshot to EVIDENCE_DIR;
`*-before-save` / `*-after-save` naming on every save (app + web). API
seed/check in each prove_ script (reset/delete prior object per arm, raw
responses printed, seed gates raise/print instead of UI-only proof).
Made-up accounts only (common.py defaults / env override); tokens in
memory, never printed. Companions via COMPANION_APK: Nextcloud Files SSO
(notes-1104, deck-204, notes-1205), Firefox (shiori-53). All 39 harness
.py compile (py_compile); nothing executed.

Explore-lock risks (named, not hidden): Talk spreed install/version +
mention-suggestion labels, visible mention-drop; LesPas-40 remote root +
unhide labels; Immich fixed-app vs older-server pairing, no-Done rule;
Notes server-app occ pins (3.6.4/4.0.4) + Files SSO era; Deck 0.6.4
tarball, TZ=UTC, time-picker shape; NC-5416 unicode typing + template
route on stock NC18 + PR-in-3.11.0; LesPas-174 EXIF-absent fixture,
picker/move labels, web mtime; Paperless share-intent route + visible
title + dart:io cleartext; InvoiceNinja company/admin seed + React-only
oracle; K-9 Dovecot plain-auth config, old/new account-setup labels,
Roundcube oracles, draft >128KiB + default fetch limit; Waterfly-779
HARD gate buggy-beta/first-fixed APK pair unverified + fixed summer clock
+ PAT creation; kitshn cleartext/APK pair; Piwigo installer/admin seed,
album/tag seed ids, EXIF fixture (166 placeholder JPEG must be replaced),
metadata-setting ON, linuxserver image; Shiori account-seed route +
Firefox share + example.com egress.
Nothing downloaded/run/emulated/Docker-started/posted/pushed in prep.
Secret scan: see SECRET-SCAN.md.
