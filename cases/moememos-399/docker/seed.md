# Seed (made-up data only, no passwords/tokens in files)
- First-run create made-up admin/user interactively; create access token in web UI for API check, keep out of files.
- Place a small made-up parity-image.png in emulator gallery (Pictures) before app route; same file for website route.
- Reset between routes: fresh volume; verify attachments list and unlinked uploads empty before each run.

## Batch-misc override (local prep, NOT run)
- Host port 12132 (supersedes pack port above); emulator server URL http://10.0.2.2:12132.
- Compose: cases/moememos-399/docker/compose.yml (single service, digest-pinned).
- Harness: harness/prove_*.py + harness/website_*.py, explore mode first.
