# Seed (harness-implemented, NOT YET RUN) - port 12111 supersedes pack 13400
No auth env (as tremotesf-292 pilot); made-up names only, no credentials in files.
Per arm, harness RPC (127.0.0.1:12111/transmission/rpc):
1. session-set download-queue-enabled=true, download-queue-size=1,
   dht-enabled=false, pex-enabled=false, lpd-enabled=false (no peers/metadata).
2. torrent-remove all (delete-local-data).
3. torrent-add magnet parity-active (synthetic infohash, no trackers, paused=false);
   poll torrent-get until status=4 (downloading, holds the single queue slot).
4. torrent-add magnet parity-queued (distinct synthetic infohash, paused=false);
   poll until status=3 (queuedDL). Seed raises (gate fail) if 4/3 not reached in 45s.
Check after: torrent-get status for parity-queued; after={"status":N}.
Wrong (buggy Start Now sends torrent-start): {"status":3}
Right (fixed/website Resume now sends torrent-start-now): {"status":4}
HARD gate: stalled magnets must hold 4/3 across all arms; if the seed cannot hold,
NOT PROVEN/reject. Reset = full remove + re-seed before every arm.
