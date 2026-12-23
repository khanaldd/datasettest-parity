# AUDIT squeezer-694 (AR4, screening only, NOT PROVEN)
- Verbatim: 63w user report captured word-for-word in bug-report.txt; maintainer route/fix comments captured in staging evidence.
- App fix: 4e177b2a in app InputTimeDialog, ancestor 2.2.5 not 2.2.4, clone-verified.
- Wrong saved not missing: alarm time 540 vs 32400 on LMS server, API-readbackable.
- Website correct: LMS web UI player Alarm Clock same task.
- Pair: F-Droid archive 2.2.4 vc97 -> 2.2.5 vc100, fdroiddata builds evidenced, universal/no-native, cleartext true exact both tags. Size/SHA/signer UNKNOWN until download-OK.
- Docker: LMS 8.2.0 contemporary digest-pinned amd64; squeezelite aux digest-pinned. Ports 12805/12806.
- Cap/dedupe: Squeezer 1/3, no duplicate in merged 228.
- Actions: 6 floor/9 ceiling tier B, no padding, setup excluded.
- Gates at prove: Settings route only, seeded player alarms cleared, x86_64/signer/size capture, device recount.
