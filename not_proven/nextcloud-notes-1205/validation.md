# Validation — NOT_PROVEN (buggy saves right title on primary route)

- Case: nextcloud-notes-1205
- Status: NOT_PROVEN. Not counted as proven.
- Pair: Notes Android 3.4.1 (buggy) -> 3.4.2 (fixed); server Nextcloud
  20.0.9 + Notes server 4.0.4 (pinned from official v4.0.4 tarball,
  verified `notes: 4.0.4` in run), Files companion SSO.
- Buggy explore x4 (51319330364, 51735847148, 51738625566, 51748679935):
  create note first line "# Test" + body, back to save -> server title
  "Test", filename "Test.txt" (RIGHT, not "# Test.md"). Repeated with
  Notes server 4.3.1 (appstore latest) and pinned 4.0.4; same result.
  file_suffix/fileSuffix .md settings (app + user via occ) did not take
  effect; file remains .txt and server strips the heading marker.
- Website: not right — run 51748691110 created empty "New note.txt"
  (CodeMirror typing did not land); oracle not established.
- Verdict: primary buggy route consistently saves right data, so no
  buggy-wrong evidence; NOT_PROVEN. No full run dispatched.
