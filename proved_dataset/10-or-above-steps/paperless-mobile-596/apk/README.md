# APK parts

These APKs exceed GitHub's 100 MB per-file limit, so each
is stored as 64 MiB parts. Reassemble and verify:

    cat before.apk.part* > before.apk
    # sha256 eb5b09d862af411f0d9580108dc16f1a6c277b65750bc6787fc822eb07c6f9b8  (105402215 bytes)

    cat after.apk.part* > after.apk
    # sha256 0f55be435b828eff23af48b3ff3edbf01e5c8f24839a324c4206974112c65818  (105526243 bytes)
