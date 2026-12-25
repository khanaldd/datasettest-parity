# APK parts

These APKs exceed GitHub's 100 MB per-file limit, so each
is stored as 64 MiB parts. Reassemble and verify:

    cat before.apk.part* > before.apk
    # sha256 46159c2a5ec79d66b570fc53af9330f6ba7cd10851a5a38c4f7ce74cffa9fb0f  (74748549 bytes)

    cat after.apk.part* > after.apk
    # sha256 bf9ee60dc850b01cffa913453d9f8512343af92f539522119a169e8af3d75f6c  (74748549 bytes)
