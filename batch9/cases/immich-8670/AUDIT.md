# Audit verdict — immich-8670 (M merge 2026-12-22, screening only, NOT PROVEN, nothing run/downloaded)

- Verdict: **HOLD-B**
- Honest report words: ~110 (short-clear precedent vicu-99 34w READY-A; not rejected solely for short)
- Honest post-sign-in actions: 8
- Assigned host port: 12902 (127.0.0.1 only; emulator http://10.0.2.2:12902)
- Best pack copied from: `parity-new-bugs-staging-M2/immich-8670` (M4 duplicate discarded, M2 pack superior: verbatim + resolved pair)
- Reason: best pack M2 (verbatim, PR32460, v3.3.6->v3.4.0 x86_64, cleartext both) supersedes M4 pair/first-fixed conflict; HOLD: iOS-origin report, Android repro only later comment (B21/M4), prove gate Android buggy 3/3; Immich ready cap stays 2/3

## O1 resolution 2026-12-22 — READY-B (screening only, NOT PROVEN)
- Android repro explicit: issue comment 2026-08-09 Android v3.1.0 insert coordinates + Update = nothing changes; comment 2026-10-12 Android v3.3.1 type lat/lon + update = no location, 0/0 sidecar, lat/lon NULL (minimized, corroborated); PR #32460 reproduced Pixel 7 Android 17 + Pixel 5 Android 14.
- Route corrected: tap Update WITHOUT keyboard Done; buggy loses both fields (null), 8 actions tier B.
- Verdict: **READY-B**. Cap Immich 3/3. See ../RESOLUTION-O1.md.
