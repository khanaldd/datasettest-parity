# Seed (spec only, not run) - batch port 12121
Server openhab/openhab:2.4.0@sha256:8135031d19722acb51e6a1f0647e6b717cc1cce88cfa8db2eca3cea43ac6d6ef on 127.0.0.1:12121 (emulator http://10.0.2.2:12121).
Conf-file seed (bind-mounted ro): items/parity.items, sitemaps/parity.sitemap, services/addons.cfg.
API seed/check per pack: harness waits for GET /rest/items/ParityLamp, attempts PUT /rest/items/ParityLamp create-or-update (logged; OH4 may 401 admin-only), then before EACH arm PUT /rest/items/ParityLamp/state text/plain body `120,100,80` and verifies via GET. Check: GET /rest/items/ParityLamp field state HSB hue,saturation (brightness approx 45 recorded raw, excluded from verdict dict).
No binding/channel/rule. No credentials (made-up only rule; none needed - OH2.4 no auth by default).
Website arm: BasicUI http://127.0.0.1:12121/basicui/app?sitemap=parity, same task: set Color-item slider brightness to about 45 percent, keeping colour.
Expected: buggy {"hue": 0, "saturation": 0}, fixed/website {"hue": 120, "saturation": 100} (normalized; raw state logged).
