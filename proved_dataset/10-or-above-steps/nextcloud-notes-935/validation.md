# Validation — ROUTE-DEPENDENT

- Case: nextcloud-notes-935
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51752217206
- Pair: buggy 3.0.0 (it.niedermann.owncloud.notes_3000000.apk), fixed 3.0.1 (3000001; changelog fixes #935 manually-set title override)
- Counts: buggy wrong 3/3 (title "This is a note"), fixed right 3/3 (title "Foo Bar"), website right true (body in page True), second route after {"title": "Foo Bar"} (body-first then edit title is NOT wrong in buggy, hence ROUTE-DEPENDENT, not counted proven)
- Verified steps incl login: 15 (type server, type user, type password, tap Log in, tap Grant, tap account, tap Allow, tap New note, tap More options, tap Edit title, type Foo Bar, tap SAVE, tap body, type This is a note, back/save) — 15-or-below band, 10-or-above folder.
- Evidence: verdict.json + evidence/ in this folder; full screenshots/UI dumps in workflow artifact.
