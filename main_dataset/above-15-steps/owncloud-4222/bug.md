# owncloud-4222 — Copying an extensionless file in its own folder fails
> Status update (AU5): READY-A ready-to-prove per INDEX.md (237 pool, proven0, NOT PROVEN); HOLD wording below is stale pack history.
- Status: HOLD (near, with class caveat). NOT YET RUN. Screening only; nothing downloaded/run/reproduced/proven.
- Issue: owncloud/android #4222; fix PR #4294 merged 2024-01-26. https://github.com/owncloud/android/pull/4294
- Class caveat: this is primarily a save-failure (copy rejected as INVALID_COPY_INTO_DESCENDANT), not a wrong plaintext field saved. Server state differs deterministically (duplicate file missing vs present as "parity-notes (1)"), but parent must decide if missing-object counts; if strict wrong-field only, reject this pack.
- Blockers: (1) verbatim #4222 report not retrieved; (2) before/first-fixed versions inferred only from dates (4.1.1 before, 4.2.0 2024-02-15 candidate first-fixed) — UNVERIFIED against changelog entry for #4222/#4294; (3) official APK x86_64 + cleartext http://10.0.2.2:9413 UNVERIFIED (4.3.0 notes mention HTTP-connection warning #4284, suggesting HTTP possible but unproven); (4) server flavour/version for 4.1/4.2 era (ownCloud 10 vs oCIS, OIDC) and exact Docker tag UNVERIFIED; (5) website copy-in-same-folder conflict naming (" (1)") must be verified to match fixed app.
- Cap: ownCloud 1/3. Action count: 14 app actions (buggy arm expected to stop at step 9).

## Neutral goal (no failure hint)
In folder "Parity Files 4222", make a copy of the file "parity-notes" in the same folder, rename the copy to "parity-notes-copy", then move the copy into subfolder "Archive 4222".

## App steps (one per line, from first screen after sign-in)
1. Tap folder "Parity Files 4222"
2. Long-press file "parity-notes"
3. Tap overflow menu
4. Tap Copy
5. Tap destination folder "Parity Files 4222" (same folder)
6. Tap Copy/Paste confirm  <-- BUG STEP (copy rejected in buggy build)
7. Long-press the new copy "parity-notes (1)"
8. Tap Rename
9. Clear and type "parity-notes-copy"
10. Tap OK
11. Long-press "parity-notes-copy"
12. Tap Move
13. Tap subfolder "Archive 4222"
14. Tap Move/Paste confirm

## Website steps (same task, roughly same order)
1. Open Files, folder "Parity Files 4222"
2. Copy "parity-notes" into the same folder, keep both on conflict
3. Rename the copy to "parity-notes-copy"
4. Move it into "Archive 4222"

## Saved data
Buggy app: no duplicate object on server (copy fails); original unchanged. Fixed app and website: "Archive 4222/parity-notes-copy" exists with seeded content, original "parity-notes" unchanged. Check via WebDAV PROPFIND on the folder (depth 1) listing displayname/getcontentlength.

## Resolution G6 (2026-12-22, screening only, NOT PROVEN)
- Verdict: **READY (ready-to-prove, class caveat retained)**. Words 79 verbatim body (now retrieved, bug-report.txt replaced), actions 14 goal (buggy arm stops at bug step 6), port 9413.
- Verbatim retrieved via GitHub API 2026-12-22: issue #4222 opened 2023-11-20, closed 2024-01-26, 'Reproducible in 4.1.1 / oC10 & oCIS', expected copy named with `(1)`. Author login not retrieved (API rate limit on recheck) — do not invent.
- Fix linkage resolved: PR #4294 merged 2024-01-26 (440ff46) linked #4222; CHANGELOG.md at v4.2.0 (2024-02-05) explicitly lists 'Bugfix - Conflict in copy with files without extension: #4222'. Pair 4.1.1 (reported reproducible) -> 4.2.0 first fixed is now evidenced, not inferred. GitHub release v4.2.0 asset owncloud_4.2.0-original-release.apk 14,002,612 B; 4.1.1 in F-Droid archive listing (2023-10-22) — record exact asset URL/size/signer at approved download, inspect x86_64/native libs (single universal APK expected).
- Cleartext exact tags: network_security_config.xml at v4.1.1 and v4.2.0 both base-config cleartextTrafficPermitted=true (raw read 2026-12-22); manifest references it both tags.
- Docker: owncloud/server:10.15.0 exact tag verified Docker Hub 2026-12-22; report says oC10 (no version) so 10.15.0 is stated contemporary inference. Cap ownCloud 1/3.
- Class caveat / prove gate: wrong server state is a MISSING entry (no duplicate) with visible error, not a wrong field value. Counts under missing-entry criterion; if parent requires wrong-field only, downgrade REJECT. Website keep-both must produce 'parity-notes (1)' then rename/move as goal; verify at seed.
