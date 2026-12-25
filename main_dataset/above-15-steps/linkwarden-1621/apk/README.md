# APK parts

These APKs exceed GitHub's 100 MB per-file limit, so each
is stored as 64 MiB parts. Reassemble and verify:

    cat before.apk.part* > before.apk
    # sha256 eb561b6f7d759f47502c5543177f59aab9f74cbcb8b4eafaef477370bdc9e1e4  (133534272 bytes)

    cat after.apk.part* > after.apk
    # sha256 1cc97fe8499e20747ac0cc768a39224ad27824106de5b7448e622d5696717c05  (133537820 bytes)
