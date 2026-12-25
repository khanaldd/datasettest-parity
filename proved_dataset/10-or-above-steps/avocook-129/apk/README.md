# APK parts

These APKs exceed GitHub's 100 MB per-file limit, so each
is stored as 64 MiB parts. Reassemble and verify:

    cat before.apk.part* > before.apk
    # sha256 dee2058ec565a2ffa70d3239b26d0b7ea3b57bfcfadb8068d79305e71b5be3db  (134457479 bytes)

    cat after.apk.part* > after.apk
    # sha256 4efe8934908661d79a49b880bfe78fd546003ac148eda0343427c4dfd73bfb30  (134792572 bytes)
