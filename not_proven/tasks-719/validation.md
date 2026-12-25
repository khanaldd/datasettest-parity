# Validation — NOT_PROVEN

- Case: tasks-719
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51736950743
- Counts: {"buggy_wrong": "0/0", "fixed_right": "0/0", "website_right": false, "second_route_after": null}
- Verified steps (incl. login, honest stripped repeats): 8-10
- Note: NOT_PROVEN harness/cleartext gate: website right 51733938543 (PERCENT-COMPLETE 100 COMPLETED); app full 51734843859 and explore 51736950743 buggy setup Error adding account snackbar, no app request reached Nextcloud, targetSdk28 cleartext blocked for http://10.0.2.2 CalDAV (root and /remote.php/dav/ URLs). No https waiver, so no app verdict; not counted proven. Buggy APK badging versionName 6.1 vc534 vs pack 6.0.6.

| run | before (API) | after (API) |
|---|---|---|


Evidence: verdict.json in this folder; screenshots in evidence/screenshots/; full UI dumps in the workflow artifact linked from the run.
