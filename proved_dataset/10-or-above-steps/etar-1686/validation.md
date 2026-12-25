# Validation — PROVEN

- Case: etar-1686
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51757114764
- Buggy 1.0.46 wrong 3/3: {"calendar_preserved": false} (offline recurring all-day event published to server Personal after edit + Change all events in the series + save)
- Fixed 1.0.47 right 3/3: {"calendar_preserved": true}
- Website Nextcloud Calendar right: true (shape asymmetry: web has no offline calendar; seeded yearly all-day event in Personal edited/saved, stayed in Personal)
- Second route after: {"calendar_preserved": false} (wrong)
- Note: app route used weekly recurrence (yearly spinner not selectable in harness); change-all series dialog and calendar-selector bug reproduced identically. Issue reported yearly.
- Verified steps incl DAVx5 login: 27
