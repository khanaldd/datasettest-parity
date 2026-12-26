# Seed — readyou-398 (NOT YET RUN)
- Host http://127.0.0.1:12507; emulator http://10.0.2.2:12507. Made-up account only; passwords/API/Fever credentials via env, never in files.
- Miniflux: enable Fever API integration for seed user; create category Parity, subscribe http://feed-fixture/parity.xml (compose network), refresh.
- feed/parity.xml generated at seed time: Parity A pubDate now-8d, B now-2d, C now-30m; all unread at start each run.
- ReadYou account type: Fever, server http://10.0.2.2:12507/fever/ (Miniflux Fever endpoint path is BASE_URL/fever/; confirm trailing-slash form ReadYou 0.9.7 accepts at prove time).
- Reset = wipe volumes + fresh APK install.
- Website run: same category/feed, Mark all as read, refresh; all read.
