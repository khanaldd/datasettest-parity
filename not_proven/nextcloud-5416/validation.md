# Validation — nextcloud-5416: NOT_PROVEN (buggy clean-blocked, no wrong saved data)

Verdict 2026-12-25 (CONTINUE-2F-RETRY): **NOT_PROVEN**. The buggy app
does not save a corrupted filename on the era server; the create is
rejected and no file exists afterwards. That is a clean block, not
wrong saved server data, so the proven bar is not met. Do not count
as proven.

## Evidence (GitHub Actions, khanaldd/datasettest-parity)

- Website (prior run 51738480853): right — after
  `{"filename": "grüße.md"}`.
- Fixed 3.11.0 explore (51793077741): right — filename field typed
  exactly `Grüße.md` (ALT-compose-u strategy), directEditing/create
  POST 200, after `{"filename": "grüße.md"}`.
- Buggy 3.10.1 explore on nextcloud:18.0.4-apache (51788039423,
  51794712893): field exactly `Grüße.md`, directEditing/create POST
  403 twice, dialog stayed, after `{"filename": null}` — no file in
  root or Documents/.
- Buggy 3.10.1 explore on nextcloud:18.0.0-apache, the reporter's
  server version (51796979457): same — 403 twice, after null.
- Richdocuments enabled (51799179008): no spreadsheet/document
  creator appears in the app menu without a Collabora server, so the
  reporter's .xlsx template route is not available on stock NC18;
  text-document route remains clean-blocked as above.

The reporter (server 18.0, office templates installed) got a created
`gr??e.*` file that could not be opened/deleted. On stock NC18
18.0.0/18.0.4 with text (+richdocuments) enabled, the corrupted name
is rejected with 403 and nothing is stored. The encoding bug in the
app is real (fixed/website save `grüße.md`, buggy request is
rejected), but no wrong data is saved in this setup.

## Steps

Claimed 10–12 full-agent actions including login (ranked list);
not verified as a proven journey because the buggy arm never saves.
Login + FAB + New text document + type `Grüße.md` + Empty-file
template tap were all executed in the explores above.

## Server pin

`cases/nextcloud-5416/docker/compose.yml` now pins
nextcloud:18.0.0-apache (reporter version) + postgres:12, port
12905. Earlier explores used 18.0.4-apache; both clean-block.
