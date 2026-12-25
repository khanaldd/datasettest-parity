# qbitcontroller-254 — RSS rule "Don't create subfolder" saved as null/Global on server (READY-A, screening only, NOT PROVEN)
- Issue: Bartuzen/qBitController #254 (2026-01-16, tp0, app 2.1.0, qBittorrent 4.6.7, Android 16; verbatim 137w body in bug-report.txt, substantive ~95w short-flagged clear). Reporter: selecting "Don't create subfolder", saving, re-editing shows "Use Global Settings"; exported RSS JSON `torrentContentLayout` is `null`.
- App fix: commit 523eeefb4e667991d1f70cb02cd2a39ea714b325 "Fix no subfolder option in EditRssRuleScreen / Closes #254" (2026-01-16, same day) — dropdown onClick set contentLayoutIndex=4, but constructRuleDefinition maps 1=Original/2=Subfolder/3=NoSubfolder/else=null, so buggy app sent torrentContentLayout=null; fix sets index=3. First-fixed release v2.2.0 (2026-05-05, next release after v2.1.0; release notes generic "Bug fixes", commit is the linked evidence). Buggy pair v2.1.0 (2025-09-01, reporter version).
- Wrong server API data: GET /api/v2/rss/rules -> rule "parity-rule".torrentContentLayout (and/or torrentParams.content_layout mirror in 4.6.7, verify exact key at seed) = null instead of "NoSubfolder". Fixed app: "NoSubfolder". Website: qBittorrent 4.6.7 WebUI RSS Downloader rule editor has Torrent content layout combobox with NoSubfolder option (verified in release-4.6.7 source src/webui/www/private/views/rssDownloader.html contentLayoutCombobox; same fields/order: must contain, must not contain, category, content layout, feeds). Visible-drop caveat: buggy dropdown display glitches after selection (reporter screenshot 2) — goal still completable, saved value is the oracle.
- Pair: official GitHub release APKs qbitcontroller-2.1.0-android.apk (5,968,653 B) -> qbitcontroller-2.2.0-android.apk (6,257,343 B), same applicationId dev.bartuzen.qbitcontroller, single universal APK each, no abiFilters in build config (x86_64 screening pass; verify native libs/signer at download, nothing downloaded). Cap: qBitController 1/3 in merged (qbitcontroller-108 READY-B) -> 2/3. Not in merged 199 (grep 254: none; prior ledger qbitcontroller-234/180 rejects are different issues).
- Cleartext exact tags: v2.1.0 and v2.2.0 both manifest networkSecurityConfig=@xml/network_security_config with base-config cleartextTrafficPermitted="true" (read raw at both tags). http://10.0.2.2:10310 sign-in screening pass.
- Docker pin: emmercm/qbittorrent:4.6.7 (reporter server version; Docker Hub tag evidenced incl. linux/amd64). Port 10310. Seed: RSS processing enabled, one seeded feed (local fixture URL, no egress needed for rule save), one seeded category parity-cat, made-up WebUI account (credentials env only).
- Deterministic: code-proven index bug, no timing/race/second device. Rule save does not need feed fetch/matching.
- Actions: 16 genuine post-sign-in (floor 14 without must-not-contain). No padding: complete rule specification, each field distinct server data; sign-in/server setup/feed+category seeding excluded.

## Neutral goal
Create an enabled RSS download rule named "parity-rule" that matches "parity-release", excludes "sample", assigns category "parity-cat", does not create a subfolder for matched torrents, and applies to the seeded feed.

## App steps (signed in to qBittorrent server)
1. Tap RSS tab
2. Tap rules (two-arrow) icon
3. Tap Add rule (+)
4. Type rule name "parity-rule"
5. Tap Create/OK
6. Tap Enabled checkbox
7. Tap Must contain field
8. Type "parity-release"
9. Tap Must not contain field
10. Type "sample"
11. Tap Category dropdown
12. Tap "parity-cat"
13. Tap Torrent content layout dropdown
14. Tap "Don't create subfolder"  <-- BUG STEP (buggy index 4 -> null)
15. Tap seeded feed checkbox under "Apply rule to feeds"
16. Tap Save

## Website steps (same task, same order)
1. Open qBittorrent WebUI, sign in seeded account, RSS tab -> RSS Downloader
2. New rule "parity-rule", enable it
3. Must contain "parity-release", Must not contain "sample"
4. Assign category "parity-cat"
5. Torrent content layout "Don't create subfolder"
6. Apply to seeded feed, save/close

## Saved data
Buggy: torrentContentLayout=null (Use Global Settings), other rule fields as entered.
Fixed + website: torrentContentLayout="NoSubfolder", other fields identical.
