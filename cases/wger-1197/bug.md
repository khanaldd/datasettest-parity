# wger-1197 — German locale macro-goal edit multiplies unchanged values by 10
- Status: PROVING IN PROGRESS, NOT PROVEN. Parent-directed top-down attempt
  2026-12-24 (ranked full 22-24) despite REJECT label/cap/shape gates.
- Issue: https://github.com/wger-project/flutter/issues/1197 (Ewin7,
  2026-05-17, iPhone 12 mini, app 1.11.0, server 2.6.0a2). Verbatim in
  bug-report.txt. Android repro to be established by locked runs (shared
  Flutter form code; fix widget test is platform-independent).
- Fix (re-verified 2026-12-24 via GitHub API): commit
  814c1cb9159cddbfa98747671f496934d57848de "Properly handle localized
  inputs in the goal macros widget / Closes #1197" (2026-05-20).
  lib/widgets/nutrition/forms.dart: initialValue val.toString() ("2000.0")
  -> numberFormat.format(val) ("2.000" de); onSaved de-parses initial
  string with '.' as thousands separator, so unchanged goals save x10.
  Fix adds de-locale no-op-save widget test (2000/150/250/70).
- Pair: buggy 1.11.0 app-release.apk 102,965,067 B (reported; compare
  1.11.0...814c1cb9 ahead 59 = fix absent); fixed 2.0.0 app-release.apk
  95,788,213 B (first stable after 1.11.0, 2026-06-16; compare
  814c1cb9...2.0.0 ahead 400 behind 0 = fix contained). Official GitHub
  releases; x86_64/signer checked in workflow download step.
- Server: wger/server:2.6.0-alpha2 digest-pinned (index sha256:71b650c6..., reporter exact)
  + PowerSync journeyapps/powersync-service:1.23.3 (app 2.0 offline sync)
  + postgres:15.14-alpine + redis:7.4-alpine + nginx:1.27-alpine,
  adapted from official wger-project/docker @ cbf30f5d2081 (2026-06-17).
  2.6.0 stable cannot serve buggy 1.11 (MIN_APP_VERSION=2.0.0, /api/v2/login
  removed 2026-05-16) and server 2.5 cannot serve fixed 2.0 (MIN_SERVER=2.6,
  allauth+PowerSync), so alpha2 is the only single-server pin for both arms;
  buggy logs in via the app API-token route, fixed/website via password. One-time setup-powersync-storage run by harness seed.
- Cleartext http://10.0.2.2:12960: no cleartextTrafficPermitted in
  network_security_config at either tag, but http ^1.6.0 dart:io stack at
  both tags (wger-990/1084 precedent: login+sync over http worked).
  Verified by login in explore, not assumed.
- Locale: device/app locale de-DE set by harness before launch
  (cmd locale set-app-locales + system_locales + persist.sys.locale);
  German UI labels in dumps are the evidence it took effect.
- Check: GET /api/v2/nutritionplan/ goal_energy/goal_protein/
  goal_carbohydrates/goal_fat for plan Parity1197.
  Wrong (buggy): 20000/160/2500/700. Right (fixed+website):
  2000/160/250/70. Second route (buggy, save unchanged): 20000/1500/2500/700.

## Neutral goal
In German locale, create nutritional plan Parity1197 with macro goals
energy 2000, protein 150, carbohydrates 250, fat 70, then edit the plan
changing only the protein goal to 160 and save.

## Journey (locked count from explore/full dumps, step = one agent action incl login)
Login custom server + Nutrition tab + add plan + description + goal-type
Basic + 4 macro fields + save + open/edit plan + change protein + save.
Exact verified count reported from locked run; ranked 22-24 is an estimate.

## Proving findings 2026-12-25 (explore, not proven)
- Fix/pair verified: fix commit 814c1cb9 closes #1197; buggy 1.11.0 /
  fixed 2.0.0 official universal APKs (x86_64 libs verified in CI).
- No single server serves both apps: buggy 1.11 on server 2.6 stable is
  blocked ("Aktualisierung erforderlich", min-app-version; explore
  51725031875); fixed 2.0 on reporter server 2.6.0-alpha2 gets 404 on
  POST /allauth/app/v1/auth/login (explore-fixed 51723678148). Two
  era-pinned servers used, disclosed: alpha2 :12960 buggy, 2.6 :12961
  fixed+website. Same task, same API check fields.
- Cleartext http://10.0.2.2 login works both apps (German UI).
- Trigger refinement: plan fetched fresh from server has int goals, edit
  form shows "2000", save is RIGHT (explore 51726477389, 21 steps). First
  edit-save assigns parsed doubles to the local plan; second edit form
  populates "2000.0" -> de parse x10. Journey therefore edits protein
  150->160, saves, edits 160->170, saves. Right protein=170.
- Website create on alpha2 saved right goals (51722989784); edit route
  (settings button) still being wired; website now on 2.6 stack.
- Buggy explore 51728185696: 23 steps, second edit form shows
  2000.0/160.0/250.0/70.0, saved 20000/170/2500/700 (WRONG x10).
- Fixed explore 51731953111: 26 steps, edit form 2.000/160/250/70,
  saved 2000/170/250/70 (RIGHT).
- Website create right goals on 2.6 (51728963559) and alpha2
  (51756454491), but plan-detail settings/edit dialog is a no-op in
  headless runs on both stacks (mouse/focus/JS/force clicks, reload,
  FAB, text clicks; no dialog inputs, no failed requests). Website
  edit oracle NOT yet passed; full verdict pending that.

## Final status 2026-12-25: NOT_PROVEN, nothing pushed to proven folders

- Buggy 1.11.0 wrong 3/3 in full runs 51757969214 and 51772208216
  (23 steps, 20000/170/2500/700); explore 51762443442 same.
- Fixed 2.0.0 right in explore 51762455031 (26 steps, 2000/170/250/70);
  fixed 3/3 never completed (intermittent in-app error dialog at
  setup/edit in full runs).
- Website oracle blocked: create saves right goals, plan-detail settings
  edit is a no-op in headless React frontend on both server pins
  (website_right=false every run). No API substitute used.
- Two era-pinned servers required (alpha2 buggy / 2.6 fixed+web);
  no single server serves both apps.
