# nextcloud-talk-2280 — sharing same-named picture overwrites earlier file in chat
- Status: READY (ready-to-prove, prove-gates below; G1 2026-12-22). Screening only, NOT reproduced, NOT proven.
- Issue: https://github.com/nextcloud/talk-android/issues/2280 opened 2022-08-06. Report: verbatim in bug-report.txt, 219 words body (~130 core steps/expected/actual).
- Fix evidence: PR #2351 (maintainer comment 'fixed with PR #2351', 2022-09-19); milestone 15.0.0; auto-rename on conflict, same behaviour as Talk web (spreed) per maintainer 2022-10-12
- Before: Talk Android 14.1.0 (reported). After: Talk Android 15.0.0 (first release with milestone fix; verify no 14.1.x backport at prove time).
- Server: Nextcloud 24.3 + Talk/spreed 14.0.3 (reported); GATE: app 15.0.0 vs spreed 14 compat, or seed spreed 15/NC25 and check 14.1.0 still connects. Docker port 127.0.0.1:12407 (draft compose, tag verify at prove time).
- Action count: 15 genuine post-sign-in (create group conversation + 2 messages + 2 same-name attachments; login/setup/readback excluded)
- Cleartext http://10.0.2.2: UNVERIFIED at v14.1.0/v15.0.0 (merged talk-4248 verified v20 tags only; raw fetch failed 2026-12-22, not repeated) - gate
- x86_64: universal GitHub APKs 14.1.0.apk (58,415,754 B) / 15.0.0.apk (58,893,759 B); x86_64 native libs verify at download
- Cap: Talk 2/3 (4248 READY + this)
- NOT reproduced. Screening only: no download/emulator/Docker run/post/push.

## App steps
1. Tap + / new conversation
2. Choose group conversation
3. Type name 'Timetable Parity2280'
4. Add participant bob (search + select)
5. Tap create/open conversation
6. Type message 'Monday timetable'
7. Tap send
8. Tap attach/upload
9. Pick timetable.png (version A)
10. Confirm/send attachment
11. Type message 'Tuesday timetable'
12. Tap send
13. Tap attach/upload again
14. Pick timetable.png (version B, same filename, different content) <-- BUG STEP: buggy app overwrites version A file on server
15. Confirm/send attachment

## Website steps (same task, roughly same order)
1. Create group conversation 'Timetable Parity2280' with bob
2. Send 'Monday timetable' + upload timetable.png A
3. Send 'Tuesday timetable' + upload timetable.png B (same name)
4. Web auto-renames B; A unchanged (maintainer-confirmed spreed behaviour)

## Saved data
Buggy: Single server file timetable.png with content B; first chat message now displays B (A overwritten)
Correct (fixed app + website): Two files (timetable.png=A, renamed copy=B); each message shows its own picture

## Neutral goal (no failure hint)
Create a group conversation 'Timetable Parity2280' with bob. Send 'Monday timetable' with the first timetable.png attached, then send 'Tuesday timetable' with the second timetable.png attached.

## Resolution G1 (2026-12-22, screening only, NOT PROVEN)
- Verdict: **READY (ready-to-prove)**. Words 219 body, honest actions 15 (participant search+select counted as 1, so 16-17 unmerged; login/setup/readback excluded, second same-name attachment is bug trigger not repeat padding), port 12407, cap Talk 2/3.
- Cleartext: v15.0.0 exact `network_security_config.xml` base-config cleartextTrafficPermitted="true" https://github.com/nextcloud/talk-android/blob/v15.0.0/app/src/main/res/xml/network_security_config.xml ; manifests at v14.1.0 and v15.0.0 both android:networkSecurityConfig="@xml/network_security_config", no usesCleartextTraffic (blob URLs in RESOLUTION-G1.md). v14.1.0 config file exists at tag (raw fetch HTTP 200) but content extraction failed and was not repeated; bracketed by v15 exact + v20 verified in talk-4248. Gate: confirm extracted config=true in both APKs pre-run => http://10.0.2.2:12407 expected.
- APK/x86_64: GitHub universal 14.1.0.apk 58,415,754 B / 15.0.0.apk 58,893,759 B (F5); gradle at both tags: no abiFilters/splits, versionCodes 140010090/150000090, generic+gplay applicationId com.nextcloud.talk2. F-Droid archive does NOT list 14.x/15.x (jumps 17.0.0 to 13.0.0); newest archive ABIs arm64-v8a, armeabi-v7a, x86, x86_64 https://apt.izzysoft.de/fdroid/index/apk/com.nextcloud.talk2?repo=archive . Gate: unzip -l lib/x86_64/* in both GitHub APKs + signer match/fresh install at approved download; if no x86_64 libs, downgrade HOLD.
- Server compat: primary reported NC 24.0.3 (reporter '24.3') + spreed 14.0.3, compose corrected to nextcloud:24.0.3-apache (verify tag on registry). App 15.0.0 release notes gate only polls/expiring-messages/link-previews on 'Talk 15 required on server', chat/upload not gated https://github.com/nextcloud/talk-android/releases/tag/v15.0.0 . Gate: app15 sign-in/chat/upload vs spreed14; fallback NC25/spreed15 with app14.1.0 connect gate. Record spreed version installed at seed.
- Fix/website: PR #2351 'direct video upload + chunked upload', maintainer 'fixed with #2351' + web auto-rename parity comment on issue. Gate: buggy in-app attach route must overwrite 3/3 (reporter used share-intent; if in-app route renames/dialogs in buggy, use share-intent route, same bug/fix, recount then).
- Saved data via WebDAV PROPFIND/GET Talk folder: buggy 1 file content B, fixed+web 2 files A preserved + renamed B.
