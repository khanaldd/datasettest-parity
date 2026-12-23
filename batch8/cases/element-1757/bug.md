# element-1757 — reply formatted_body saves raw "<3" unescaped instead of "&lt;3" (READY-B, screening only, NOT PROVEN)

- Issue: element-hq/element-android #1757 (2020-07-20, freshprince, public user, 181w verbatim, bug-report.txt). Replying with "<" in the text does not escape it in the formatted message; reporter gives full event source for the Android reply (formatted_body ends `</mx-reply>blubb blibli <3 testo`, raw `<`) and for the Riot Web reply to the same thread (formatted_body ends `</mx-reply>another test &lt;3 afterwards`, escaped), and states the raw form gets cut off at the "<" on riot-web.
- Wrong server API data: m.room.message reply event `content.formatted_body` on Synapse, suffix after `</mx-reply>`. Buggy: `blubb blibli <3 testo` (raw `<3`). Fixed + website: `blubb blibli &lt;3 testo`. Plain `body` fallback is correct in both arms per report. Note: in the reporter's web example the quoted blockquote part also contains raw `<3`, so the check field is ONLY the suffix after `</mx-reply>`, never the quoted part.
- Fix pinned (AM1 archaeology, 2026-12-23): no fix was ever linked to #1757; it was fixed incidentally by PR #4541 "Fix reply and quote newlines" (langleyd, merged 2022-01-07, merge commit `32f2e7d508266ab3ed5a313aec4bf1f7b630ac32`, fixing #4540). Root cause: `LocalEchoEventFactory.createReplyTextEvent` took the reply suffix from `MarkdownParser`, whose `mdSpecialChars` set excludes `<`, so text with no markdown-special char got no formatted form and was saved raw. PR #4541 forces HTML generation for replies/quotes (`force = true`), so CommonMark escapes `<3` → `&lt;3`. Tag bisect: buggy through v1.3.12, fixed from v1.3.13. Pair: buggy v1.3.12 (last buggy) → fixed v1.3.14 (corrective release for v1.3.13's broken encrypted-room sending/incremental sync; identical reply code). See INDEX-AM1.md gate 6 flag if strict first-fixed v1.3.13 is preferred.
- Markdown setting: bug is setting-independent for this text (no markdown-special char; fixed arm forces HTML either way, simple parser when markdown off). Seed identical setting in both arms and record it; markdown ON not required (corrects merged-pack assumption).
- Cap: existing Samarg dataset element-3938 + READY element-1506 + this = 3/3 if promoted. No further Element pack may be added.
- Docker pins (contemporary Jan-2022, Hub-verified, NOT run): matrixdotorg/synapse:v1.50.1 + vectorim/element-web:v1.10.1, ports 127.0.0.1:12809/12810.
- Cleartext: NSC domain-config `cleartextTrafficPermitted="true"` for `10.0.2.2` verified raw at both exact tags v1.3.12 and v1.3.14; app homeserver `http://10.0.2.2:12809`.
- Deterministic: HTML-escaping omission in reply request-building, code-evidenced both sides of fix, no timing/network/2nd-device/sensor dependence. E2E off (seeded unencrypted room) so formatted_body is API-readable.
- Actions: floor 5 / ceiling 6 genuine post-sign-in (tier B). Sign-in/homeserver setup/room+message seeding/readback excluded, no padding.

## Neutral goal
Reply to the seeded message in the seeded room with the text "blubb blibli <3 testo".

## App steps (signed in, seeded room contains paritybot message "testo pesto <3 blabla")
1. Tap seeded room
2. Long-press the seeded message
3. Tap Reply
4. (ceiling only, if composer not auto-focused) Tap message composer
5. Type "blubb blibli <3 testo"
6. Tap Send

## Website steps (same task)
1. Open Element Web, sign in seeded account, open seeded room
2. Reply to the seeded message, type "blubb blibli <3 testo", send

## Saved data
Buggy: formatted_body suffix after </mx-reply> = "blubb blibli <3 testo" (raw <).
Fixed + website: suffix = "blubb blibli &lt;3 testo".
