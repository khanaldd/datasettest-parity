# APK parts

These APKs exceed GitHub's 100 MB per-file limit, so each
is stored as 64 MiB parts. Reassemble and verify:

    cat before.apk.part* > before.apk
    # sha256 36eb9b0db7589d4641fad9a62f324c09f8729abf8ca26f05cee19a1faa4dacc4  (28124788 bytes)

    cat after.apk.part* > after.apk
    # sha256 b2d7e14739d92b95f637968dc54b32a806f9d8d4edb7afc7ae1aa4ffad0df460  (28547415 bytes)
