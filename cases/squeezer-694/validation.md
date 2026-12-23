# Validation - NOT YET RUN
Screening only: no APK downloaded, no emulator/Docker started, nothing reproduced.
To prove: install before APK on x86_64 emulator, run app steps (Settings/Alarm Clock route) against seeded LMS+squeezelite over port 12805, read back check.json endpoint and compare wrong value 540; repeat fresh with after APK and with website, both must give 32400. Downgrade per gates in bug.md/AUDIT.md if buggy arm blocks/errors or saves 32400 via Settings route, or honest recount changes tier.
