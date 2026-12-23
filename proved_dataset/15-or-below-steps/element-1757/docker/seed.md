# Seed (draft, NOT run)
- Generate Synapse config server_name=parity.local, registration enabled for seeding then made-up accounts parityuser/paritybot (credentials env only, never in files).
- Create unencrypted room, join both users, paritybot posts seeded message "testo pesto <3 blabla" (plain text; ensure no formatted_body complication on the seeded event).
- Element Web config default homeserver http://127.0.0.1:12809 (website arm, served on 127.0.0.1:12810); app homeserver http://10.0.2.2:12809 (cleartext domain-config for 10.0.2.2 verified at both v1.3.12 and v1.3.14).
- App: identical markdown setting in buggy and fixed arms before goal (setup, not counted); record setting. Bug is setting-independent for this text (AM1), so either setting is acceptable if identical both arms.
- Pin locale en-US, TZ Etc/UTC.
- Oracle: reply event content.formatted_body suffix after </mx-reply> only; quoted blockquote part excluded (raw <3 there even in web arm).
