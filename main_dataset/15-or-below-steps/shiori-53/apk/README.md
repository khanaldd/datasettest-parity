# APK parts

These APKs exceed GitHub's 100 MB per-file limit, so each
is stored as 64 MiB parts. Reassemble and verify:

    cat before.apk.part* > before.apk
    # sha256 003c5c2d376dd126c445c07ba14b484cda1a25789ef82255a44689202f102873  (3297928 bytes)

    cat after.apk.part* > after.apk
    # sha256 9c97f25765d6b83110de3c34a4b37af01157d933380eff37a07ccead4171e244  (4090404 bytes)
