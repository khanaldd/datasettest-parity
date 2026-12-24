# jtx-1583 — PROVEN

Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51609151829

- Buggy (jtx 2.09.01.ose) 3/3 wrong: duplicated child copy saved with
  `copy_related_to=absent`, description `Copy edited 1583`.
- Fixed (jtx 2.10.01.ose) 3/3 right: copy `copy_related_to=parent`.
- Second route (buggy, More-menu first) wrong: `absent`.
- Website (Nextcloud 31.0.4 + Tasks 0.18.1, Add subtask + Duplicate task)
  right: copy `copy_related_to=parent`, description `Copy edited 1583`.

Oracle: CalDAV VTODO RELATED-TO of the edited copy vs parent UID.
Screenshots in evidence/screenshots/.
