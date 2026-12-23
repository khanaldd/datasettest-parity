# element-1506 — mention plain-text body saved as markdown link instead of display name (READY-B, screening only, NOT PROVEN)
- Issue: element-hq/element-android #1506 (2020-06-19, f0x52; body 29w short-flagged clear + reporter clarification 18w + verbatim corroborating event-source examples in comments, bug-report.txt). RiotX/Element Android transforms mentions in the plain-text `body` key; Riot Web body just uses Displayname. Reporter: markdown conversion issue, disabling markdown puts plain Displayname in body (so markdown ON is the seeded app setting in both arms).
- Wrong server API data: m.room.message event content.body on Synapse. Buggy (markdown on): body = "[paritybot](https://matrix.to/#/@paritybot:parity.local): parity hello" (1.0.6-1.0.8 era form; earlier form "\"paritybot\" (https://matrix.to/#/@paritybot:parity.local): parity hello" — exact buggy string form is a prove gate, either is wrong vs right). Fixed + website: body = "paritybot: parity hello", formatted_body mention link identical in all arms.
- Fix: referenced commit b40334f7db4a4bada540aca28c2604c3fe78fa84 (2020-11-03) / 6cd50cfaf13afc866bdb8e9636c7e55e1b2e6e6f (2020-11-04) closing #1506; user emorrp1 confirms v1.0.10 renders/sends correctly. Buggy pair v1.0.9 (2020-10-16, after reporter-confirmed buggy 1.0.8, before fix commits) -> first-fixed v1.0.10 (2020-11-04). Prove gate: confirm fix commit in v1.0.10 tag ancestry at download.
- Pair: F-Droid archive universal APKs im.vector.app_40100090.apk (1.0.9, 49,520,329 B, HEAD metadata) -> im.vector.app_40100100.apk (1.0.10, 49,877,919 B). GitHub releases have no assets. x86_64: universal APK, verify native libs (olm) + signer same at download; nothing downloaded. Cap: Element 0/3 in merged -> 1/3.
- Cleartext exact tags: v1.0.9 and v1.0.10 vector/src/main/res/xml/network_security_config.xml base-config cleartext false BUT domain-config cleartextTrafficPermitted=true for 10.0.2.2 (emulator localhost) — read raw at both tags. http://10.0.2.2:12811 homeserver screening pass.
- Docker pin: matrixdotorg/synapse:v1.21.2 (amd64 digest sha256:510ed7ee... Docker Hub verified) + vectorim/element-web:v1.7.13 (amd64, Docker Hub verified), port 12811 (synapse; element-web 12812). Seed: server_name parity.local, made-up accounts parityuser + paritybot (display name paritybot), unencrypted room with both joined, markdown ON in app settings both arms, en-US.
- Deterministic: code markdown-conversion bug, confirmed across 1.0.6/1.0.7/1.0.8 by multiple users, no timing/race. E2E off (seeded unencrypted room) so event body readable via API.
- Actions: 6 genuine post-sign-in (tier B). Sign-in/homeserver setup/markdown setting/room seeding excluded.

## Neutral goal
Send a message in the seeded room mentioning paritybot, saying "parity hello" after the mention.

## App steps (signed in, markdown on)
1. Tap seeded room
2. Tap message composer
3. Type "@par"
4. Tap paritybot mention suggestion
5. Type ": parity hello"
6. Tap Send

## Website steps (same task)
1. Open Element Web, sign in seeded account, open seeded room
2. Type @, select paritybot, type ": parity hello", send

## Saved data
Buggy: content.body contains markdown-link form of mention.
Fixed + website: content.body = "paritybot: parity hello".
