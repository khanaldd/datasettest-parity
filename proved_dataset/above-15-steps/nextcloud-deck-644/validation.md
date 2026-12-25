# Validation — ROUTE-DEPENDENT (not counted as proven)

- Case: nextcloud-deck-644
- Full run: https://github.com/khanaldd/datasettest-parity/actions/runs/51768513321
- Buggy 1.9.3: labels {Parity:2, Urgent:2} 3/3 (wrong, duplicated per save)
- Fixed 1.9.7: {Parity:1, Urgent:1} 3/3 (right)
- Website: {Parity:1, Urgent:1} (right)
- Second route (API/web-created card + labels, app reopen/edit/save): {Parity:1, Urgent:1} (right) — matches report that web-created cards are not affected, hence ROUTE-DEPENDENT under verdict.py, not PROVEN.
- Verified steps incl. login: 29 counted agent actions (Files SSO login 8, Deck choose-account/OK/Allow 4, pull-refresh+FAB 2, title/description/labels/save 11, reopen/edit/save 4). Above-15 band.
- Server: Nextcloud 18.0.7 + Deck server 1.0.5; companion Files 3.12.1.
Evidence: verdict.json + evidence/ in this folder; full artifact on run.
