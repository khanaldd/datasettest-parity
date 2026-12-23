# Seed (spec only, not run)
Transmission 4.0.5 on 127.0.0.1:12000 (web UI + RPC /transmission/rpc). No auth or made-up credentials only, none in files.
Before EACH arm set via RPC session-set: alt-speed-enabled=true, alt-speed-down=50, alt-speed-up=60; verify via session-get.
App server setup (excluded from action count): add server 10.0.2.2:12000 http, connect.
Buggy/fixed arms: Server settings > Speed, alternative Download=111 first, then alternative Upload=222, Back; read back session-get.
Website arm: web UI Preferences > Speed, alternative download 111 / upload 222, close; same readback.
