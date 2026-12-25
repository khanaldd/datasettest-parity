# Validation — NOT_PROVEN (CONT2B1, 2026-12-25)

- Case: jellyfin-565 (Jellyfin Android #565, external-player MPV resume saved as sum)
- Pair: buggy v2.4.4 libre -> fixed v2.5.0 libre, MPV companion F-Droid vc45
- Check: PlaybackPositionTicks bucket; right `6min` (300-450s), wrong `sum-11min` (570-780s)
- Steps: 13-16 claimed full-agent actions incl. login, NOT verified (buggy class failed first)

| arm | run | result |
|---|---|---|
| website | https://github.com/khanaldd/datasettest-parity/actions/runs/51734960192 | right `6min` |
| explore buggy (MP4 mov_text) | https://github.com/khanaldd/datasettest-parity/actions/runs/51756057940 | mid 318s, after 377s = right `6min` |
| explore buggy (SubtitleMode Always) | https://github.com/khanaldd/datasettest-parity/actions/runs/51759639291 | mid 319s, after 377s = right |
| explore buggy (MKV SRT eng default) | https://github.com/khanaldd/datasettest-parity/actions/runs/51761301242 | mid 320s, after 378s = right |
| explore buggy (explicit subtitle select) | https://github.com/khanaldd/datasettest-parity/actions/runs/51763073942 | mid 318s, after 378s = right |
| explore buggy (server 10.8.13) | https://github.com/khanaldd/datasettest-parity/actions/runs/51766656303 | mid 412s, after 466s = absolute, not sum |

Notes: 2.4.4 already contains PR566; PR638 subtitle-profile fix was targeted with
subtitle-bearing fixtures, always-on subtitle config and explicit track selection.
Buggy arm saved the right position every time, so NOT_PROVEN; fixed/second-route arms
not run. Not in proved_dataset/main_dataset.
