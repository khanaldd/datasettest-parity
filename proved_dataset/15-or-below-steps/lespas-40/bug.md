# lespas-40 — unhiding album deletes pictures in same-named album
- Status: TIER B READY-TO-PROVE (9 actions). Screening only, NOT reproduced, NOT proven. Confirmed READY-B at M merge audit 2026-12-22 (short-clear precedent).
- Issue: https://github.com/scubajeff/lespas/issues/40 opened 2022-01-22, app 2.4.5; ~120 words incl. template, short flagged.
- Fix: commit f8b072e109ee 2022-01-23 'prevent un-hiding album that has same name already existed in album list, fixes #40'. First fixed 2.4.6 (first tag containing commit; archive dated 2022-01-27).
- Pair: 2.4.5 -> 2.4.6, F-Droid archive site.leos.apps.lespas both listed (archive read 2026-12-22), x86_64 in archive listings; record exact asset/size/signer at approved download.
- Cleartext: usesCleartextTraffic=true + networkSecurityConfig in AndroidManifest.xml at 2.4.5 and 2.4.6 (raw read 2026-12-22) => http://10.0.2.2:12901.
- Server: Nextcloud 23.0.0-apache Docker (tag verified Docker Hub 2026-12-22; contemporary Jan 2022, reporter server unstated). LesPas remote albums are WebDAV folders; seed '.ParityTrip' with photo A and 'ParityTrip' with photo B in the LesPas remote root (record exact root at seed, cf. lespas-105 pack).
- Cap: LesPas 2/3 (lespas-105 READY + this). Different cause (unhide name collision).
- Website arm: Nextcloud web rename '.ParityTrip' -> 'ParityTrip' when 'ParityTrip' exists conflicts/errors and preserves both folders' photos. Fixed app prevents unhide, also preserving photo B (album stays hidden; oracle is photo B survival, stated plainly).

## App steps (post-sign-in, seeded hidden + visible same-name albums)
1. Open remote albums list
2. Show hidden albums (menu/filter, verify label at seed)
3. Long-press '.ParityTrip' album
4. Tap unhide/show album <-- BUG STEP: buggy app overwrites same-named album
5. Confirm if prompted
6. Open 'ParityTrip' album
7. Tap photo B thumbnail if present
8. Back to albums list
9. Pull to refresh / sync

Action count: 9 listed; honest core 6 (1-5 + refresh), steps 6-8 are readback-adjacent — recount at prove, floor 6 tier B either way.

## Website steps
In Nextcloud Files web, rename '.ParityTrip' to 'ParityTrip'; observe conflict, cancel/keep both. Photo B in 'ParityTrip' and photo A in '.ParityTrip' both remain.

## Saved data (WebDAV PROPFIND on remote root + both folders)
- Buggy: 'ParityTrip' photo B gone/overwritten after unhide
- Fixed + website: photo B intact in 'ParityTrip', photo A intact in '.ParityTrip'

## Neutral goal
"Unhide the hidden album '.ParityTrip' so it shows as 'ParityTrip', keeping all existing photos."
