# Validation - NOT YET RUN
Screening only: no APK downloaded, no emulator/Docker started, nothing reproduced.
To prove: seed Transmission alt-speed-enabled=true down=50 up=60; install before APK on x86_64 emulator, run app steps download-then-upload against port 12000, read back check.json session-get and compare wrong (222,60); repeat fresh-seeded with after APK and with website, both must give (111,222). Downgrade per gates in bug.md/AUDIT.md if buggy arm blocks/errors, saves (111,222), order differs, or parent rules dup-cause vs tremotesf-53.
