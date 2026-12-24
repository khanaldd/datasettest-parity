# lespas-105 — validation

Status: **PROVEN** (buggy wrong 3/3, fixed right 3/3, website right, second route wrong)

Full locked run: https://github.com/khanaldd/datasettest-parity/actions/runs/51493641388

| arm | before | after |
|---|---|---|
| buggy-1 | [] | incrementing numeric names |
| buggy-2 | [] | incrementing numeric names |
| buggy-3 | [] | incrementing numeric names |
| fixed-1 | [] | 20230128_120001..120005.jpg |
| fixed-2 | [] | 20230128_120001..120005.jpg |
| fixed-3 | [] | 20230128_120001..120005.jpg |
| second-route (reverse selection order, buggy) | [] | incrementing numeric names |
| website | [] | 20230128_120001..120005.jpg |

Bug: adding photos to a new remote album renames server files to
incrementing numbers on buggy 2.7.2; fixed 2.7.3 and website keep
original filenames.

## Step verification

Claimed: 12 (bug.md). Verified: **12** (15-or-below band).

Locked journey actually executed (post-sign-in, honest actions;
sign-in/setup/seeding/readback/scroll excluded):

1. Tap Add photos (+)
2. Select photo 1
3. Select photo 2
4. Select photo 3
5. Select photo 4
6. Select photo 5
7. Tap picker confirm (Add/Done/Open)
8. Tap Create new album
9. Tap album name field
10. Type "Parity LesPas 105"
11. Tick Remote album
12. Submit (IME Enter)

Fixed-arm picker is DocumentsUI multi-select (long-press first,
tap rest); select actions still 5 total. Second route selects in
reverse order, same count.
