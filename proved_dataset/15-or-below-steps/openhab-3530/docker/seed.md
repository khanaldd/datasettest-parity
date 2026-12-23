# Seed (spec only, not run) - batch port 12120
Server openhab/openhab:4.1.0@sha256:d40567ac1a36914b470e97831ec4537d94215367fccb28fb93fe205e60a84c27 on 127.0.0.1:12120 (emulator http://10.0.2.2:12120).
Conf-file seed (bind-mounted ro): items/parity.items, sitemaps/parity.sitemap, services/addons.cfg, services/runtime.cfg.
API seed/check per pack: harness waits for GET /rest/items/Test_Item, attempts PUT /rest/items/Test_Item create-or-update (logged; OH4 may 401 admin-only), then before EACH arm PUT /rest/items/Test_Item/state text/plain body `0` and verifies via GET. Check: GET /rest/items/Test_Item field state (float, rounded 8dp).
No binding/channel/rule. No credentials (made-up only rule; none needed - implicit user role).
Website arm: BasicUI http://127.0.0.1:12120/basicui/app?sitemap=parity, same task: drag/key slider (min0 max1 step0.1) to far right/max, release.
Expected: buggy {"state": 0.90000004}, fixed/website {"state": 1.0} (normalized; raw state logged).
