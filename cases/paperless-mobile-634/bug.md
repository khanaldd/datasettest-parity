# paperless-mobile-634 — changing select custom-field value faults, value not saved correctly

- Report: https://github.com/astubenbord/paperless-mobile/issues/634 (AdularFary, 2026-04-15), verbatim in bug-report.txt (body mostly app log; substantive report text short)
- Reported: app 4.4.0, Paperless-ngx 2.20.13, Galaxy S26, Android 16. Reporter: changing category (select custom field) value shows fault message, "not the choose category value is safed, but the one cryptic", "Saving the document is not possible", reopened field empty. Log shows PATCH /api/documents/992/ error: type '_Map<String, dynamic>' is not a subtype of type 'String'.
- Fix: PR #635 "fix: use correct value for custom fields" (astubenbord, 2026-04-16, body "Closes #631"), commit 6ccc983, first contained in v4.5.0 (tag --contains verified 2026-12-22). Diff: select dropdown previously used option label as value; fix uses option id as value, label for display; display resolver previously matched option['value'], fix matches option['id']. #634 closed 2026-04-15, same select-value fault family as #631 (display of raw id, closed by #635); direct closure link for #634 not verified — HOLD gate.
- Server: paperlessngx/paperless-ngx:2.20.13 (reported; tag verified in paperless-mobile-596 pack 2026-12-22) + postgres:16 + redis:7 (pin exact patch/digest at seed).
- Cleartext: pubspec.yaml at v4.4.0 and v4.5.0 both list dio ^5.9.0 + pretty_dio_logger, no cronet_http/native_dio_adapter (raw source read 2026-12-22) => dart:io HttpClient, Android cleartext policy not enforced; http://10.0.2.2:9490 expected, confirm at prove.
- Actions: 14 (medium)
- Cap: Paperless Mobile existing paperless-mobile-596 READY = 1/3; this would be 2/3.

## App steps (first screen after sign-in; seeded doc + select custom field 'Status' with options Paid/Unpaid)
1. Open Documents list
2. Tap search field
3. Type 'Harbour crane invoice'
4. Tap the document result
5. Tap Edit
6. Tap title field
7. Retype title 'Harbour crane invoice March'
8. Tap correspondent field
9. Choose correspondent 'Harbour Cranes Ltd'
10. Tap document type field
11. Choose type 'Invoice'
12. Tap 'Status' select custom-field
13. Choose 'Paid'  <-- BUG STEP: buggy app sends label/map wrongly, PATCH faults
14. Tap Save

## Website steps
Same search/document, Edit, same title/correspondent/type, set Status custom field to Paid, Save. Website stores the Paid option (per #631 report, web display/value correct; only app wrong).

## Saved data (API GET /api/documents/{id}/ custom_fields)
- Buggy: Status empty or cryptic/wrong value, save faults with visible error (reporter); other edits in same PATCH may also be lost — exact server state NOT verified
- Fixed: Status = Paid option id
- Website: Status = Paid option id

## Neutral goal
"In Paperless, find the document 'Harbour crane invoice' and edit it: set the title to 'Harbour crane invoice March', correspondent to Harbour Cranes Ltd, document type to Invoice, and the Status field to Paid. Save the changes."

## Gates / why HOLD not READY
- Class: visible fault + saving not possible + empty/cryptic field is missing-save/wrong-value ambiguous, not clean wrong saved field like 596. Prove must show buggy server custom_fields value differs from Paid (empty/cryptic) while fixed+web store Paid, 3/3; if buggy simply errors and nothing saves, class caveat decision needed before READY.
- #634-to-#635 closure linkage inferred (dates + same code path), not verified from timeline.
- APK asset names/sizes/digests for v4.4.0/v4.5.0 not verified (screening only, no download); verify app-x86_64-release.apk exists both sides before prove.
- NOT PROVEN. Screening only.
