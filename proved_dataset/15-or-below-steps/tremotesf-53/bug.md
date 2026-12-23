# tremotesf-53 — Alternative limits don't work properly (READY-B, screening only, NOT PROVEN)
- Issue: https://github.com/equeim/tremotesf-android/issues/53 (2021-03-05, 39w short-clear)
- Fix (app): commit 0a3906bf4f3fdc68de085b29b3584eaa20609810 "Fix setting alternative speed limits (#53)" 2021-03-11, 1 line in SpeedFragment.kt: the upload listener was registered on alternativeDownloadSpeedLimitEdit (second listener on download field sets alternativeUploadSpeedLimit = download text; upload field had no listener).
- Before: 2.3.2 (2021-02-06, last release before fix). After: 2.4.0-fixed (2021-05-05; 2.4.0 tag 2021-05-02/04 had no GitHub release, release notes of 2.4.0-fixed list "Fixed setting alternative speed limits"). First-fixed = 2.4.0-fixed evidenced.
- Wrong server-saved data: Transmission session alt-speed-down AND alt-speed-up both end = download value typed (111); upload value typed (222) never sent. Deterministic, code-proven mechanism. Read back via RPC session-get fields alt-speed-down/alt-speed-up/alt-speed-enabled.
- Website same task: Transmission 3.00 web UI Preferences > Speed: enable alternative speed limits, set download 111 / upload 222 -> session-get (111,222) correct.
- Server: Transmission 3.00 (contemporary 2020-2022), Docker linuxserver/transmission:3.00-r5-ls132 verified present on Docker Hub (amd64 digest sha256:1aafb299b6ceaebc1fdf3fce6915b35dc71b9f056448c8a429d65d0175a7affa at screening; ls132 rebuild pushed 2022-08-11, daemon version contemporary).
- Cleartext exact: manifest has NO usesCleartextTraffic (targetSdk 30 at 2.3.2) BUT RPC runs in native libtremotesf C++/Qt backend via JNI (app/build.gradle.kts QtAndroid.jar + externalNativeBuild CMake libtremotesf; JniRpc.java), not Java HttpURLConnection, so Android cleartext policy does not gate http://10.0.2.2 RPC. PROVE GATE: first http connect must succeed; if blocked, downgrade HOLD.
- x86_64 pair: before official GitHub app-fdroid-x86_64-release.apk (explicit x86_64 split, abis incl x86_64 in build.gradle.kts); after app-fdroid-release.apk universal (2.4.0 changelog "Disabled APK ABI splitting", 34.9MB vs 12.5MB split; verify lib/x86_64 at download, same signer both fdroid flavour).
- Cap: Tremotesf ready 0/3 (tremotesf-365 REJECT in merged). Dedupe: not in merged124.
- Honest actions: 8 (tier B). NOT reproduced.

## App steps (post-connect; server setup excluded)
1. Tap Server settings (torrents list menu)
2. Tap Speed
3. Tap Alternative speed limits checkbox (enables fields; seeded alt-speed-enabled=false, down=up=50)
4. Tap alternative Download field
5. Replace text with 111
6. Tap alternative Upload field
7. Replace text with 222
8. Back (setters send session-set on text change; no Save button in SpeedFragment)

## Website steps (Transmission web UI, same task)
Preferences > Speed tab: enable alternative speed limits, download 111, upload 222, close/save.

## Saved data
Buggy: alt-speed-enabled=true, alt-speed-down=111, alt-speed-up=111. Correct: true, 111, 222.

## Neutral goal (no failure hint)
In server settings, enable the alternative speed limits and set the alternative download limit to 111 and the alternative upload limit to 222.
