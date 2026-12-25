# jtx Board blank entry on collection change — HOLD (not proven)

- Issue: No issue number retrieved; F-Droid changelog 2.17.04.ose https://f-droid.org/packages/at.techbee.jtx/
- App: jtx Board (at.techbee.jtx) + DAVx5 sync chain (named extra app). Buggy 2.17.03.ose -> fixed 2.17.04.ose.
- Report length: changelog-only, below criteria — flagged HOLD.
- Cap: jtx Board 1/3 (jtx-1815 ready) -> 2/3 if retained; different cause (blank entry vs CREATED reset).
- Actions: 13 honest app actions.

## Blockers (named, not closed)
1. No verbatim user report / issue number retrieved; only F-Droid changelog line verbatim below.
2. Blank entry may be local-only and never sync as blank VTODO — server-saved wrong data UNVERIFIED; if local-only, REJECT.
3. APK pair exact F-Droid archive assets/sizes for 2.17.03.ose/2.17.04.ose unverified (x86_64 expected as jtx-1815 pair, verify).
4. Cleartext chain: DAVx5 base-config cleartextTrafficPermitted=true at v4.4.3.2-ose (jtx-1815); pin contemporary DAVx5-ose. jtx itself local provider.
5. Website equivalence weak/unverified: Nextcloud Tasks web create task directly in target list yields exactly one task; no web 'change collection of new entry' equivalent — state asymmetry.
6. Docker exact: library/nextcloud:35.0.4-apache + Tasks app 0.18.1 to install/record; not run.

## Neutral goal
Create a new task in the target collection (changing collection during creation) so exactly one task with the entered fields exists on the server and no blank task remains.

## App steps (bug step marked where known)
1. (Setup) Configure DAVx5 CalDAV http://10.0.2.2:9445, enable both task collections, sync.
2. Open jtx Board, open source collection.
3. Tap new task.
4. Type title.
5. Add description.
6. Set due date.
7. Set priority/category.
8. Open collection selector.
9. Change collection to target. **BUG STEP: blank entry left behind**
10. Save task.
11. Sync via DAVx5.
12. Open target collection, open task, read fields.
13. Query CalDAV VTODOs in both collections (check.json).

## Website steps
Nextcloud Tasks web: create same task in target list, save, count VTODOs via CalDAV (exactly one, no blank). Asymmetry noted in blockers.

## Saved-data expectation
Right: Exactly one VTODO in target collection with entered fields; no blank VTODO in source collection.
Wrong (buggy): Buggy: extra blank entry/VTODO left in source collection after collection change (server sync unverified).

Status: NOT YET RUN
