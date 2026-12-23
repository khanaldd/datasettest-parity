# Seed (spec only, not run) - batch port 12122
Server openhab/openhab:2.4.0@sha256:8135031d19722acb51e6a1f0647e6b717cc1cce88cfa8db2eca3cea43ac6d6ef on 127.0.0.1:12122 (emulator http://10.0.2.2:12122).
Conf-file seed (bind-mounted ro): items/parity.items, sitemaps/parity.sitemap, services/addons.cfg.
API seed/check per pack: harness waits for GET /rest/items/Thermostat_Setpoint, attempts PUT /rest/items/Thermostat_Setpoint create-or-update (logged; OH4 may 401 admin-only), then before EACH arm PUT /rest/items/Thermostat_Setpoint/state text/plain body `70 °F` and verifies via GET. Check: GET /rest/items/Thermostat_Setpoint field state, parsed to Fahrenheit (round 1dp; raw state logged).
No binding/channel/rule. No credentials (made-up only rule; none needed - OH2.4 no auth by default).
Website arm: BasicUI http://127.0.0.1:12122/basicui/app?sitemap=parity, same task: set thermostat setpoint to 72 degrees Fahrenheit (seed 70 F).
Expected: buggy {"fahrenheit": 161.6}, fixed/website {"fahrenheit": 72.0} (normalized; raw state logged).
