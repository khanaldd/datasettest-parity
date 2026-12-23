# RESOLUTION-AC1 — hold resolution (2026-12-22, screening only, NOT PROVEN)

Baseline merged (not edited): 177 = READY-A24 + READY-B32 = 56 / HOLD23 / REJECT98, proven0.
AC1 verdicts: **1 promote (piwigo-139 HOLD->READY-B), 4 reject (moneybuster-81, piwigo-61, odk-7126, wger-790 HOLD->REJECT), 0 hold.**
If coordinator merges all: **177 = READY-A24 + READY-B33 = 57 ready-to-prove / HOLD18 / REJECT102, proven0.**
Delta: ready +1 (B only), HOLD -5, REJECT +4. A-only gap to 50 stays **26**; A+B exceeds 50 by 7.
Alternative not counted: if parent tiers piwigo-139 by ceiling14 instead of floor11, A25+B32=57, A-gap25.
Nothing downloaded/run/emulated/Docker-started/posted/pushed/PC-written. No waiver assumed.
GitLab: one spaced retry fetch of moneybuster issue was policy-blocked by the fetch service (not a 429);
not retried or evaded. No rate-limit evasion anywhere.

## moneybuster-81 — REJECT (70w short-flagged, 12nom/10floor, port9820)
- Fatal class: blocked/missing-option, not silent wrong-save. Report (pack verbatim,
  https://gitlab.com/eneiluj/moneybuster/-/issues/81 ): payment-mode field offers only
  "no payment mode" instead of cash/credit-card/etc. Goal value (credit card) is visibly
  unenterable in the buggy app pre-save; agent cannot perform the neutral goal and sees the
  mismatch before saving. Same class as merged nextcloud-tables-14 REJECT (blocked-input).
  Task gate excludes missing-blocked cases.
- Recount: nominal12 includes optional category+comment; floor10. Not tier A in any case.
- Still unverified after spaced retry: app-only fix linkage/commit for #81, exact buggy
  version (report states no version; 0.1.13 and 0.1.14 both dated 2021-10-09, issue same day),
  first-fixed, exact-tag cleartext http://10.0.2.2:9820, exact APK sizes/signer/x86_64.
  F-Droid archive listing confirms only existence/dates: 0.1.14 (2021-10-09),
  0.1.15 (2021-11-22), no exact-version ABI/size shown:
  https://apt.izzysoft.de/fdroid/index/apk/net.eneiluj.moneybuster?repo=archive
  Current F-Droid listing shows x86_64 for current builds only, not the exact pair:
  https://f-droid.org/packages/net.eneiluj.moneybuster/
- Website oracle itself is fine (Cospend web bill form has Payment mode/Category/Comment:
  https://howto.disroot.org/en/tutorials/cloud/apps/cospend ) and API field paymentmodeid
  is plausible, but that does not cure blocked-input + unverified pair/fix/cleartext.
- Cap/dedupe were not the blockers (existing dataset 1/3; merged 0.1.16 pack reject-tracked).
- Reject is final under current gates; resurrect only if parent reclassifies missing-option
  as wrong-save AND fix/pair/cleartext evidence is retrieved.

## piwigo-139 — PROMOTE READY-B (26w short-flagged clear, floor11/ceiling14, port9840)
- Verbatim user report, short but steps clear (flag stays): adding multiple tags on upload
  saves only one tag; Stable and Beta; server v13.3.0; plugins Colored Tags/Tag groups.
  Maintainer: "This will be fixed in 2.0.1"; reporter 2023-02-15: "I tested and it works!"
  https://github.com/Piwigo/piwigo-flutter-app/issues/139
- Channel resolved: use adjacent beta pair the reporter confirmed fixed —
  buggy v2.0.0-beta app-release.apk 24,722,663B -> fixed v2.0.1-beta 25,717,018B
  (official GitHub assets, pack metadata, NOT downloaded; beta-buggy precedent keepit-22).
  Stable v1.2.1->v2.1.0 alternative not needed. Fix commit 70e8fad/f607a80 (pack).
  Cleartext usesCleartextTraffic=true exact at both beta tags (pack); plain
  http://10.0.2.2:12915. x86_64 libflutter + signer = download-approval prove gate
  (Flutter universal, no abiFilters; same gate as other READY packs).
- Wrong server-saved data API-visible: uploaded image has 1 of 3 tags vs all 3
  (ws.php pwg.images.getInfo tags[]). Website same task: Piwigo web admin upload
  (Admin > Photos > Add > Web Form) with same album/tags saves all tags; web upload
  form/tags/privacy are core Piwigo functions (pack + https://gofoss.net/photo-gallery/ ).
- Plugin determinism closed as seed spec, not blocker: seed exactly as reported
  (Colored Tags + Tag groups on 13.3.0) for all three arms; plugin-free variant may be
  tried first at prove, but reported-config seed is the deterministic baseline.
  If neither reproduces buggy 1-tag save, demote at prove — not proven now.
- Docker pinned: linuxserver/piwigo:13.3.0 digest-pinned + mariadb:10.6.12 digest-pinned
  (pack compose, NOT run). Community-image objection resolved by precedent: READY
  grocy-731/tremotesf-53/qbitcontroller-108 use pinned linuxserver images; official
  piwigo/piwigo has no 13.3.0 tag (pack; https://hub.docker.com/r/linuxserver/piwigo ).
- Recount floor11/ceiling14: core open album, FAB, upload-from-gallery, pick image,
  confirm, enter name, open tags, select tag1/2/3, confirm tags, upload = 11 floor
  (description+privacy optional, excluded from floor; +confirm/privacy variants = 14 ceiling).
  Tier B by floor, not A. Cap Piwigo ready 1/3 after promotion. Dedupe clean vs MASTER-INDEX.

## piwigo-61 — REJECT (108w, floor9-11/ceiling16, port9841)
- Reporter comment (issue page) narrows determinism fatally: "the issue occurs on
  Android 10 emulator, but not on an Android 11 emulator", attributed to images_picker
  dependency. Modern Parity emulator reproducibility is therefore contradicted by the
  reporter, not merely unproven. https://github.com/Piwigo/piwigo-flutter-app/issues/61
- Visible/blocked class: second capture thumbnail already shows first image pre-upload;
  goal second photo is unenterable in buggy app (same blocked-input class as above).
- Pair beta-only v0.0.11.1-beta 27,520,166B -> v0.0.12-beta 25,894,579B (pack), cleartext
  exact true, but era server version unstated (13.3.0/2023 seed vs 2021 app compat unknown),
  emulator camera distinct-capture determinism unresolved.
- Recount: core two camera uploads without optional name/description = 9 floor,
  16 ceiling with all metadata; not honest tier A.
- Wrong-server shape (second image md5 = first) is real, but Android-version +
  visible-blocked gates are fatal under strict rules.

## odk-7126 — REJECT (120w, floor10/ceiling14, port9842)
- QA-reporter gate confirmed, not assumed: dbemke is ODK QA team ("Dominika (@dbemke)"
  QA showcase https://forum.getodk.org/t/how-the-qa-team-ensures-odk-is-reliable/49960 ;
  joined as Junior Tester https://forum.getodk.org/t/introduce-yourself-here/6671?page=65 ).
  Report is a QA regression report (store 2026.1.1 + master + slider branch), not a
  verbatim user report. No waiver granted. Issue:
  https://github.com/getodk/collect/issues/7126
- No-APK gate stands: reported v2026.1.1 has no APK asset (pack); buggy candidate
  v2026.1.2 22,512,886B is inference (forum: 2026.1.2 fixes instance names + draw/annotation
  rotation, not range picker — https://forum.getodk.org/t/odk-collect-v2026-1-prevent-self-intersections-guidance-hints-shown-by-default-and-more/57722 ),
  fixed v2026.3.0 18,934,311B. Cleartext exact true+NSC (pack) does not cure pair inference.
- Central gates unresolved: compose is an unpinned placeholder (pack); production Central
  expects domain/https (session cookie Secure, localhost exception only; app-user QR encodes
  the domain — https://github.com/getodk/central-frontend ), so plain http://10.0.2.2:9842
  app config is unproven. Web-form range widget is a slider, not the Collect spinner+rotation
  task; equivalence unproven (https://docs.getodk.org/web-forms-intro/ ).
- Recount floor10/ceiling14: core open form, select value, choose, OK, edit, rotate,
  change, OK, finalize, send = 10; ceiling14 only by seeding 6 invented required
  questions Q1-Q6 = padding risk. Visible old value after OK caveat also stands.

## wger-790 — REJECT (30w substantive short-flagged, floor14/ceiling20, port9781)
- Server-saved half is proven (AB1): PR794 diff shows pre-fix stringToTime(null)=00:00
  seeded into session controllers and saved via editSession, post-fix stringToTimeNull +
  GymState.startTime/now. Fields time_start/time_end (not datetime_*).
  https://github.com/wger-project/flutter/pull/794.diff
  Issue: https://github.com/wger-project/flutter/issues/790 ; pair 1.8.1 47,066,020B ->
  1.8.2 46,896,449B, cleartext dart:io pattern, Docker wger/server:2.4 digest-pinned (pack).
- Web-oracle half fails on source evidence: wger web training log form is date + exercise
  set rows + Submit, and the separate session-details form is notes / General impression +
  Submit — no time_start/time_end fields, no gym mode:
  https://www.olares.com/docs/use-cases/wger (Log a training session steps 3-6).
  Corroborated by AB merge audit (web session form notes/impression only).
- Therefore website cannot perform the same gym task correctly: it cannot save actual
  start/end times. Web right value would be null preserved, fixed APK right value is
  actual times, buggy is 00:00/00:00 — three distinct values, no exact website oracle.
  "Null preserved" is not website-same-task-correct under strict gates (RESOLUTION-AB).
- Recount floor14/ceiling20 stands, cap wger tracked 3/3 would fill — neither cures oracle.
- Reject final unless parent explicitly waives exact website oracle for null-preserved,
  which would be a new waiver, not assumed here.

## Counts delta for coordinator
- piwigo-139: HOLD-A -> READY-B (floor11), Piwigo cap ready 1/3, port9840 unchanged.
- moneybuster-81, piwigo-61, odk-7126, wger-790: HOLD -> REJECT (ports 9820/9841/9842/9781 freed).
- New totals if merged: 177 = A24+B33=57 / HOLD18 / REJECT102, proven0, A-gap26.
- Coordinator must rebuild INDEX/APK/PROVE if merging (piwigo-139 pair =
  v2.0.0-beta 24,722,663B + v2.0.1-beta 25,717,018B; remove wger-790 from ready-tracked cap).
