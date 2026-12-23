# tremotesf-292 — alternative upload limit writes alt-speed-down, download ends 222 / upload stays seeded (READY-B)
- Issue: https://github.com/equeim/tremotesf-android/issues/292 opened 2024-05-04 by mvastola, 162w captured body.
- Fix: commit 172c1c1179dc2c544d3b184620ae6c29cdebb0b7 "Fix setting alternative upload speed limit (#292)" 2024-05-05, rpc/.../serversettings/Speed.kt: setAlternativeUploadSpeedLimit sent setSessionProperty("alt-speed-down",...) -> "alt-speed-up". Ancestor of tag 2.11.0, not of 2.10.2 (clone-verified).
- Before: 2.10.2 (release 2024-03-19, reported era, last stable before fix). After: 2.11.0 (release 2024-05-08, first stable containing fix). Official GitHub pair app-fdroid-release.apk 3,772,724B -> 3,585,155B. No ABI splits/flavour split only (fdroid/google); universal expected, x86_64 + signer + SHA verify at download. NOT downloaded.
- Cleartext http://10.0.2.2:12000: exact both tags — app/src/main/AndroidManifest.xml android:usesCleartextTraffic="true" at 2.10.2 and 2.11.0 (clone-verified).
- Server: linuxserver/transmission:4.0.5-r3-ls240 (contemporary Jun-2024, amd64 digest sha256:f722d66f77ea2b73c4bbb34eb7957e603dd590311efce99c28d465a33f7e7d7a), host 127.0.0.1:12000->9091. Made-up credentials only, none in files.
- Website same task: Transmission web UI Preferences > Speed, enable alternative speed limits, download 111 / upload 222; session-get must read alt-speed-down=111, alt-speed-up=222.
- Wrong server-saved: seeded alt-speed-enabled=true, down=50, up=60. Buggy app in natural top-to-bottom order: download field correctly sends alt-speed-down=111, then upload field sends alt-speed-down=222 (wrong key), alt-speed-up never sent and stays 60. Final buggy (222,60) vs right (111,222). Deterministic, code-proven; order pinned in steps. Reporter described this as reversed/applied.
- Honest post-connect actions: 7 floor / 8 ceiling (tier B sub-12 labelled; server setup excluded, no padding). Ceiling if enable-checkbox tap needed despite seeded enabled=true.
- Cap: Tremotesf ready 1/3 existing (tremotesf-53) + this = 2/3. Dedupe: no tremotesf-292 in merged 230. Distinctness flag for parent audit: same alt-speed fields/screen as tremotesf-53 (2021) but different era, code location (RPC Speed.kt key vs UI listener), fix commit and outcome (222/seeded-up vs both=download); if parent rules same-cause, demote/reject — not assumed either way here beyond this flag.
- NOT reproduced. Screening only, NOT YET RUN.

## App steps
1. Tap Server settings
2. Tap Speed
3. Tap alternative Download field
4. Replace text with 111
5. Tap alternative Upload field
6. Replace text with 222
7. Back (setters send session-set on text change; no Save button)
(Ceiling 8 if Alternative speed limits checkbox must be tapped first; recount at prove, tier B either way. Order download-then-upload is load-bearing.)

## Check
{
  "endpoint": "/transmission/rpc session-get",
  "method": "POST",
  "field": "arguments.alt-speed-down / arguments.alt-speed-up (KB/s), alt-speed-enabled",
  "right": "alt-speed-down=111, alt-speed-up=222, enabled=true",
  "wrong": "alt-speed-down=222, alt-speed-up=60 (seeded, never sent), enabled=true",
  "note": "NOT YET RUN; seed enabled=true down=50 up=60 before each arm; download field before upload field"
}
