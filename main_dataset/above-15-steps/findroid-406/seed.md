# Seed spec (not run)
Made-up test account only; admin/test passwords via env at prove time, never in files.
One ~60-minute low-bitrate movie file (e.g. 320x240, small download) in a Jellyfin
Movies library, no prior UserData. Runtime ~60min is load-bearing: server idle-stop
position (~5-10min) must be >5% and <90% of runtime (MinResumePct/MaxResumePct
defaults) or the bug is masked. Record item id + runtime ticks.
Emulator server URL: http://10.0.2.2:12808. Website oracle: http://127.0.0.1:12808.
Prove protocol: finish offline, go online/sync, leave app open, no further playback,
wait >=11 min, then read UserData. Immediate readback is invalid (buggy build looks
correct until idle timer fires). Repeat 3/3 per build; reset UserData between runs.
