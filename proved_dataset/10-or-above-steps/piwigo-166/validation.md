# Validation — ROUTE-DEPENDENT (not counted as proven)

- Case: piwigo-166
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51762165552
- Verified full steps (primary route): 23 (one agent action incl. login; harness seed/API excluded)
  1. Tap protocol selector, 2. pick http, 3. type server, 4. type username,
  5. type password, 6. tap Login, 7. tap settings gear, 8. scroll settings
  (Strip Private Metadata verified OFF), 9. back, 10. open Parity Album,
  11. tap FAB, 12. tap Upload Photos, 13. pick parity-piwigo.jpg,
  14. type title, 15. type author, 16. type description, 17. tap privacy,
  18. pick Everybody, 19. tap Tags, 20. pick parity-tag-1, 21. tap Confirm,
  22. scroll to Upload, 23. tap Upload
- Buggy (v2.2.0) wrong 3/3: {"metadata":"missing/default"}
- Fixed (v2.2.1) right 3/3: {"metadata":"seeded EXIF DateTimeOriginal+GPS"}
- Website right: {"metadata":"seeded EXIF DateTimeOriginal+GPS"}
- Second route (buggy APK, upload from Albums without opening album):
  {"metadata":"seeded EXIF DateTimeOriginal+GPS"} — RIGHT, so route-dependent.
- APKs: apk/before.apk (26899172 B, sha256 d456c8f8a1ce3ad559259d320ad665a3f8e3fe2f9cf392bec1e1fc3ba5796bbe),
  apk/after.apk (26910889 B, sha256 74e4a45743ba7d32a5e9ab7ab0312cfe5f4f14a85f949ba37916b07791926146)
- Evidence: verdict.json; screenshots in evidence/screenshots/; full artifact on the run.
