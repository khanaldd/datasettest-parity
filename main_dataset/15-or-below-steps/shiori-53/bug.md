# shiori-53 — Firefox share saves URL as bookmark title on server (READY-A, screening only, NOT PROVEN)
- Issue: DesarrolloAntonio/Shiori-Android-Client #53 (2024-12-28, noticons, app 1.50.20, ~169w verbatim in bug-report.txt). Firefox-specific clarified by edsu comments; maintainer closed 2026-11-20 "Fixed in 1.53.01: links shared from Firefox keep the page title."
- App fix: commit a49f5a7f "fix: links shared from Firefox keep their page title" — Firefox sends title as EXTRA_SUBJECT not EXTRA_TITLE; buggy app fell back to URL as title and sent it to server; Shiori server keeps any received title permanently ("never replaces it with the page's own"). Fix reads EXTRA_SUBJECT and sends empty title when title==URL so server fetches page title. First-fixed release v1.53.01 (2026-11-20); buggy pair v1.52.03 (2026-09-24, immediately prior, same mechanism code path; reporter version 1.50.20 also affected).
- Wrong server API data: bookmark.title = "https://example.com/" (the URL) instead of "Example Domain". Fixed app: title="Example Domain" (EXTRA_SUBJECT). Website: adding same URL in Shiori web UI, server fetches page title "Example Domain" (reporter: manual add "works appropriately"). Check via Shiori API GET bookmarks with seeded account token (env only, never in files).
- Pair: official GitHub release APKs Shiori.v1.52.03.apk -> Shiori.v1.53.01.apk, same applicationId com.desarrollodroide.pagekeeper, vc58->59, no abiFilters/splits in build.gradle.kts at either tag (universal, x86_64 screening pass; verify signer/ABI at download-list stage, nothing downloaded). Cap: Shiori client 0/3 in merged -> 1/3. Not in merged 191 (grep shiori: none).
- Cleartext exact tags: v1.52.03 manifest usesCleartextTraffic="true"; v1.53.01 network_security_config base-config cleartextTrafficPermitted="true" (both read raw). http://10.0.2.2:12920 sign-in screening pass.
- Docker pin: ghcr.io/go-shiori/shiori:v1.8.0 (official image, amd64; client 1.51+ notes Shiori v1.8.0+ API compatibility). Port 12920.
- Deterministic: code-proven EXTRA_SUBJECT mechanism; no timing/race. Requires Firefox for Android installed on emulator as share source (karakeep-2219 share-journey precedent) and egress to example.com for Firefox+server title fetch (stable title "Example Domain"); verify both at prove-prep. Editor has no title field (title passed through), so user cannot accidentally repair it while tagging. UI redesign shipped in same 1.53.01 release — tap positions differ buggy vs fixed; goal/fields identical (URL, tags, archive/public/ebook switches, save verified in v1.52.03 source).
- Actions: 15 genuine post-sign-in (13 even without both toggles). No padding: share flow + 2 tags + archive + public are the organise task.

## Neutral goal
Save the Example Domain page to your Shiori library from Firefox, tagged "parity" and "reading", with an offline archive, made public.

## App steps (signed in to Shiori; Firefox installed)
1. Open Firefox
2. Tap address bar
3. Type https://example.com/
4. Tap Go/Enter, wait for page load
5. Tap Firefox menu
6. Tap Share
7. Tap Shiori in share sheet  <-- BUG STEP (title extracted here)
8. Tap tags field in Shiori editor
9. Type "parity"
10. Confirm/add tag
11. Type "reading"
12. Confirm/add tag
13. Toggle "create archive" on (verify fresh-install default off at seed)
14. Toggle "make public" on (verify default off at seed)
15. Tap Save

## Website steps (same task)
1. Open Shiori web, sign in seeded account
2. New bookmark, paste https://example.com/
3. Add tags "parity", "reading"
4. Enable archive + public options as offered
5. Save

## Saved data
Buggy: title="https://example.com/", url same, tags=[parity,reading], public=1, hasArchive=true.
Fixed + website: title="Example Domain", other fields identical.

Merge audit: READY-B not A (see AUDIT.md recount).
