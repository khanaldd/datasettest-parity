# owncloud-1842 — READY-B (X1 resolution) — NOT YET RUN, NOT PROVEN
- Issue: https://github.com/owncloud/android/issues/1842 (2016-11-30, closed 2017-01-11, reporter marcos-guerrero, association NONE)
- Verbatim bug-report.txt 176w body (194w incl. source header). App 2.1.2, server 9.1.1.
  Public-link password `Hello&World` sent unencoded in OCS share update: server stores
  `Hello`; `Hello%20World` stored as `Hello World`. Desktop client encodes correctly (report).
- Fix: PR #1869 "Encode properly the password" merged 2017-01-11. First-fixed 2.3.0
  (2017-03-12) by archive chronology (2.2.0 2016-12-25 predates fix; V1 closed).
- Tier B, ~7-8 honest post-sign-in actions (verify-edit excluded from floor):
  open seeded folder, long-press file, Share, create public link, enable password,
  type `Hello&World`, confirm/save link. Readback excluded.
- Cap: ownCloud READY 4222 (A) + this = 2/3 tracked (2524 REJECT). Dedupe: merged HOLD-B row 118, same case, promotion only.

## Gates closed X1 (2026-12-22, screening only)
1. Website-correct CLOSED by exact-tag source (owncloud/core v9.1.1, read via GitHub API):
   - core/js/sharedialoglinkshareview.js:166-186 onPasswordEntered reads $input.val()
     verbatim and calls model.saveLinkShare({password: password}).
   - core/js/shareitemmodel.js:110-140 saveLinkShare -> updateShare (existing link) or
     addShare (new link); :176-180 addShare $.ajax POST data: attributes (object);
     :205-209 updateShare $.ajax PUT data: attrs (object).
   - Password is passed as a jQuery data-object value, not string-concatenated into a
     form body, so jQuery $.param form-encodes `&` as %26; server receives full
     `Hello&World`. Contrast Android bug: manual unencoded parameter (report + PR #1869).
   - Seed/prove gate retained: web arm must accept only full password, reject `Hello`.
2. F-Droid archive pair CLOSED to READY precedent:
   - Archive listing rechecked 2026-12-22 https://apt.izzysoft.de/fdroid/index/apk/com.owncloud.android?repo=archive
     single entry each: 2.1.2 (2016-09-29), 2.2.0 (2016-12-25), 2.3.0 (2017-03-12).
   - Exact-tag manifests (W1): 2.1.2 vc20100200, 2.3.0 vc20300000, targetSdk 24 both,
     no networkSecurityConfig / usesCleartextTraffic, no abiFilters/splits in build.gradle.
     => cleartext http://10.0.2.2 permitted both arms (exact tags); universal single APK,
     x86_64 screening argument as in capy-983/grocy-731/lespas-174 READY precedent.
   - Archive filename by standard F-Droid archive naming <package>_<versionCode>.apk
     (evidenced in merged packs org.tasks_534.apk, com.invoiceninja.app_123.apk):
     com.owncloud.android_20100200.apk -> com.owncloud.android_20300000.apk.
   - Size/sha256/signer/native-lib ABI: verify at approved download-list stage
     (lespas-174 READY-B precedent: size/signer/ABI TBD at approved download).
     Listing exposes none for old versions; not fabricated. Nothing downloaded.

## Neutral goal
Share file "parity-share-1842.txt" by public link protected with password "Hello&World".

## Website steps
Same server web UI (ownCloud 9.1.1): share same file, create public link, enable
password protection, set password "Hello&World"; expect only full password authenticates.

## Saved-data expectation
API/auth-visible via public-link auth: right = `Hello&World` accepted, `Hello` rejected.
Wrong (buggy) = `Hello` accepted, full rejected. Deterministic encoding bug.

## Docker / prove gates (seed, not screening blockers)
- owncloud/server:9.1.1 exact reported server (tag verified at earlier screening),
  127.0.0.1:12709 -> 8080 draft-verify internal port + 9.1.1-era env/seed route at seed;
  emulator http://10.0.2.2:12709. NOTE merged pack port was 9569; parent renumber at merge.
- Made-up account only, seed parity-share-1842.txt, sharing API enabled, password
  policy allows &. APK list + Samarg OK before any download. Fresh installs each arm.
Status: READY-B ready-to-prove, NOT-YET-RUN, proven 0. Screening only:
nothing downloaded/run/emulated/Docker-started/posted/pushed/PC-written.
