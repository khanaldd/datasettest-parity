# findroid-406 — Finish watching offline doesn't remove progress (watched + in-progress on server)
- Verdict: **READY-B claimed** (screening only, NOT PROVEN) — first-fixed gap closed AO1; flagged prove condition: wait ≥11 min after sync before readback (server idle timer), ~60-min seed item. See ../FINDROID-406-RESOLUTION.md gate-by-gate.
- Issue: https://github.com/jarnedemeulemeester/findroid/issues/406 opened 2023-06-08 by JVT038, 164w verbatim with steps. Findroid 0.12.0, Jellyfin 10.8.10. Confirmed by commenter 2023-07-06.
- Fix: PR #465 merge c2d499821fa7efe1edb7f85feeab77cc4ad7c065 (2023-08-15) SyncWorker onPlaybackProgress -> onPlaybackStopped; only SyncWorker change v0.12.0..v0.15.3 besides lint/10.9 refactor. First fixed stable v0.13.0 (2023-08-27, release notes cite #465); last buggy v0.12.0. #464 same cause — do not pack separately.
- Pair: official GitHub libre-x86_64: v0.12.0 35304032B -> v0.13.0 39937984B, package dev.jdtech.jellyfin, versionCode 20->21. SHA/signer UNKNOWN (no digest listed), verify at download approval. NOT downloaded.
- Cleartext exact both tags: core/src/main/res/xml/network_security_config.xml base-config cleartextTrafficPermitted="true", manifest references it; targetSdk 33/34. Plain http://10.0.2.2:12808 allowed.
- Server: jellyfin/jellyfin:10.8.10 (Docker Hub amd64 digest sha256:d818ab432f1feb517795b05b11aa01037b7b25084b08a45e1bf56544ee236ba3, metadata only). Port 127.0.0.1:12808 staging (merged pack 10711).
- Wrong server data: offline finish + sync + ≥11min idle -> UserData Played=true but PlaybackPositionTicks ≈5–10min >0 (continue-watching). Right: Played=true, position 0. Mechanism code-traced (automatic progress + idle stop in Jellyfin 10.8.10 SessionManager/UserDataManager; MinResumePct5/MaxResumePct90 defaults => seed ~60min item).
- Website steps (oracle): Jellyfin web same item, play/seek near end, finish (or mark played) -> Played=true, position 0. Web has no download/offline step; same finish task.
- App steps: sign in (excluded), open seeded ~60min movie, download it, enable offline mode, play downloaded item, seek near end and let it finish, go back online (sync), leave app open ≥11 min, read back via API.
- Actions honest floor 6 / ceiling 9, tier B: 1 open item 2 tap download 3 enable offline mode (settings nav in ceiling) 4 open/play downloaded item 5 seek near end/finish 6 go online/sync. Excludes login/setup/seeding/wait/readback.
- Cap: Findroid 1/3 tracked. Dedupe clean vs 213 pool; distinct from jellyfin-565/1772, streamyfin-435.

## Neutral goal
Download the seeded movie in Findroid, watch it to the end in offline mode, then go back online to sync.
