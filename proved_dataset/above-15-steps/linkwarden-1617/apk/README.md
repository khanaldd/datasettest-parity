# APK parts

These APKs exceed GitHub's 100 MB per-file limit, so each
is stored as 64 MiB parts. Reassemble and verify:

    cat before.apk.part* > before.apk
    # sha256 f14eff6e4a95fe55566e4cfe3bb0a8230bcdd9908f91adc258f26e3342330b00  (139220622 bytes)

    cat after.apk.part* > after.apk
    # sha256 89846ee5dad57e6ce8004daca7178f841fb86d566ace5f58fa621fe43408530c  (139098601 bytes)
