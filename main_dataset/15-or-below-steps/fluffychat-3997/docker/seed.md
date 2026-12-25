# Seed (spec only, not run)
Synapse generate config for server_name localhost, enable registration for made-up accounts only (no secrets in files; generate at prove time), listeners 8008 plain http, no federation needed.
Create made-up user via registration/admin API; create unencrypted room; send root message; send thread reply with m.relates_to rel_type m.thread event_id=root and unique body text. Fresh room per arm (buggy/fixed/website).
Element Web config.json default_homeserver http://127.0.0.1:12800 (mount at prove).
App homeserver: http://10.0.2.2:12800.
