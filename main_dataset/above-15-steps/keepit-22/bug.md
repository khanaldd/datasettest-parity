# keepit-22 — READY-B (Tier B sub-12) — NOT PROVEN, screening only
- Issue: https://github.com/Richy1989/keepIT/issues/22 (user report, app 0.9.1/web 0.9.2)
- Fix: commit 6782afa6d1bff58f6b13708fd56e92141127b5e5 "web+app: pasting several lines into a checklist makes an item of each / Fixes #22" 2026-10-11T22:00:18Z. Pre-fix Android kept breaks inside one row; web flattened.
- Pair: buggy keepit-v1.0.0-beta.1-universal.apk (2026-10-11T21:19Z, pre-fix, 6,545,105 B) -> fixed keepit-v1.0.0-universal.apk (2026-10-13, 6,545,101 B), official GitHub releases. Stable buggy alternative v0.9.2-universal (2026-10-07) compat vs 1.0.0 server unverified.
- Cleartext BOTH tags exact: app/app/src/main/res/xml/network_security_config.xml base-config cleartextTrafficPermitted="true", comment explicitly "LAN / emulator setups are often plain http (http://10.0.2.2:5025)".
- Server: Docker richy1989/keepit:1.0.0 exists (Docker Hub tag 200; no-v tag). Web arm = that server's fixed web UI (paste splits). Buggy app must be 1.x beta.1 for stated any-1.x compat.
- Actions honest post-sign-in ~7: new checklist, type title, tap first item, long-press, paste 3-line clipboard, save/back, reopen. Tier B.
- Wrong saved: 1 checklist item containing all 3 lines/breaks. Right: 3 items "1 yellow onion","2 cloves garlic","1 15oz. can petite diced tomatoes".
- HOLD gates: (1) x86_64 native libs in universal APK unverified (no abiFilters seen, Kotlin app; verify at download); (2) beta buggy APK acceptance vs stable 0.9.2+server compat; (3) deterministic clipboard seeding/paste route on emulator; (4) signer continuity; (5) API field/endpoint for checklist items unverified.


## S1
READY-B per ../RESOLUTION-S1.md; prove gates remain as listed. NOT PROVEN.
