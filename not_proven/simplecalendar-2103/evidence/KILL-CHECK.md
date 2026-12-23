# simplecalendar-2103 website kill-check FAILED (NOT PROVEN)

Verified steps: floor 20 / ceil 24 honest actions (not >20 floor).
APK arms NOT run: hard website-first kill-check failed at every pin tried.
- NC31.0.8 / Calendar 5.5.24: "Update this and all future" handler hangs
  before PUT, server unchanged Mon14 Tue17 Thu14 Fri14 (51445780351).
- NC32.0.15 / Calendar 6.6.8: "Update entire series" recreates Wed 16:00
  (51452006648) state Mon16 Tue17 Wed16 Thu16 Fri16 != right.
- NC34.0.6 / Calendar 6.7.2: same Wed recreation (51453359137).
Right data Mon16 Tue17 Thu16 Fri16 is not produced by the website oracle;
no API-oracle substitute used. Demoted READY-A -> HOLD (oracle-invalid).
