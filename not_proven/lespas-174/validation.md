# Validation — NOT_PROVEN (CONT2B1, 2026-12-25)

- Case: lespas-174 (Les Pas #174, move photo to remote album resets server file date)
- Pair: buggy 2.9.10 -> fixed 2.9.11 (F-Droid archive APKs, see case.json)
- Check: WebDAV PROPFIND getlastmodified; right `2024-06-08T12:10`, wrong `~now (move time)`
- Steps: 14-16 claimed full-agent actions incl. login, NOT verified (verdict class failed first; never counted proven)

| arm | run | result |
|---|---|---|
| website | https://github.com/khanaldd/datasettest-parity/actions/runs/51734932341 | right `2024-06-08T12:10` |
| full (prior group) | https://github.com/khanaldd/datasettest-parity/actions/runs/51741379949 | buggy wrong 3/3, fixed wrong 0/3 right, second-route wrong, website null (harness path) |
| explore buggy | https://github.com/khanaldd/datasettest-parity/actions/runs/51756539421 | wrong `~now` |
| explore fixed (add-photos route) | https://github.com/khanaldd/datasettest-parity/actions/runs/51760338990 | wrong `~now` |
| explore fixed (gallery Moving route) | https://github.com/khanaldd/datasettest-parity/actions/runs/51769793544 | wrong `~now` |
| explore fixed (gallery, old device mtime) | https://github.com/khanaldd/datasettest-parity/actions/runs/51771791705 | wrong `~now` |

Notes: fixture renamed from `IMG_2024-06-08-12-10-00.jpg` to `2024-06-08-12-10-00.jpg`
because the 2.9.11 fix pattern has no leading `.*` and `matcher.matches()` anchors at
filename start. Even with filename-start date, gallery route and old device mtime, the
fixed APK still saved move-time. Buggy-wrong alone does not prove; fixed arm failed, so
NOT_PROVEN. Not in proved_dataset/main_dataset.
