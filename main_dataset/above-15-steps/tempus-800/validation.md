# Validation — PROVEN

- Case: tempus-800
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51446502158
- Date (UTC): 2026-12-23T22:25:54.082456+00:00
- Counts: {"buggy_wrong": "3/3", "fixed_right": "3/3", "website_right": true, "second_route_after": {"name": "Parity Edit 800 Renamed", "tracks": ["Parity Track 1", "Parity Track 2", "Parity Track 3", "Parity Track 4", "Parity Track 1", "Parity Track 3", "Parity Track 2"]}}
- Verified steps: 17

| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"name": "Parity Edit 800", "tracks": ["Parity Track 1", "Parity Track 2", "Parity Track 3", "Parity Track 4"]} | {"name": "Parity Edit 800 Renamed", "tracks": ["Parity Track 1", "Parity Track 2", "Parity Track 3", "Parity Track 4", "Parity Track 1", "Parity Track 3", "Parity Track 2"]} |
| buggy-2 | {"name": "Parity Edit 800", "tracks": ["Parity Track 1", "Parity Track 2", "Parity Track 3", "Parity Track 4"]} | {"name": "Parity Edit 800 Renamed", "tracks": ["Parity Track 1", "Parity Track 2", "Parity Track 3", "Parity Track 4", "Parity Track 1", "Parity Track 3", "Parity Track 2"]} |
| buggy-3 | {"name": "Parity Edit 800", "tracks": ["Parity Track 1", "Parity Track 2", "Parity Track 3", "Parity Track 4"]} | {"name": "Parity Edit 800 Renamed", "tracks": ["Parity Track 1", "Parity Track 2", "Parity Track 3", "Parity Track 4", "Parity Track 1", "Parity Track 3", "Parity Track 2"]} |
| fixed-1 | {"name": "Parity Edit 800", "tracks": ["Parity Track 1", "Parity Track 2", "Parity Track 3", "Parity Track 4"]} | {"name": "Parity Edit 800 Renamed", "tracks": ["Parity Track 1", "Parity Track 3", "Parity Track 2"]} |
| fixed-2 | {"name": "Parity Edit 800", "tracks": ["Parity Track 1", "Parity Track 2", "Parity Track 3", "Parity Track 4"]} | {"name": "Parity Edit 800 Renamed", "tracks": ["Parity Track 1", "Parity Track 3", "Parity Track 2"]} |
| fixed-3 | {"name": "Parity Edit 800", "tracks": ["Parity Track 1", "Parity Track 2", "Parity Track 3", "Parity Track 4"]} | {"name": "Parity Edit 800 Renamed", "tracks": ["Parity Track 1", "Parity Track 3", "Parity Track 2"]} |
| second-route | {"name": "Parity Edit 800", "tracks": ["Parity Track 1", "Parity Track 2", "Parity Track 3", "Parity Track 4"]} | {"name": "Parity Edit 800 Renamed", "tracks": ["Parity Track 1", "Parity Track 2", "Parity Track 3", "Parity Track 4", "Parity Track 1", "Parity Track 3", "Parity Track 2"]} |
| website | {"name": "Parity Edit 800", "tracks": ["Parity Track 1", "Parity Track 2", "Parity Track 3", "Parity Track 4"]} | {"name": "Parity Edit 800 Renamed", "tracks": ["Parity Track 1", "Parity Track 3", "Parity Track 2"]} |
