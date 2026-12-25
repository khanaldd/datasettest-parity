# connectyou-104 — new contact added to wrong account, never syncs (HOLD-A, screening only, NOT PROVEN)
- Issue: https://github.com/you-apps/ConnectYou/issues/104 (2023-03-13, 153w incl template, user Tobias-Lauerbach, Connect You 2.3/Android 13; bug-report.txt)
- Wrong server-saved data: new contact created with DAVx5 account selected is added to a different/new local account, so it never reaches the CardDAV server (missing server entry). Correct: contact in selected DAVx5 account and synced to server address book.
- Fix (app): commit a8bbb938a4 2023-03-13 "Fix that new contacts are added to the wrong account (closes #104)" (DeviceContactsHelper.kt one-line account fix). First fixed v2.4 (released 2023-03-18, contains fix); buggy reported v2.3 (2023-03-12).
- Pair official GitHub APKs NOT downloaded: v2.3 app-release.apk 1,926,207B -> v2.4 app-release.apk 1,935,576B. Package/version code/SHA/signer/x86_64: UNKNOWN labelled, verify at download approval.
- Cleartext/companion: DAVx5-ose 4.3.1-ose contemporary (2023-03-13; APK 12,213,955B NOT downloaded), cleartext exact base-config cleartextTrafficPermitted=true at tag -> http://10.0.2.2:11020. Editor/companion ruling needed (cf connectyou-70 HOLD).
- Server/website: Nextcloud 26.0.2-apache (tag verified listed; digest UNKNOWN) + Contacts app pin at seed. Website: create same contact in same address book -> present via CardDAV.
- Missing-save class: buggy outcome is absent server entry (cf photoprism-223 HOLD ruling shape) = HOLD gate. Deterministic account-selection bug, no timing dependence evidenced.
- Cap: ConnectYou connectyou-70 tracked 1/3; this + connectyou-138 would fill 3/3 if both retained - parent to choose. Dedupe: not in merged 216.
- Honest actions 12 tier A (post-sign-in): 1 tap +, 2 type first name, 3 type last name, 4 type phone, 5 type email, 6 type organization, 7 type note, 8 tap account selector, 9 select DAVx5 account, 10 save, 11 open DAVx5, 12 sync. Fields are genuine contact-creation fields; audit may recount floor if organization/note ruled padding (then tier B).
- NOT reproduced/proven. Screening only.
## Neutral goal
Create a new contact with the given name, phone number, email address, organization and note in the synced account, then sync it to the server.
## Saved data
Buggy: no contact in server address book (saved to wrong local account). Correct (fixed+website): contact present with given fields.
