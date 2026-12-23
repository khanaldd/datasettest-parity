# Resolution g2 — etar-1904: HOLD

Verdict: **HOLD** (not proven; nothing downloaded/run). Do not promote until the three unverified links below are evidenced.

## Resolved
- **TZ determinism: RESOLVED as a pin.** Issue comments: multiple GMT-4 (US Eastern) users reproduce; a maintainer could not; maintainer hypothesised UTC handling in DatePicker; fix APK confirmed by users in-thread: https://github.com/Etar-Group/Etar-Calendar/issues/1904 . Mechanism is consistent with UTC-midnight picker value converted into a negative-offset local zone landing on the previous day. Pin emulator timezone to America/New_York, set Etar home timezone to the same, choose a future date away from DST transitions, event 10:00-11:00. Do NOT run in UTC or a positive-offset zone (bug may vanish). Record device TZ, Etar home TZ, and chosen date at proof.
- **Report/fix:** verbatim report in bug-report.txt (~110 substantive words, clear); reported 1.0.49 F-Droid, regression vs 1.0.48; PR #1909 per pack, users confirmed fix APK in issue; 1.0.50 is the claimed first fixed release (pack timing evidence).
- **Actions recount: 12 post-sign-in floor retained**, excluding DAVx5 setup (second-app setup), location (optional, removed from count), and post-save verification. Counted: new event, title field, type title, calendar selector, choose synced calendar, start-date field, select date, confirm picker, start-time field, set/confirm 10:00, end-time set/confirm 11:00, save — UI may split hour/minute or confirms, which only adds; if the real UI collapses below 12, downgrade.
- **Cap: 3/3 note.** Per COUNTS/audit this fills the Etar cap (existing etar cases + this one = 3 of max 3); duplicate copies count once. Promoting it consumes the last Etar slot; no further Etar case may be added. Cap itself is not a blocker.
- Wrong saved data (DTSTART one day early) vs Nextcloud Calendar web (correct date) and determinism under the TZ pin are sound in principle; wrong date is visible pre-save (agent may self-correct — record at proof).

## Still blocking (unverified in this pass)
1. **Etar APK pair:** F-Droid archive URLs in apk-*.txt (candidate ws.xsoh.etar_49.apk / _50.apk) remain UNVERIFIED — versionCodes, sizes, signer, x86_64/universal not evidenced. Package page: https://f-droid.org/packages/ws.xsoh.etar/ . Need archive listing evidence for both exact versions before READY.
2. **DAVx5 chain:** Etar has no sync; DAVx5 must be pinned to an exact contemporary version/APK (x86_64/universal, signer) and its cleartext behaviour to http://10.0.2.2:12804 evidenced from its manifest/network-security-config at that tag. Neither is in the pack; DAVx5 manual settings page does not establish cleartext: https://manual.davx5.com/settings.html . A second unpinned app is not a prove-time detail.
3. **Docker/server:** nextcloud:31.0.8-apache exact tag not verified in this pass (Docker Hub official image page lists only current supported tags: https://hub.docker.com/_/nextcloud/ ), and the Nextcloud Calendar web app is not in the base image — seed must evidence exact tag existence plus Calendar app install/enable version, or the website route cannot be run as specified. CalDAV (core dav) alone does not give the website task.

## Criteria
Verbatim yes; app fix yes (PR #1909/1.0.50 claimed); wrong saved yes; website correct in principle; actions 12; deterministic only under negative-offset TZ pin; APK pair NO; Docker NO (exact tag + Calendar app); cap 3/3 filled, allowed.
