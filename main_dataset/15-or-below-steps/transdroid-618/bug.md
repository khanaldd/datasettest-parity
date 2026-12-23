# transdroid-618 — magnet link space handling (READY-B)
- Issue: https://github.com/erickok/transdroid/issues/618 opened 2022-08-05 by Bijiont, 50w captured body.
- Fix: Fix PR #632 merged fd52a57963 2024-10-10 (qbittorrent-fix-magnet-space); first release v2.5.25 2024-11-10, before v2.5.24 2024-01-24. Root cause in comments: AddByMagnetUrlTask stripped whitespace incl %20 (added PR #551).
- Before: v2.5.24 (2024-01-24). After: v2.5.25 (2024-11-10). Official GitHub release APKs, single universal APK each (no per-ABI splits); x86_64 = no abiFilters/native-lib restriction seen at tags, VERIFY native libs + signer match at download. NOT downloaded.
- Cleartext http://10.0.2.2:9603: before: android:usesCleartextTraffic="true" at exact tag v2.5.24; after: android:usesCleartextTraffic="true" at exact tag v2.5.25.
- Server: linuxserver/qbittorrent:4.4.5 (exact tag verified present on Docker Hub at screening), host 127.0.0.1:9603->8080.
- Website same task: qBittorrent WebUI Add torrent link, paste same magnet -> name with spaces.
- Honest post-sign-in actions: 5 (tier B sub-12 labelled; sign-in/server setup excluded, no padding).
- Cap: Transdroid existing 549 (HOLD-B merged) + 618 + 619 = 3/3 FULL.
- Tier B sub-12 labelled (inherently short intent journey). Short-ish report flagged; magnet example is substantive evidence.
- NOT reproduced. Screening only, NOT YET RUN.

## App steps
1. Open seeded local page/file containing magnet link dn=Parity%20Magnet%20Name%20618 (setup, not counted)
2. Tap magnet link
3. Choose Transdroid if chooser appears
4. Confirm Add dialog (server preselected in setup)
5. Tap Add/OK

## Check
{
  "endpoint": "/api/v2/torrents/info",
  "method": "GET",
  "field": "[].name",
  "right": "Parity Magnet Name 618",
  "wrong": "ParityMagnetName618 (spaces stripped)",
  "note": "NOT YET RUN; synthetic infohash, no peers/metadata needed, name from dn; gate: qBittorrent must retain dn as name while metadata missing"
}
