# Validation — NOT_PROVEN

- Case: kashcal-340
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51458839321
- Date (UTC): 2026-12-24T00:03:26.058309+00:00
- Counts: {"buggy_wrong": "0/3", "fixed_right": "3/3", "website_right": false, "second_route_after": {"organizer": "mailto:organizer@example.com"}}
- Claimed steps: 14
- Verified honest steps: 11 (band: not_proven)

**TIER DEMOTION FLAG: verified steps <12 — below tier A floor.**

## Step verification (locked journey actually executed)
Claimed 14. Verified 11 from run 51458839321 (NC 33.0.0) harness + evidence; claimed start/end date+time picks were NOT executed (defaults kept), title re-set counted once. Sign-in/setup, scroll, sync, readback excluded.
**TIER DEMOTION FLAG: verified 11 < 12 tier-A floor.**
Bug did NOT reproduce: buggy organizer mailto:organizer@example.com (right) 3/3 at NC 33.0.0 (this run) and also 3/3 right at NC 32.0.10 (run 51447572680); fixed right 3/3; second route right. Website arm harness-failed on first-run wizard (new-event click blocked) in both runs — not verdict-driving, buggy-wrong 0/3 is decisive: NOT PROVEN at these pins/shapes.
1. Tap New event
2. Type title
3. Type location
4. Type note
5. Tap Calendar selector
6. Pick Parity340 calendar
7. Tap Attendees
8. Type attendee email
9. Tap Add attendee
10. Back to event form
11. Tap Save


| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"organizer": null} | {"organizer": "mailto:organizer@example.com"} |
| buggy-2 | {"organizer": null} | {"organizer": "mailto:organizer@example.com"} |
| buggy-3 | {"organizer": null} | {"organizer": "mailto:organizer@example.com"} |
| fixed-1 | {"organizer": null} | {"organizer": "mailto:organizer@example.com"} |
| fixed-2 | {"organizer": null} | {"organizer": "mailto:organizer@example.com"} |
| fixed-3 | {"organizer": null} | {"organizer": "mailto:organizer@example.com"} |
| second-route | {"organizer": null} | {"organizer": "mailto:organizer@example.com"} |

Evidence: verdict.json + evidence/screenshots/ in this folder; full artifact on run.
