# kore-362 — Kore 2.2.0 plays back different songs than the ones selected (READY-B)
- Issue: https://github.com/xbmc/Kore/issues/362 opened 2017-02-23 by mvglasow, 160w captured body.
- Fix: commit d3a68b73c920496606d9a37d6785fe87a4370067 "Fixed playing, queueing, downloading individual songs (#363)" 2017-02-24, adds playListItem.songid = viewHolder.songInfo.songId in SongsListFragment; ancestor of v2.3.0, not of v2.2.0 (clone-verified). Maintainer comment on issue: removed setting songId, PR #363 should fix; closing comment: new version 2.3.0 should contain fix.
- Before: v2.2.0 (tag 2017-02-01, versionCode 15, reported F-Droid build). After: v2.3.0 (tag 2017-08-31, versionCode 16, first stable with fix). Official F-Droid archive pair org.xbmc.kore_15.apk -> org.xbmc.kore_16.apk; universal APK expected (no abiFilters/native restriction in build.gradle at either tag), x86_64 + signer + size/SHA verify at download. NOT downloaded.
- Cleartext http://10.0.2.2:12807: exact both tags — targetSdkVersion 25, AndroidManifest has no networkSecurityConfig and no usesCleartextTraffic attr (pre-API28 default permits cleartext), clone-verified at v2.2.0 and v2.3.0.
- Server: linuxserver/kodi-headless:Krypton (Kodi 17 Krypton era, report OSMC 17.1; Docker Hub tag verified, amd64 digest sha256:e399e52c8f8282e13b7a2f6a19988ceb0aa95bd6474334580e630fd4cfe9ff91), host 127.0.0.1:12807->8080. JSON-RPC web server enabled in seed config, made-up credentials only.
- Website same task: Kodi Chorus2 web interface (bundled Krypton web UI) — search/open same seeded song, Play; playlist must contain exactly that song.
- Wrong server-saved: buggy app sends Playlist.Add item with no songid (empty item), Kodi fills playlist with random/other songs instead of selected; fixed/website playlist = [selected song] exactly. Determinism gate: seed >=5 songs, select the last-alphabetical seeded song; wrong = playlist items != [selected] (count>1 or first id != selected id). If buggy arm ever yields exactly [selected], demote HOLD-B.
- Honest post-sign-in actions: 6 (tier B sub-12 labelled; media-center setup excluded, no padding).
- Cap: Kore 0 existing + this = 1/3. Dedupe: no kore-* in merged pool.
- NOT reproduced. Screening only, NOT YET RUN.

## App steps
1. Tap hamburger menu
2. Tap Music
3. Tap search field
4. Type seeded last-alphabetical song title (Parity Song E)
5. Tap that track's menu button
6. Tap Play

## Check
{
  "endpoint": "/jsonrpc Playlist.GetItems playlistid=0",
  "method": "POST",
  "field": "result.items[].id/label",
  "right": "exactly [selected Parity Song E id]",
  "wrong": "one or more random/other songs, items != [selected]",
  "note": "NOT YET RUN; seed >=5 tagged songs, clear playlist before each arm, read back immediately after Play"
}
