# transmissionremote-78 — Unable to add udp tracker (READY-B)
- Issue: https://github.com/y-polek/TransmissionRemote/issues/78 opened 2018-04-06 by bassmadrigal, 119w captured body.
- Fix: Fix commit 5371f9d725 "do not prepend http:// to tracker address if it starts with udp://" 2018-11-26 (PR merged to develop 2018-04-09 per maintainer comment); first release 0.9.11.3 2018-11-27, before 0.9.11.2 2018-11-25 (adjacent pair, bug present since report).
- Before: 0.9.11.2 (2018-11-25). After: 0.9.11.3 (2018-11-27). Official GitHub release APKs, single universal APK each (no per-ABI splits); x86_64 = no abiFilters/native-lib restriction seen at tags, VERIFY native libs + signer match at download. NOT downloaded.
- Cleartext http://10.0.2.2:9602: before: targetSdkVersion 26 at exact tag (pre-28 cleartext default permitted), no cleartext restriction in manifest; after: targetSdkVersion 26 at exact tag (pre-28 cleartext default permitted).
- Server: linuxserver/transmission:3.00-r8-ls151 (exact tag verified present on Docker Hub at screening), host 127.0.0.1:9602->9091.
- Website same task: Transmission WebUI torrent Properties > Trackers > Add same udp:// URL -> stored verbatim.
- Honest post-sign-in actions: 8 (tier B sub-12 labelled; sign-in/server setup excluded, no padding).
- Cap: Transmission Remote (y-polek) 0 existing + this = 1/3 (tremotesf is a different app).
- Tier B sub-12 labelled. Deep-old 2018.
- NOT reproduced. Screening only, NOT YET RUN.

## App steps
1. Tap seeded torrent Parity Tracker 78
2. Tap Trackers tab/section
3. Tap Add tracker
4. Tap tracker URL field
5. Type udp://tracker.example.invalid:6969/announce (use report host only if needed; invalid TLD avoids real tracker)
6. Tap Save/Add
7. (verify in app list - not counted)
8. Back to torrent list

## Check
{
  "endpoint": "Transmission RPC torrent-get fields=[trackers,trackerStats]",
  "method": "POST /transmission/rpc",
  "field": "trackers[].announce",
  "right": "udp://tracker.example.invalid:6969/announce",
  "wrong": "http://udp://tracker.example.invalid:6969/announce",
  "note": "NOT YET RUN; gate: Transmission must accept/store the mangled URL as reporter states, not reject it"
}
