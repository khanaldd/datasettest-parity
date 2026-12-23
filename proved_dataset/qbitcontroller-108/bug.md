# qbitcontroller-108 — Adding a torrent no longer respect default management mode (READY-B)
- Issue: https://github.com/bartuzen/qBitController/issues/108 opened 2023-11-12 by Matth7878, 69w captured body.
- Fix: Fix commit 30b7113d1f "Fix default Auto TMM option not working / Closes #108" 2023-12-13; first release v0.8.3 2024-01-06. Diff: buggy app always sent savePath, forcing manual TMM on qBittorrent 4.6; fixed app sends savePath=null when autoTmm is default(true). Maintainer comment: works on qBittorrent 4.5.0, not 4.6.0 - pin server 4.6.0.
- Before: v0.8.2 (2023-09-18). After: v0.8.3 (2024-01-06). Official GitHub release APKs, single universal APK each (no per-ABI splits); x86_64 = no abiFilters/native-lib restriction seen at tags, VERIFY native libs + signer match at download. NOT downloaded.
- Cleartext http://10.0.2.2:9601: before: network_security_config base-config cleartextTrafficPermitted=true at exact tag v0.8.2 (manifest networkSecurityConfig); after: network_security_config at exact tag v0.8.3 (same config file present; verify content at download).
- Server: linuxserver/qbittorrent:4.6.0 (exact tag verified present on Docker Hub at screening), host 127.0.0.1:9601->8080.
- Website same task: qBittorrent 4.6.0 WebUI add-torrent dialog, same magnet + category, management mode Default/Automatic -> auto_tmm=true.
- Honest post-sign-in actions: 7 (tier B sub-12 labelled; sign-in/server setup excluded, no padding).
- Cap: qBitController 0 existing + this = 1/3.
- Short report flagged: substantive ~40w + template; short-clear precedent vicu-99 34w READY, tremotesf-53 39w READY-B. Tier B sub-12 labelled.
- NOT reproduced. Screening only, NOT YET RUN.

## App steps
1. Tap + (add torrent)
2. Tap magnet/link field
3. Type/paste seeded magnet link (dn=Parity Auto TMM 108)
4. Tap category field
5. Tap seeded category parity-cat (has its own save path)
6. Leave management mode = Default
7. Tap Add

## Check
{
  "endpoint": "/api/v2/torrents/info",
  "method": "GET",
  "field": "[].auto_tmm + [].save_path",
  "right": "auto_tmm=true, save_path=<category path>",
  "wrong": "auto_tmm=false (manual), save_path=<default path sent by app>",
  "note": "NOT YET RUN; seed category with distinct save path + global default_auto_tmm_enabled=true"
}
