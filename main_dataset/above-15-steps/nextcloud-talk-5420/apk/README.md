# APK parts

These APKs exceed GitHub's 100 MB per-file limit, so each
is stored as 64 MiB parts. Reassemble and verify:

    cat before.apk.part* > before.apk
    # sha256 fc246cb5b1c2a183c4046f2110199f9352d890c4d6b438e726d5efc1bc19cf6f  (111401215 bytes)

    cat after.apk.part* > after.apk
    # sha256 d713b96323255c6d39730e1b024d0682dbb2ea3d7983ae168ee8abccda74ed48  (111408651 bytes)
