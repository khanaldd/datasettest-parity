# Seed — NOT YET RUN
1. Start compose; install/enable Deck server app 1.18.2 (reported) via occ
   app:install deck, then check installed version; if app store serves a newer
   Deck, record it and state deviation — do not guess an archive URL.
2. Create test user (made-up account only; passwords from environment, never in files).
3. Via Deck web UI or REST API (/index.php/apps/deck/api/v1.0/): board "Parity",
   stack "To do", label "Parity", card "Parity colour card", description
   "Seeded card", colour FF5733. Record board/stack/label/card ids.
4. Capture API before-state JSON (color must read FF5733) before every run.
5. Reset between runs via API: title/description restored, due date and labels
   cleared, colour restored to FF5733.
6. Sign-in: install Files companion APK, add account http://10.0.2.2:12400,
   then Deck app picks the account via SSO. If http is refused, stop: BLOCKED.
