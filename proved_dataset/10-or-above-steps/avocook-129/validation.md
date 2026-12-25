# Validation — PROVEN

- Case: avocook-129
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51750221600
- Buggy 5.0.0 wrong 3/3: {"second_ingredient": false, "second_line": false}
- Fixed 5.0.1 right 3/3: {"second_ingredient": true, "second_line": true}
- Website (Nextcloud Cookbook) right: true
- Second route after: {"second_ingredient": false, "second_line": false} (wrong, not route-dependent)
- Verified steps incl login: 15 (Connect, type address, type username, type app password, Sign in, Skip onboarding, open recipe, More, Edit, Add ingredient, type ingredient, tap step, insert newline, type second line, Save)
- APKs >100MB stored as split parts in apk/ (see apk/README.md)
