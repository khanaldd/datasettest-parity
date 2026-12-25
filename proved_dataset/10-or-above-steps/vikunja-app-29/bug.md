# vikunja-app-29 — Select-all delete keeps list description text
- Status: CONTINUE-3E prove attempt, NOT PROVEN until CI verdict.
- Issue: https://github.com/go-vikunja/app/issues/29 (verbatim in bug-report.txt)
- Fix: PR #32 merged 2026-12-21 (prosemirror-view bump); first release containing it v1.0.0-beta.3 (2026-12-24, compare ahead 19 behind 0). Buggy v1.0.0-beta.2 (reported). Both official x86_64 APKs; beta-only pair attempted per parent direction.
- Server: vikunja/vikunja:2.9.1 Docker, port 13041. Cleartext permitted at buggy tag (network_security_config).
- Determinism: AOSP keyboard delete triggers per PR; pin emulator keyboard, explore first.

## Neutral goal
Create task "Parity Vikunja 29" in Parity Project with a bulleted description list item "Parity list item", save, reopen, open description, select all, delete, save. Final description should be empty.

## Steps incl login (estimate 15-17, verify locked)
Type server URL, tap connect/next, type username, type password, tap login (4-5); open project, new task, type title, open description, list toggle, type item, save, reopen task, open description, long-tap Select All, delete/back, save (10-12).

## Saved data
GET /api/v1/tasks/{id} description: wrong = list text retained; right = empty/no text. Website: same task in Vikunja web editor.
