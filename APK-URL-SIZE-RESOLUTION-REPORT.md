# APK url/size null resolution — cases/*/case.json

Date (UTC): 2026-12-23. Scope: `~/workspace/parity-prove-github/cases/*/case.json` (82 cases) only; batch*/cases-next copies not touched.

## Result
- Before: 18 cases / 36 buggy+fixed slots had null `url` and/or `size_bytes` (34 null urls + 25 null sizes = 59 null fields). Companion APK slots had no nulls.
- After: **0 null APK url/size in all 82 cases** (172 slots incl. 8 companions). Filled 34 urls + 25 sizes; no existing non-null value was changed (all pre-existing urls/sizes matched the resolved values exactly).
- **Unresolved APK slots: none.**
- Verification: HEAD request (`curl -sIL`, no APK body downloaded) on all 36 resolved urls on 2026-12-23: final HTTP 200 and `Content-Length` byte-for-byte equal to the filled `size_bytes` in 36/36.

## Sources
Pack `apk-before.txt`/`apk-after.txt` in each case folder and the merged `~/workspace/parity-new-bugs-merged/APK-DOWNLOAD-LIST.md` mostly state URL/size UNKNOWN for these 18 cases. The merged list header (AY rebuild, lines 3-4) supersedes those UNKNOWN cells with the AW5 resolution table `~/workspace/parity-new-bugs-staging-AW5/REBUILD-AW5.md` (48 URL + 44 size resolutions, metadata/HEAD only), which is where the exact values below come from; pack/merged stated asset names, tags and sizes were cross-checked against it (e.g. kashcal-292, nextcloud-5416/7925, paperless-mobile-120/303, piwigo-139 asset+size; kitshn-338 and waterfly-779 sizes in merged rows; tasks-1407 urls in pack). GitHub urls follow AW5's stated pattern `https://github.com/<repo>/releases/download/<tag>/<asset>`; F-Droid urls are `https://f-droid.org/archive/<file>`. Every constructed url was then HEAD-verified above, so none rests on pattern alone.

## Filled values (all HEAD 200, Content-Length = size_bytes)

| Case | Arm | Version (case.json, unchanged) | size_bytes | URL |
|---|---|---|---:|---|
| jtx-1366 | buggy_apk | 2.07.03.ose (candidate, reported beta/gplay) | 10,119,102 | https://f-droid.org/archive/at.techbee.jtx_207030008.apk |
| jtx-1366 | fixed_apk | 2.07.07.ose (candidate, unverified) | 10,246,246 | https://f-droid.org/archive/at.techbee.jtx_207070006.apk |
| jtx-1583 | buggy_apk | 2.09.01.ose (candidate) | 11,020,308 | https://f-droid.org/archive/at.techbee.jtx_209010003.apk |
| jtx-1583 | fixed_apk | 2.10.01.ose (candidate, unverified) | 11,543,765 | https://f-droid.org/archive/at.techbee.jtx_210010011.apk |
| kashcal-292 | buggy_apk | 2026.07.06 | 10,775,780 | https://github.com/KashCal/KashCal/releases/download/v2026.07.06/KashCal-2026.07.06-release.apk |
| kashcal-292 | fixed_apk | 2026.07.11 | 10,829,465 | https://github.com/KashCal/KashCal/releases/download/v2026.07.11/KashCal-2026.07.11-release.apk |
| kitshn-338 | buggy_apk | 2.0.4 | 7,863,071 | https://github.com/kitshn-app/kitshn/releases/download/v2.0.4/android-release.apk |
| kitshn-338 | fixed_apk | 2.0.5 | 7,903,239 | https://github.com/kitshn-app/kitshn/releases/download/v2.0.5/android-release.apk |
| lespas-174 | buggy_apk | 2.9.10 | 44,571,945 | https://f-droid.org/archive/site.leos.apps.lespas_99.apk |
| lespas-174 | fixed_apk | 2.9.11 | 46,557,820 | https://f-droid.org/archive/site.leos.apps.lespas_100.apk |
| lespas-40 | buggy_apk | 2.4.5 | 33,014,315 | https://f-droid.org/archive/site.leos.apps.lespas_45.apk |
| lespas-40 | fixed_apk | 2.4.6 | 33,026,603 | https://f-droid.org/archive/site.leos.apps.lespas_46.apk |
| nextcloud-5416 | buggy_apk | 3.10.1 | 16,454,013 | https://github.com/nextcloud/android/releases/download/stable-3.10.1/nextcloud-30100190.apk |
| nextcloud-5416 | fixed_apk | 3.11.0 | 16,568,045 | https://github.com/nextcloud/android/releases/download/stable-3.11.0/nextcloud-30110090.apk |
| nextcloud-7925 | buggy_apk | 3.15.0 | 19,001,255 | https://github.com/nextcloud/android/releases/download/stable-3.15.0/nextcloud-30150090.apk |
| nextcloud-7925 | fixed_apk | 3.15.1 | 19,099,303 | https://github.com/nextcloud/android/releases/download/stable-3.15.1/nextcloud-30150190.apk |
| nextcloud-deck-204 | buggy_apk | 0.0.12 | 4,235,928 | https://f-droid.org/archive/it.niedermann.nextcloud.deck_12.apk |
| nextcloud-deck-204 | fixed_apk | 0.0.15 | 4,322,643 | https://f-droid.org/archive/it.niedermann.nextcloud.deck_15.apk |
| nextcloud-notes-1104 | buggy_apk | 3.2.2 | 7,148,488 | https://f-droid.org/archive/it.niedermann.owncloud.notes_3002002.apk |
| nextcloud-notes-1104 | fixed_apk | 3.4.1 | 7,034,112 | https://f-droid.org/archive/it.niedermann.owncloud.notes_3004001.apk |
| nextcloud-notes-1205 | buggy_apk | 3.4.1 | 7,034,112 | https://f-droid.org/archive/it.niedermann.owncloud.notes_3004001.apk |
| nextcloud-notes-1205 | fixed_apk | 3.4.2 | 7,052,721 | https://f-droid.org/archive/it.niedermann.owncloud.notes_3004002.apk |
| nextcloud-talk-5420 | buggy_apk | 25.0.1 | 163,528,235 | https://github.com/nextcloud/talk-android/releases/download/v25.0.1/nextcloud-talk-25.0.1.apk |
| nextcloud-talk-5420 | fixed_apk | 25.1.0 | 158,385,413 | https://github.com/nextcloud/talk-android/releases/download/25.1.0/nextcloud-talk-generic-250010090.apk |
| paperless-mobile-120 | buggy_apk | 2.0.6 | 56,704,886 | https://github.com/astubenbord/paperless-mobile/releases/download/v2.0.6/app-x86_64-release.apk |
| paperless-mobile-120 | fixed_apk | 2.0.8 | 57,016,859 | https://github.com/astubenbord/paperless-mobile/releases/download/v2.0.8/app-x86_64-release.apk |
| paperless-mobile-303 | buggy_apk | 3.1.1 | 46,538,638 | https://github.com/astubenbord/paperless-mobile/releases/download/v3.1.1/app-x86_64-release.apk |
| paperless-mobile-303 | fixed_apk | 3.1.4 | 43,153,565 | https://github.com/astubenbord/paperless-mobile/releases/download/v3.1.4/app-x86_64-release.apk |
| piwigo-139 | buggy_apk | v2.0.0-beta | 24,722,663 | https://github.com/Piwigo/piwigo-flutter-app/releases/download/v2.0.0-beta/app-release.apk |
| piwigo-139 | fixed_apk | v2.0.1-beta | 25,717,018 | https://github.com/Piwigo/piwigo-flutter-app/releases/download/v2.0.1-beta/app-release.apk |
| shiori-53 | buggy_apk | v1.52.03 | 3,297,928 | https://github.com/DesarrolloAntonio/Shiori-Android-Client/releases/download/v1.52.03/Shiori.v1.52.03.apk |
| shiori-53 | fixed_apk | v1.53.01 | 4,090,404 | https://github.com/DesarrolloAntonio/Shiori-Android-Client/releases/download/v1.53.01/Shiori.v1.53.01.apk |
| tasks-1407 | buggy_apk | 12.7 | 27,361,416 | https://ftp.agdsn.de/fdroid/archive/org.tasks_120700.apk |
| tasks-1407 | fixed_apk | 12.7.1 | 27,361,416 | https://ftp.agdsn.de/fdroid/archive/org.tasks_120701.apk |
| waterfly-779 | buggy_apk | 1.2.0-beta.4+607 | 36,498,558 | https://github.com/dreautall/waterfly-iii/releases/download/v1.2.0-beta.4/app-x86_64-release.apk |
| waterfly-779 | fixed_apk | UNKNOWN first-fixed (1.2.0/1.2.1 candidate) | 37,058,690 | https://github.com/dreautall/waterfly-iii/releases/download/v1.2.0/app-x86_64-release.apk |

## Caveats carried (not changed by this fill)
- nextcloud-talk-5420: AW5 signer/channel flag — buggy uses GitHub generic asset (pack said F-Droid archive), fixed tag is `25.1.0` (no `v`) generic; verify same signer at download, never mix gplay.
- waterfly-779 fixed: version label in case.json still says `UNKNOWN first-fixed (1.2.0/1.2.1 candidate)`; filled url is v1.2.0 stable x86_64, whose size 37,058,690 B matches the merged-list size exactly (AW5 first-fixed candidate confirmation). Version label left for parent to update if desired.
- jtx-1366/jtx-1583: version labels still say candidate/unverified; urls are the F-Droid `.ose` archive assets from AW5 (pack channel kept; GitHub jtxBoard assets not credited, different signer risk).
- tasks-1407: both arms 27,361,416 B (duplicate-size flag) on the pack-stated ftp.agdsn.de mirror; verify hashes differ at download.
- nextcloud-notes-1104 fixed = nextcloud-notes-1205 buggy = same Notes 3.4.1 file (`it.niedermann.owncloud.notes_3004001.apk`, 7,034,112 B) — dedupe, counted once for downloads.
- SHA-256/signer/x86_64 remain unverified for these files until approved download; HEAD content-length proves existence+size only, not signer/ABI. Nothing was downloaded (HEAD only), run, or pushed.

## Out of scope, untouched
7 non-APK null fields remain in case.json files (wrong/right oracle fields, not APK url/size): komelia-105 `/wrong/book2_read_progress`, nextcloud-deck-1887 `/wrong/color`, paperless-mobile-303 `/wrong/owner`, qbitcontroller-254 `/wrong/layout`, vicu-98 `/wrong/due_time`, waterfly-795 `/wrong/budget_name`, wger-990 `/right/rir`.
