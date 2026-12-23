# Seed (spec only, not run)
LMS 8.2.0 on 127.0.0.1:12805; seeded squeezelite player ParityPlayer connected via slimproto 3483 (host 12806), note playerid/MAC via JSON-RPC players query.
App server setup (excluded from action count): add server manually 10.0.2.2:12805 if discovery fails on emulator, select ParityPlayer.
Delete all alarms for ParityPlayer before each arm (JSON-RPC alarm delete / web UI). Timezone Etc/UTC everywhere, 24h picker.
Buggy/fixed arms: Settings > Alarm Clock route only (not 3-dot menu), add alarm 9:00, read back alarms query time field.
Website arm: LMS web UI http://127.0.0.1:12805/ Settings > Player (ParityPlayer) > Alarm Clock, add 9:00, same readback.
Made-up credentials only, none in files.
