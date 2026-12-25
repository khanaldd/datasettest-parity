# Validation — NOT_PROVEN

- Case: opentasks-829
- Buggy 1.1.20 (vc76000) moved task List 1 -> List 2 correctly (task_in=[List 2] only) in locked explore repeats: 51753274203 (undated seed), 51755226933 (restore-wait/resync cycles), 51757962436 (dated DTSTART/DUE seed), 51760321127 (recurring RRULE seed). Buggy wrong 0/4 explores; fixed/website: website right 51737662880 (task_in=[List 2]).
- Why: reporter ran "latest beta" with recurrence-instance support (issue #829 comments); fix 620f24e deleted-instance creation. Stable 1.1.20 + DAVx5 4.4.3.2 companion does not reproduce (modern DAVx5 deletes server copy). No official pre-fix beta APK in F-Droid archive; contemporary DAVx5 companion not pinned. NOT PROVEN, do not count.
- Steps: full-agent journey ~20 incl DAVx5 login (not verified band, not proven).
