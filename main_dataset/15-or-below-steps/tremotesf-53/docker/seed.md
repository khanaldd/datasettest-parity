# Seed (spec only, not run) — adapted port 12001 (pack draft was 9597)
Transmission 3.00 on 127.0.0.1:12001 (web UI + RPC /transmission/rpc). No auth or made-up credentials only, none in files.
Before EACH arm set via RPC session-set: alt-speed-enabled=false, alt-speed-down=50, alt-speed-up=50; verify via session-get.
App server setup (excluded from action count): add server 10.0.2.2:12001 http, connect.
PROVE GATE (pack): 2.3.2 has no usesCleartextTraffic; RPC is native Qt/libtremotesf, so http connect must succeed — if blocked, downgrade HOLD.
Buggy/fixed arms: Server settings > Speed, tap Alternative speed limits checkbox (enables fields), alternative Download=111 first, then alternative Upload=222, Back; read back session-get.
Expected: buggy {enabled:true, down:111, up:111}; fixed/website {enabled:true, down:111, up:222}.
Website arm: web UI Preferences > Speed, enable alternative speed limits, download 111 / upload 222, close; same readback.
