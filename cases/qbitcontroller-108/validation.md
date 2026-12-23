# Validation - NOT YET RUN
Screening only: no APK downloaded, no emulator/Docker started, nothing reproduced.
To prove: install before APK on x86_64 emulator, run app steps against seeded linuxserver/qbittorrent:4.6.0 over http://10.0.2.2:9601, read back check.json endpoint and compare wrong value; repeat fresh with after APK and with website, both must give right value. Downgrade per gates in bug.md/AUDIT.md if buggy arm blocks/errors instead of saving wrong value, or honest recount changes tier.
