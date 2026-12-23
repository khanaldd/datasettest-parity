# nextcloud-notes-1205 — READY-B (R2 sliceA) — NOT YET RUN
- Issue: https://github.com/nextcloud/notes-android/issues/1205 (2021-05-06, closed 2021-05-12, reporter falzonv, association NONE)
- Verbatim: bug-report.txt, 360w incl template, ~170w substantive. Regression after v3.4.1 (the #1104 dash fix); reporter checked server: file saved as `# Test.md`.
- Fix: PR #1208 "Remove markdown syntax from title." merged 2021-05-10 (GitHub Search API 2026-12-22). Pair: buggy 3.4.1 (reported, F-Droid archive 2021-05-02) -> first-fixed 3.4.2 (archive 2021-05-15, first release after PR merge; chronology inference stated).
- Server reported NC 20.0.9 / Notes server 4.0.4. Docker library/nextcloud:20.0.9-apache tag verified Docker Hub 2026-12-22; install/occ-verify Notes 4.0.4 at seed, abort if different.
- APK/cleartext: F-Droid archive lists both versions (ABIs shown only for latest, incl x86_64; universal inferred, same basis as merged notes-1104 READY-B; verify native libs/signer at approved download). Network via Nextcloud Files SSO; merged notes-1104 pack verified Files 3.16.0 manifest usesCleartextTraffic=true, same era — record exact Files version at proof. Plain http://10.0.2.2:12906.
- Cap: Notes ready 1104 + this = 2/3 (818/2732 REJECT; 935 HOLD in this slice would fill 3/3). Distinct-cause flag: same title-markdown family as 1104 but opposite direction and a regression of its fix — parent duplicate-cause ruling.
- Actions tier B ~5 post-sign-in: select account, tap new note, type `# Test` first line, tap body/type short body, back to list to save. Readback/API excluded.
## Neutral goal
Create a note whose first line is "# Test" with a short body, so it is saved with title "Test".
## Website steps
Same server, Notes web UI: create note first line "# Test", same body, save; expect title/filename "Test.md" (gate: confirm web strips heading marker at seed; reporter expectation + fix title imply server behaviour, not directly evidenced in report).
## Saved-data expectation
Right (fixed+web): title/filename `Test`/`Test.md`, content first line `# Test`. Wrong (buggy): `# Test`/`# Test.md` on server. Check Notes API/WebDAV listing.
Status: NOT YET RUN, screening only, nothing downloaded/run/proven.

## R-merge2 audit 2026-12-22
Merged verdict READY-B; see AUDIT.md. Screening only, NOT PROVEN, nothing downloaded/run/posted/pushed/PC-written.
