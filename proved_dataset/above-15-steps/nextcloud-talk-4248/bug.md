# nextcloud-talk-4248 — Custom message-reminder date saved on wrong weekday
- Status: READY-TO-PROVE (caveat: wrong date is shown in confirmation dialog before final tap; agent may notice/retry — record that at proof). NOT YET RUN. Screening only.
- Issue: https://github.com/nextcloud/talk-android/issues/4248 opened 2024-09-19 by migulen (public user), closed 2024-09-27. ~189 words verbatim.
- Fix: PR #4273 "[Bug Fix] Fix wrong value when choosing custom reminder date" merged 2024-09-27, merge commit 246d49602471075169c0d7ed7d18917f1dbcc46d, body "fix #4248". First fixed release v20.0.3 (2024-11-11; v20.0.2 shipped 2024-09-26 before merge). Maintainer comment: fix in 20.0.3.
- Before: Talk Android v20.0.1 (reported). Server: Nextcloud 28.0.10, Talk (spreed) 18.0.11 (reported exact).
- Mechanism (reporter + code in thread): DateTimePickerFragment passes weekInYear with day-of-month; Calendar WEEK_OF_YEAR override lands on today's weekday in target week. Example Thu 19/09 pick Mon 23/09 16:48 -> saved/shown Thu 26/09 16:48.
- Website: Talk web has custom-date reminder dialog (spreed PR #10202 "Use a dialog for custom date form instead of including it in the action menu"); reminder API GET/POST /ocs/v2.php/apps/spreed/api/v1/chat/{token}/{messageId}/reminder.
- APKs: F-Droid/Izzy archive com.nextcloud.talk2 20.0.1 and 20.0.4 both list ABIs arm64-v8a, armeabi-v7a, x86, x86_64. 20.0.3 not in archive listing; GitHub release assets exist for both 20.0.1 and 20.0.3 (official). Prefer archive pair 20.0.1->20.0.4 (contains fix) for signer match, note first-fixed 20.0.3. Cleartext: network_security_config base-config cleartextTrafficPermitted="true" at tags v20.0.1, v20.0.3, v20.0.4 (source-verified) => http://10.0.2.2 allowed.
- Docker: library/nextcloud:28.0.10-apache tag verified on Docker Hub; install spreed 18.0.11 exactly at seed, record version.
- Action count: 15 (medium). Date is relative: target = run-date + 10 days at 16:48 (weekday differs from today unless +10 mod7=3... +10 mod7=3 so weekday always differs). Wrong = same weekday as run-date in target week, 16:48; compute both timestamps at seed/proof and record. Deterministic given run date/timezone; pin emulator TZ.
- Cap: Talk 1/3 in this slice (4195 maintainer/short rejected prior, not counted).

## Neutral goal (no failure hint)
In conversation "Parity Talk 4248", send the message "Parity reminder message 4248", then set a reminder for that message for [target date = today+10 days] at 16:48 using the custom/personalized date option.

## App steps (one per line, from first screen after sign-in)
1. Tap conversation "Parity Talk 4248"
2. Tap message input field
3. Type "Parity reminder message 4248"
4. Tap send
5. Long-press the sent message
6. Tap "Remind me later" / reminder action
7. Tap custom/personalized date option
8. Tap target date (today+10) in calendar
9. Tap OK/confirm date
10. Set hour to 16
11. Set minute to 48
12. Tap OK/confirm time
13. Tap set/confirm reminder in dialog
14. Tap back to conversation list
15. Reopen conversation "Parity Talk 4248"

## Website steps (same task, roughly same order)
1. Open Talk conversation "Parity Talk 4248"
2. Send message "Parity reminder message 4248"
3. Open message actions
4. Choose remind-me-later
5. Choose custom date
6. Pick target date (today+10) 16:48
7. Confirm/save reminder

## Saved data
Buggy app: reminder timestamp = same-weekday-as-today in target week 16:48 (not target date). Fixed app and website: reminder timestamp = target date 16:48. Check via GET reminder API above; reset/delete reminder between routes, fresh message per route preferred.
