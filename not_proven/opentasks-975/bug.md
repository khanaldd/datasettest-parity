# opentasks-975 — checklist parsing deletes description lines starting []

Status: HOLD (screening only, NOT PROVEN, not ready-to-prove). No APK downloaded, no Docker/emulator run, no PC access.

## Identity
- App: OpenTasks (dmfs/opentasks) + DAVx5 sync
- Server/website: Nextcloud Tasks (CalDAV VTODO)
- Issue: https://github.com/dmfs/opentasks/issues/975
- Verbatim report words: >600 (partial retrieval; full body must be re-fetched verbatim before proof)
- Honest post-sign-in actions (draft recount, login/setup/verification excluded): 14

## Bug in one line
Task description containing a line starting [] loses that line and all following lines when OpenTasks saves/syncs; website entry preserves full DESCRIPTION.

## Why wrong saved data (API-visible, predicted)
Check field: VTODO DESCRIPTION (CalDAV REPORT/GET). Before-APK predicted to differ from website/after-APK only in that field; all other seeded fields must match. If save is merely blocked/not persisted, downgrade to REJECT.

## Journey (same task app + website, neutral wording, no failure hint)
1. Open task list
2. Create task
3. Enter title
4. Open description
5. Type line 1
6. Type []- Line 2
7. Type line 3
8. Type line 4
9. Set due date
10. Set priority
11. Add category
12. Save task
13. Trigger DAVx5 sync
14. Reopen task

Anti-workaround: fresh form/entity each run; do not correct the field via website/API between app save and check.

## Expected vs actual (predicted)
- Website + after APK: correct value for VTODO DESCRIPTION (CalDAV REPORT/GET).
- Before APK: wrong value as described above.

## Blockers / unknowns
- Full verbatim body truncated in screening retrieval
- Fix PR/version pair unverified (PR #950 referenced, first-fixed release unknown)
- Official APK pair x86_64/cleartext unverified; DAVx5 chain required
- Docker exact Nextcloud+Tasks tag unverified
- Journey creation path in-app vs seeded import must be confirmed deterministic
- Cleartext http://10.0.2.2:9479 unverified in actual APKs.
- Determinism must be shown by direct reproduction (hand/fixed tap script), never AI wandering.

## RESOLUTION-E holds (2026-12-22, screening only, NOT PROVEN)
REJECT. Full verbatim retrieved https://github.com/dmfs/opentasks/issues/975 (OpenTasks 1.2.4, DAVx5 3.3.6-ose, Radicale 1.1.6-1; [] line + following lost). No linked fix: #950 is rework issue cited by reporter, last archive release 1.3.1 2021-03-01 https://apt.izzysoft.de/fdroid/index/apk/org.dmfs.tasks?repo=archive . Recount 10 max (list, create, title, description, type multiline as one field, due, priority, category, save, sync; reopen=readback). Radicale has no website same-task; Nextcloud substitution changes server. Cleartext would be DAVx5 chain, not app.


## CONTINUE-3D attempt 2026-12-25
CONTINUE-3D attempt despite shape/label (Radicale/no-website in report; NC Tasks web is same CalDAV VTODO task). Pair 1.2.4/1.3.0. Seed VTODO description with [] line, app edit+save+DAVx5 sync; website NC Tasks create+description. Steps incl DAVx5 login ~13 pack, verify locked.
Wrong {'description': 'Line 1'} Right {'description': 'Line 1\n[]- Line 3\nLine 4\nLine 5'}
