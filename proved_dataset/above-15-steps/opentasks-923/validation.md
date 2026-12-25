# validation - opentasks-923

Status: PROVEN
Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51778632396 (full, success)
Issue: https://github.com/dmfs/opentasks/issues/923
Fix: commit d31a19184a "Make completion date honor the time zone, fixes #923 (#928)"

Pair (corrected 2026-12-25; pack vc80100/80800 were actually 1.3.0/1.3.1 by badging run 51745256847; archive probe 51748615443):
- Buggy: OpenTasks 1.2.4 vc78500, 2820335 bytes, sha256 1ab224a4d11813e28b740982740d4642dfd7edcf712393bdaa096efb287fcd63
- Fixed: OpenTasks 1.3.0 vc80100, 3180601 bytes, sha256 2ed6703ec6dee0f68745a4873e8257003108a3e63c5a4a78b2aa046a1e421029
- Companion both arms: DAVx5 4.4.3.2-ose. Server: Nextcloud 31 + Tasks web 0.17.0, port 12606.
- Device/server TZ Europe/Berlin; fixed date 2026-07-15 (CEST); start 19:00, completed 20:00 Berlin; list Parity923; title "Parity completed task".

| arm | before | after (server VTODO COMPLETED) |
|---|---|---|
| buggy-1 | null | 20:00Z (22:00 Berlin) WRONG |
| buggy-2 | null | 20:00Z (22:00 Berlin) WRONG |
| buggy-3 | null | 20:00Z (22:00 Berlin) WRONG |
| fixed-1 | null | 18:00Z (20:00 Berlin) right |
| fixed-2 | null | 18:00Z (20:00 Berlin) right |
| fixed-3 | null | 18:00Z (20:00 Berlin) right |
| second-route (buggy, quick-add pencil editor) | null | 20:00Z (22:00 Berlin) WRONG |
| website (Nextcloud Tasks web) | null | 18:00Z (20:00 Berlin) right |

Buggy wrong 3/3, fixed right 3/3, website right, second route wrong (not route-dependent).

Verified steps (primary route, one agent action each, incl login/server/nav/confirm/scroll/typed/save, excl seed/API):
DAVx5: 1 Login-with-URL, 2 Continue, 3 type URL, 4 type user, 5 type password, 6 tap Login, 7 Create account, 8 enable collection, 9 Synchronize now.
OpenTasks: 10 tap Parity923 list, 11 FAB+, 12 type title, 13 list spinner, 14 pick Parity923, 15 scroll to TIME ZONE, 16 scroll to START, 17 tap start date, 18-22 prev-month x5, 23 day 15, 24 OK, 25 start time, 26 hour 7, 27 minute 0, 28 PM, 29 OK, 30 scroll to COMPLETED, 31 completed date, 32-36 prev-month x5, 37 day 15, 38 OK, 39 completed time, 40 hour 8, 41 minute 0, 42 PM, 43 OK, 44 SAVE, 45 DAVx5 Synchronize now.
Total ~45 incl month-nav/scrolls; ~29 core excluding month-nav/scrolls. Above-15 either way; no padding.

Caveats: task reopen routes (detail tap, long-press, EDIT intent) crash on emulator both versions, so primary route sets START+COMPLETED in create editor and saves once; second route uses quick-add pencil to full editor. Website NcDateTimePicker text input is discarded (nextcloud-vue #8635), so website arm uses calendar/spinner popover clicks. Website kill-check passed earlier in run 51742949566.
