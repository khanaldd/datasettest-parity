# APK parts

These APKs exceed GitHub's 100 MB per-file limit, so each
is stored as 64 MiB parts. Reassemble and verify:

    cat before.apk.part* > before.apk
    # sha256 bdb82c562de608232271b850af0ad869cc2bb94b1b62c37e64f2f323e5ecb476  (104140715 bytes)

    cat after.apk.part* > after.apk
    # sha256 60261c0b04c38636c3002adfec8651ce3ce691f25e24bf9632447fecd8fe78fe  (98083079 bytes)
