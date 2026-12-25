# linkwarden-1621 — Android share saves previously saved link again

- Issue: https://github.com/linkwarden/linkwarden/issues/1621 (verbatim in bug-report.txt). Sharing a link from Chrome, the first share creates a previously saved link again (not the current page); sharing a second time creates the proper link.
- Fix candidate: app 1.4.6 commit f64c8bea "stop a share from being saved again when android reopens the app" — with-ignore-restored-share plugin (Android recreates MainActivity with the original share intent after process kill; that link must not be saved again) + expo-share-intent singleton patch + shareRedirect. Upstream Maestro flow share-from-browser.yaml exercises killApp (task kept) / stopApp / relaunch-after-kill and asserts savedCount == 1.
- Pair: official linkwarden/builds apk-v1.4.5 (133534272B) -> apk-v1.4.6 (133537820B), package app.linkwarden, cleartext allowed. Server ghcr.io/linkwarden/linkwarden:v2.17.0 + postgres:16-alpine + getmeili/meilisearch:v1.13.3, port 127.0.0.1:10100, emulator http://10.0.2.2:10100.
- Parent-authorized proving attempt despite shape/cap gates from screening; technical gates (determinism above all) must work. Explore first, lock only if deterministic.

## Neutral goal
Share page B (https://example.com/parity-linkwarden-1621-b) from Chrome to Linkwarden and organise the saved link: name "Parity Linkwarden 1621", collection "Reading Parity", existing tag "Nature", description "Share target check". Seed: link A (https://example.com/parity-linkwarden-1621-a) previously shared/saved in the app; collection + tag seeded; app process then killed in background (task kept, as Android does) before sharing B.

## Saved data (GET /api/v1/links)
Wrong: A rows = 2 (duplicate of previously saved A), B organised as entered. Right (fixed + website): A rows = 1, B identical.
