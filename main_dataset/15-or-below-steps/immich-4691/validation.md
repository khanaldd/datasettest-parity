# immich-4691 validation — PROVEN

- Full run: https://github.com/khanaldd/datasettest-parity/actions/runs/51547710644
- Buggy v1.83.0 wrong 3/3: descriptions ['','',''] (field shows dropped
  first char, e.g. 'harlie boats at dusk'; blur/close resets controller,
  nothing saved to server)
- Fixed v1.84.0 right 3/3: ['Alpha harbour at dawn','Bravo pier at noon',
  'Charlie boats at dusk']
- Website right: same full descriptions
- Second route (buggy, reversed photo order): ['','',''] wrong
- Save trigger locked: type once (keyevents), commit composing
  (space+delete), Tab blur, drag detail sheet down to close.
  Fixed explore 51527210505, website 51542298839, buggy explore
  51524538094. API probe: PUT /api/asset/{id} description round-trips.
- Verified steps: 13 (Library, New album, type name, Select Photos,
  select photo, Done, Create, open photo, info, tap description,
  type description, blur, close sheet; repeats stripped)
- Band: 15-or-below-steps, also 10-or-above-steps
