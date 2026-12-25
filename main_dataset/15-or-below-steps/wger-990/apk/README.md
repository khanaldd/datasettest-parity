# APK parts

These APKs exceed GitHub's 100 MB per-file limit, so each
is stored as 64 MiB parts. Reassemble and verify:

    cat before.apk.part* > before.apk
    # sha256 d973034605d4aff31edd428d9deaff330fdabf8ae9e659d2ed225042c13eb205  (98427701 bytes)

    cat after.apk.part* > after.apk
    # sha256 7599c9dc9d11bcc47de6cb28e192b8b69a552377b91c90a700b6373ccd1993e6  (100229140 bytes)
