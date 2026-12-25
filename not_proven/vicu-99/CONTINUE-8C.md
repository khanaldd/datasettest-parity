# vicu-99 — CONTINUE-8C re-check (2026-12-25 UTC): NOT PROVEN stands, no rerun

Locked full runs 51437801886 and 51475489422: buggy 0/3 wrong,
fixed 3/3 right, website right (second run), second route right.
Raw server reminder in every buggy arm:
{reminder: <new due 10:30>, relative_period: 0, relative_to: due_date}.

Upstream fix commit e925b94a4d (in v2.8.0) shows why no route can
prove this as wrong saved data: the fix only changes local reading
of the reminder — ReminderAlarms.resolveTriggerMillis,
ReminderFormat.format, ReminderPickerDialog editability, and a new
TaskReminder.isRelative. The server's relative reminder was always
correct; the buggy build displayed/rang it at the stale absolute
time the server had filled in. Display/alarm-only, not wrong saved
server data. No alternate pin or route changes that.

Note: second route in 51475489422 carried an extra stale absolute
reminder beside the correct relative one (1 of 8 buggy arms across
the two full runs, same route as the buggy arms — second-route flag
is ignored by prove_vicu99.do_task). Nondeterministic, not 3/3.

Verdict remains NOT_PROVEN 0/3 / 3/3 / website True, verified
steps 14. Stays in not_proven/ only.
