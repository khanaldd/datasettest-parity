# Validation — PROVEN

- Case: owncloud-1842
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51748669533
- Counts: {"buggy_wrong": "3/3", "fixed_right": "3/3", "website_right": true, "second_route_after": {"share_password_auth": "Hello accepted, Hello&World rejected"}}
- Verified full-agent steps (login included): **11** (ranked claim 12-14; honest recount below, no padding)
- Pair: ownCloud Android 2.1.2 (buggy) -> 2.3.0 (fixed); server owncloud/server:9.1.1.
- Seed (harness, not agent steps): file parity-share-1842.txt uploaded via WebDAV; no share before task.

## Verified journey enumeration (11)
1. Type server URL http://10.0.2.2:12709
2. Type username
3. Type password
4. Tap Connect
5. Long-press parity-share-1842.txt
6. Tap Share
7. Tap Share link switch on
8. Dismiss "Send link to" dialog (back)
9. Tap Password protect switch on
10. Type share password Hello&World
11. Tap OK (bug step: buggy sends password unencoded, server stores Hello)

Second route: public link already exists (seeded via API, no password); app adds password protection to the existing share — buggy still stores Hello (wrong).
Website: same file, share link + password Hello&World in ownCloud web UI — full password accepted, Hello rejected (right).

| run | after (public-link auth check) |
|---|---|
| buggy-1/2/3 | Hello accepted, Hello&World rejected |
| fixed-1/2/3 | Hello&World accepted, Hello rejected |
| second-route | Hello accepted, Hello&World rejected |
| website | Hello&World accepted, Hello rejected |

Evidence: verdict.json + evidence/screenshots in this folder; full screenshots/UI dumps in workflow artifact evidence-owncloud-1842-full-51748669533.
