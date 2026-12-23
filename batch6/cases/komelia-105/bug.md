# komelia-105 — Exiting reader on page 1 of a book results in book not being added to "Keep Reading"
- Verdict: **READY-B** O1 (screening only, NOT PROVEN, nothing downloaded/run/posted/pushed/PC-written)
- Issue: https://github.com/Snd-R/Komelia/issues/105 opened 2026-01-13, ~155 words.
- Fix: Closed 2026-01-13 with commit 0e6639cff2950cc7f75a31ecd86ac65753d8266d (prior ledger). First fixed release NOT proven; 0.18.2 (2026-01-18) is candidate, 0.18.1 (2026-01-14) may already contain it. Verify commit containment before download.
- Before: Komelia 0.18.1 (also reported 1.17.0), package io.github.snd_r.komelia, official GitHub/F-Droid. Exact asset/size/signer/x86_64 native libs UNVERIFIED. F-Droid API check 2026-12-22 listed 0.20.0/0.19.3/0.18.5 only in recent window.
- After: Komelia 0.18.2 candidate first-fixed (unproven), package io.github.snd_r.komelia. Exact asset/size/signer/x86_64 UNVERIFIED.
- Server: Komga, version not reported. Contemporary inferred 1.23.6 (current before 1.24.0 on 2026-01-28); Docker gotson/komga:1.23.6 tag existence inferred from later bump records, verify at prove prep.
- Cleartext: Cleartext verified only at 0.18.5 in merged komelia-156 evidence. Exact-tag 0.18.1/0.18.2 cleartext UNVERIFIED - do not borrow.
- Cap: Komelia: existing dataset 109 + merged komelia-156. This would be 3rd if 156 counts, 2nd ready-track if not. Within cap either way; state basis at merge.
- Tier/actions: Tier B, 6 honest post-sign-in actions (draft recount; login/setup/seed/readback excluded). Tier B = 6-11, Tier A = 12+. No https/PR waiver applied.
- Port (draft, loopback only): 127.0.0.1:9548

## Blockers before READY
- first fixed release unproven
- exact-tag cleartext unverified
- x86_64 native libs unverified
- action recount borderline: return-home must count as task step or count falls to 5 (<Tier B floor 6)
- exit-sync determinism 3/3 unproven
- Full verbatim report body capture (see bug-report.txt note).

## App steps
1. Open library
2. Open seeded series
3. Open seeded book
4. Open reader at page 1
5. Exit reader  <-- BUG STEP
6. Return home

## Website steps (same task)
1. Open same series/book in Komga web UI
2. View page 1 in web reader
3. Return home; book is in Keep Reading

## Saved data
Buggy: read progress/status stays not-in-progress (page 0/absent) in Komga API. Correct: in-progress at page 1.

## Neutral goal (no failure hint)
Open the seeded book, view page 1, then return home so it appears in Keep Reading.

## O1 2026-12-22 — corrected route (supersedes App steps above)
Seed series book1=2 pages, book2>=2 pages. 1 Open Library 2 Open series 3 Open book1 detail 4 Tap Read (book1 p1) 5 Next page (book1 p2) 6 Next page switches to book2 p1 [BUG STEP] 7 Exit reader. 7 honest actions tier B.
First-fixed 0.18.1->0.18.2 proven; cleartext exact both; pair universal APK metadata in apk-*.txt; Komga 1.23.6 Docker tag verify-at-seed (429 O1). See ../RESOLUTION-O1.md.
