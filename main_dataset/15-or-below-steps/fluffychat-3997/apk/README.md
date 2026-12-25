# APK parts

These APKs exceed GitHub's 100 MB per-file limit, so each
is stored as 64 MiB parts. Reassemble and verify:

    cat before.apk.part* > before.apk
    # sha256 bdd02d0ff6edf6405b74a27a9eb4f0fc3cde39e598cbaed01f9d55f43346926a  (198533580 bytes)

    cat after.apk.part* > after.apk
    # sha256 dbf54c4bf382e5adbd8c378cd7b00a6c8ecd8aacd6fc7b48b67e89f88dea783b  (206156828 bytes)
