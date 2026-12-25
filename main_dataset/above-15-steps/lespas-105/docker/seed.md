# Seed — lespas-105 (NOT YET RUN)
- Start compose with NEXTCLOUD_PASSWORD set to a made-up password (env only, never commit).
- Server: http://127.0.0.1:12405 on host; emulator app server URL http://10.0.2.2:12405.
- Account: admin `parity` created by NEXTCLOUD_ADMIN_USER/PASSWORD on first start. No Nextcloud server app needed for Les Pas (WebDAV only).
- Device fixture (not counted as actions): push five JPEGs named 20230128_120001.jpg, 20230128_120002.jpg, 20230128_120003.jpg, 20230128_120004.jpg, 20230128_120005.jpg to emulator gallery (e.g. /sdcard/Pictures) and trigger media scan before each run; identical files for website upload.
- Reset between runs: delete the album/folder on server (web UI or WebDAV) and in app, or wipe ./data and restart; re-push fixture if consumed/moved.
- Website run: same account, Files web, create folder "Parity LesPas 105", upload same five files.
- Verify at prove time: Les Pas login accepts http://10.0.2.2:12405; album server folder path via WebDAV root PROPFIND; picker type per version (2.7.2 PickVisualMedia vs 2.7.3 GetContent) and whether emulator Android exposes original names to PickVisualMedia (repro gate).
