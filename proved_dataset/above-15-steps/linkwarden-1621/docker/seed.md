# Seed — linkwarden-1621
- Host http://127.0.0.1:10100; emulator app server http://10.0.2.2:10100. Made-up account per arm (fresh username), password made-up, session token in memory only, never printed/committed.
- Per arm: POST /api/v1/users, POST /api/v1/session, create collection "Reading Parity", tag "Nature".
- App arms: log in, force-stop, share A from Chrome (previously saved, task's original intent), Home, `am kill` (process death, task kept), then share B from Chrome; second share of B only if B absent (reporter-prescribed); organise B.
- Website arm: A seeded via API, B added + organised on web.
- Reset between arms: fresh user per arm on the same disposable server.
