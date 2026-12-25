# Seed (harness-implemented, NOT YET RUN) - port 12110 supersedes pack 9602
No auth env (as tremotesf-292 pilot); made-up server name only, no credentials in files.
Per arm, harness RPC (127.0.0.1:12110/transmission/rpc): torrent-remove all
(delete-local-data), then torrent-add a synthetic paused .torrent generated in-code
(bencoded metainfo, name "Parity Tracker 78", 16KiB, zero piece hash, no announce/
trackers, no peers), verify torrent-get trackers == [] before the arm.
Check after: torrent-get fields=[name,trackers,trackerStats]; after={"trackers":[announce,...]}.
Wrong (buggy): ["http://udp://tracker.example.invalid:6969/announce"]
Right (fixed/website): ["udp://tracker.example.invalid:6969/announce"]
Gate: server must store the mangled URL (per report), not reject it; if the buggy
arm errors/blocks instead of saving the wrong value, NOT PROVEN / downgrade.
Reset = remove + re-add fresh torrent before every buggy/fixed/website/second arm.
