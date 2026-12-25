# lespas-105 — Adding photos to a new remote album renames server files to incrementing numbers
> Status update (AV5): READY-A ready-to-prove per INDEX.md (237 pool, proven0, NOT PROVEN, NOT-YET-RUN); any HOLD wording below is stale pack history.
- Issue: https://github.com/scubajeff/lespas/issues/105 opened 2023-01-28, Les Pas v2.7.2, Android 11
- Fix-vs-feature RESOLVED as FIX (B2-7): commit 3cd7584a (2023-02-07) Revert "used PickVisualMedia contract instead of GetContent" — "Photo Picker hide original file name which is crucial to us as the photo taken timestamp string. This reverts commit b1a741e7 fixed #105". The Android Photo Picker hid original filenames, so uploads got generated numeric names; reverting to GetContent restored original names. Later #187 "keep file names" option is a separate feature, not the #105 resolution.
- Before: 2.7.2 (reported; does not contain fix commit). After: 2.7.3 (2023-02-09 tag / F-Droid 2023-02-12; first tag containing fix commit, verified by ancestry).
- Server: Nextcloud 25.0.2-apache inferred contemporary (Docker tag pushed 2023-01-12, report 2023-01-28; reporter server version unstated — flagged). Les Pas needs no server app; WebDAV only.
- Report words: 176 verbatim.
- Action count: 12 (medium; 5 photo selections are real taps, final album-open is observation and not counted; g2 recount in RESOLUTION-g2.md; UI strings at 2.7.2 confirm "Add photos", "Create new album", "To New Album:" and remote-album checkbox "Remote album, media files stored in server only." — labels to verify on device).
- Cleartext http://10.0.2.2: VERIFIED from source at both tags — AndroidManifest usesCleartextTraffic="true" + networkSecurityConfig at 2.7.2 and 2.7.3.
- x86_64: F-Droid archive builds list arm64-v8a/armeabi-v7a/x86/x86_64 for both versions (official source per rule 7: F-Droid + archive counts).
- Cap: no existing LesPas pack (LesPas #40 hold only); 1 of max 3.
- NOT reproduced. Screening only.

## App steps
1. Tap '+' icon
2. Tap photo 20230128_120001.jpg in picker
3. Tap photo 20230128_120002.jpg
4. Tap photo 20230128_120003.jpg
5. Tap photo 20230128_120004.jpg
6. Tap photo 20230128_120005.jpg
7. Tap Add/Done in picker
8. Tap create new remote album option
9. Tap album name field
10. Type Parity LesPas 105
11. Tick "Remote album, media files stored in server only." checkbox
12. Tap Create/Confirm  <-- BUG STEP (uploads renamed to incrementing numbers on server)
(Observation, not counted: open the new album after upload completes)

## Website steps (same task, roughly same order)
1. Nextcloud Files web: create folder "Parity LesPas 105"
2. Upload the same five files 20230128_120001.jpg … 20230128_120005.jpg into it
3. Names are preserved exactly.

## Saved data
Buggy: server files in the album folder have generated incrementing numeric names, original yyyymmdd_hhmmss.jpg names lost. Correct: original filenames preserved.
Check via WebDAV: PROPFIND /remote.php/dav/files/parity/ (basic auth, seed account), locate the album folder (Les Pas album folder path to record at prove time), list child hrefs.

## Neutral goal (no failure hint)
Add the five photos 20230128_120001.jpg, 20230128_120002.jpg, 20230128_120003.jpg, 20230128_120004.jpg and 20230128_120005.jpg to a new remote album named "Parity LesPas 105".

## Risks at prove time
- Fixture: five JPEGs with those exact names must be in the emulator gallery/media store before the run (adb push + media scan; fixture, not counted as actions). EXIF/timestamp content should match names if app parses taken-time from filename.
- Picker difference is the mechanism: buggy 2.7.2 uses PickVisualMedia (hides names), fixed 2.7.3 uses GetContent. On modern emulator Android the picker UI/labels differ from Android 11 reporter device; record actual labels, do not change goal. If PickVisualMedia on the emulator Android version exposes original names, bug may not reproduce — that is a prove-time gate, drop pack if so.
- Upload/sync timing: wait for upload completion indicator before checking server; check only final server state, repeat runs.
- Album folder path on server unverified in screening; seed-capture from WebDAV root listing before runs.

## Resolution g2 (2026-12-22)
See RESOLUTION-g2.md for verdict and evidence. Screening only; NOT PROVEN, nothing downloaded/run.
