# paperless-mobile-303 — validation

Status: **ROUTE-DEPENDENT** (buggy wrong 3/3, fixed right 3/3, website right, second route right)

Full locked run: https://github.com/khanaldd/datasettest-parity/actions/runs/51481971492

| arm | before | after |
|---|---|---|
| buggy-1 | owner retained | owner null |
| buggy-2 | owner retained | owner null |
| buggy-3 | owner retained | owner null |
| fixed-1 | owner retained | owner retained |
| fixed-2 | owner retained | owner retained |
| fixed-3 | owner retained | owner retained |
| second-route (All seen button, buggy APK) | owner retained | owner retained |
| website | owner retained | owner retained |

Bug: swipe-left "mark as seen" in Inbox unsets document owner on buggy
3.1.1; fixed 3.1.4 retains owner. The "All seen" button route retains
owner even on buggy, hence ROUTE-DEPENDENT, not PROVEN.

Note on journey: opening the document kills the emulator on both
API 33 and 34, so edits are made via Documents long-press bulk-edit
chips (correspondent/type/tags, each Apply+Confirm; owner verified
retained after edits, before mark-seen). Title/date edits from the
original claimed journey are not executed; they are not needed for
the owner-unset fault.

## Step verification

Claimed: 15. Verified: **16** (above-15 band).

Locked journey actually executed (post-sign-in, honest actions;
sign-in/setup/seeding/readback/scroll excluded):

1. Tap Documents tab
2. Long-press document row (select)
3. Tap Correspondent chip
4. Choose Parity Energy
5. Tap Apply
6. Tap Confirm
7. Tap Document Type chip
8. Choose Invoice
9. Tap Apply
10. Tap Confirm
11. Tap Tags chip (chip-row scroll excluded)
12. Choose household
13. Tap Apply
14. Tap Confirm
15. Tap Inbox tab
16. Swipe left on document (mark as seen — bug step)

Second route replaces step 16 with tapping "All seen" (16 actions).
Claimed 15 merged the Apply/Confirm pairs and included title/date
edits that the locked journey does not execute; net verified 16.
