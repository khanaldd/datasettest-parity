# Validation — nextcloud-talk-2280

Status: **PROVEN** (full run 51508351917, 2026-12-24).
Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51508351917

## Verdict evidence (server Talk folder files, WebDAV + sha256)
- Buggy Talk 14.1.0: 1 file timetable.png, content = version B (A overwritten), wrong 3/3.
- Fixed Talk 15.0.0: 2 files, A preserved + renamed B, right 3/3.
- Website: 2 files, A preserved + renamed B, right.
- Second route (buggy): 1 file, A overwritten by B (bug also fires).
- Seed note: Talk/ folder pre-created in seed (app share 404s without it;
  website creates it). Companion Nextcloud Files APK included as
  apk/companion.apk in main_dataset/ and 10-or-above-steps/ copies.

## Step verification
Claimed 15. Verified 13 honest post-sign-in actions (conversation seeded;
sign-in/setup/seeding/readback excluded):
1. Tap conversation "Timetable Parity2280"
2. Type "Monday timetable"
3. Tap send
4. Tap attach
5. Tap "Upload from device"
6. Pick timetable.png (version A)
7. Tap YES (send file)
8. Type "Tuesday timetable"
9. Tap send
10. Tap attach
11. Tap "Upload from device"
12. Pick timetable.png (version B, same filename)
13. Tap YES (send file)

Band: 15-or-below-steps (verified 13, tier A floor met, >=10 so also in
10-or-above-steps). Steps not padded.
