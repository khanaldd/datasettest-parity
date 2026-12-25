# Validation — PROVEN

- Case: findroid-406
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51767652586
- Counts: buggy wrong 3/3, fixed right 3/3, website right, second route checked (inconclusive, see below).
- Bug: finishing a downloaded ~60-minute item offline, then syncing, leaves the server item both Played and in-progress. Buggy Findroid v0.12.0: Played=true, position_positive=true (PlaybackPositionTicks=3000000000, resume 300s) after the mandatory >=660s post-sync wait in every app arm; fixed v0.13.0 and Jellyfin web (Mark played): Played=true, position_positive=false. Jellyfin 10.8.10.
- Verified steps: 20 agent actions floor incl. login on the buggy journey (24 actual with repeated seek drags/center taps): type server, Connect, type username, type password, Login, tap item, Download, Home tab, Settings gear, toggle Offline Mode on, Navigate up, Downloads tab, tap downloaded item, Play, seek to end, Back, Home tab, Settings gear, toggle Offline Mode off, Navigate up. The 660s wait and API readback are not steps. Nominal 11–13 undercounted login+offline-toggle navigation.
- Second route: airplane-mode route in this run was inconclusive (Played=false after sync wait; sync never landed). In the earlier full run 51751696963 (cancelled at the old 120-min workflow timeout during/after the second-route arm; buggy 3/3 wrong, fixed 3/3 right there too) the second-route readback was Played=true with positive position. Main-route verdict does not depend on the second route.
- Explore determinism: buggy wrong in explore 51747848524; website right standalone 51738340121 and in this full run.

| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"Played": false, "position_positive": false} | {"Played": true, "position_positive": true} |
| buggy-2 | {"Played": false, "position_positive": false} | {"Played": true, "position_positive": true} |
| buggy-3 | {"Played": false, "position_positive": false} | {"Played": true, "position_positive": true} |
| fixed-1 | {"Played": false, "position_positive": false} | {"Played": true, "position_positive": false} |
| fixed-2 | {"Played": false, "position_positive": false} | {"Played": true, "position_positive": false} |
| fixed-3 | {"Played": false, "position_positive": false} | {"Played": true, "position_positive": false} |
| second-route | {"Played": false, "position_positive": false} | {"Played": false, "position_positive": false} (inconclusive: airplane sync did not land) |
| website | {"Played": false, "position_positive": false} | {"Played": true, "position_positive": false} |

Evidence: verdict.json in this folder; screenshots in evidence/screenshots/; full UI dumps in the workflow artifact linked from the run.
