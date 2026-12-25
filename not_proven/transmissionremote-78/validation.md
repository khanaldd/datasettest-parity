# Validation — NOT_PROVEN (website oracle-impossible)

- Case: transmissionremote-78
- App full run: https://github.com/khanaldd/datasettest-parity/actions/runs/51335655773
  buggy 0.9.11.2 wrong 3/3 (`http://udp://tracker.example.invalid:6969/announce`),
  fixed 0.9.11.3 right 3/3 (`udp://tracker.example.invalid:6969/announce`),
  Transmission 3.00 server, RPC torrent-get trackers[].announce readback.
- Website arm: Transmission WebUI has no add-tracker function.
  3.00 run 51781335122: inspector.js/transmission.js probe found no
  addTracker/trackerAdd/"Add tracker"; context-menu attempts on the
  seeded tracker row/list opened no menu.
  4.0.6 run 51785116820 (server moved for this arm only, disclosed):
  transmission-app.js probe likewise empty; inspector Tiers tab is
  read-only, no Add/Edit tracker UI.
- Verdict: NOT_PROVEN. The app bug reproduces, but the website cannot
  do the same task, so the Parity comparison cannot be made. Not
  counted as proven. Steps 10-12 claimed (ranked), not verified.
