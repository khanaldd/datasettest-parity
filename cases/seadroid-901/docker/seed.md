# Seed — seadroid-901
- Compose: seafileltd/seafile-mc:9.0.10 + mariadb:10.6 + memcached:1.6.18, 127.0.0.1:12951, emulator http://10.0.2.2:12951 (cleartext permitted at app tag).
- Made-up admin parity901@example.com in compose (disposable CI server only).
- Harness seeds via API each run: delete/recreate library Parity901, mkdir Shared, create report-parity901.txt, assert zero share links. Reset = fresh library per run + fresh APK install.
