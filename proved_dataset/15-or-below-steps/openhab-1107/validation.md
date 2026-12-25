# Validation — PROVEN

- Case: openhab-1107 (openHAB Android setpoint Fahrenheit value sent without unit, stored as Celsius)
- Issue: https://github.com/openhab/openhab-android/issues/1107
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51758633652
- Artifact: evidence-openhab-1107-full-51758633652
- Counts: {"buggy_wrong": "3/3", "fixed_right": "3/3", "website_right": true, "second_route_after": {"fahrenheit": 161.6}}
- Verified full steps (primary typed route, incl. server setup): 14
  1. Tap SKIP 2. Tap GO TO SETTINGS 3. Tap Local 4. Tap Local server URL
  5. Type server URL 6. Tap OK 7. Back 8. Back to sitemap
  9. Tap setpoint down-arrow 10. Tap picker value 11. Ctrl+A
  12. Type 72 13. Enter (commit picker value) 14. Tap SET
  Band: 15-or-below-steps; also in 10-or-above-steps (>=10).
  Second route (increment) is bug-forced long: buggy dialog opens at
  min 50, so 22 increment taps to 72 (32 full); not used for banding.
- Seed: Thermostat_Setpoint = 21.111111 °C (70 °F), item SD pattern
  [%.0f %unit%] with SI locale (item unit °C), sitemap Setpoint label
  [%.0f °F] (display/picker °F), linked to dummy Nest thermostat
  set_point channel (made-up credentials, thing OFFLINE, autoupdate).
  Server openHAB 2.4.0 pinned digest + official 2.4.0 addons .kar
  from Maven Central (online addon repo dead).

| run | method | before (API) | after (API) |
|---|---|---|---|
| buggy-1 | typed | 21.111111 °C = {"fahrenheit": 70.0} | 72.0 °C = {"fahrenheit": 161.6} |
| buggy-2 | typed | 21.111111 °C = {"fahrenheit": 70.0} | 72.0 °C = {"fahrenheit": 161.6} |
| buggy-3 | typed | 21.111111 °C = {"fahrenheit": 70.0} | 72.0 °C = {"fahrenheit": 161.6} |
| fixed-1 | typed | 21.111111 °C = {"fahrenheit": 70.0} | 22.222... °C = {"fahrenheit": 72.0} |
| fixed-2 | typed | 21.111111 °C = {"fahrenheit": 70.0} | 22.222... °C = {"fahrenheit": 72.0} |
| fixed-3 | typed | 21.111111 °C = {"fahrenheit": 70.0} | 22.222... °C = {"fahrenheit": 72.0} |
| second-route | increment | 21.111111 °C = {"fahrenheit": 70.0} | 72.0 °C = {"fahrenheit": 161.6} |
| website | BasicUI setpoint up x2 | 21.111111 °C = {"fahrenheit": 70.0} | 22.222... °C = {"fahrenheit": 72.0} |

Buggy APK 2.4.0 (vc91) sends bare "72" -> stored 72 °C = 161.6 °F.
Fixed APK 2.6.0 (vc114) sends "72 °F" -> stored 72.0 °F.
Website BasicUI sends 70.9999998 °F then 71.9999998 °F -> 72.0 °F.

Evidence: verdict.json + evidence/ in this folder; full screenshots/UI
dumps in the workflow artifact linked from the run.
