# nextcloud-notes-935 — HOLD (R2 sliceA, tier A claimed/floor B) — NOT YET RUN
- Issue https://github.com/nextcloud/notes-android/issues/935 (2020-08-06, closed 2021-01-10, reporter kamni NONE, labels bug/good first issue). Verbatim 516w incl template ~260w substantive; app version blank (F-Droid, era 2.16.7-2.17.1), server unstated.
- Bug: manually-set title "Foo Bar" overwritten by first line "This is a note" on edit/exit/save, repeatedly; web-created/web-fixed notes unaffected; reporter explicit web behaviour correct (title independent of first line).
- Wrong server data: saved title/filename = first line, not manual title. API/WebDAV visible. Deterministic per report.
- Actions: report journey long (new, set title, type body, re-edit title, exit, fix in reading mode, re-enter edit, edit body). Honest post-sign-in floor ~10, ceiling 12+ depending title-dialog taps; recount at device, do not claim A yet.
- Cap Notes: 1104 ready + 1205 ready-B (this slice) + 935 = 3/3 if kept.
## HOLD gates
1. No linked fix found: PR search `935` returned only unrelated 2026 deps PR; closed 2021-01-10 between 2.19.0 (2021-01-09) and 3.0.0 (2021-01-12) archive dates — first-fixed unknown, comments not retrieved (GitHub core API 403, stopped).
2. Buggy version/server unstated: pair + Docker pin cannot be pinned without inference (NC18/19-era guess NOT made).
3. Cleartext/SSO/x86_64 pair unverified (same Files-SSO route as 1104 expected).
## Neutral goal
Create note, set title "Foo Bar", body first line "This is a note", exit/save, reopen and edit body; title must stay "Foo Bar" on server.
Status NOT YET RUN screening only.

## R-merge2 audit 2026-12-22
Merged verdict HOLD; see AUDIT.md. Screening only, NOT PROVEN, nothing downloaded/run/posted/pushed/PC-written.


## CONTINUE-3D attempt 2026-12-25
CONTINUE-3D attempt despite Notes cap/label. Pair adjacent 3.0.0/3.0.1, fix explicit in 3.0.1 changelog for #935. NC31.0.8 + Notes server app via occ; Files SSO companion. Steps incl login ~12 pack, verify locked. Website early: Notes web create+rename to Foo Bar must save title Foo Bar.
Wrong {'title': 'This is a note'} Right {'title': 'Foo Bar'}
