# shiori-49 — Archive not created: app sent `createArchive`, server reads `create_archive` (HOLD-A, screening only, NOT PROVEN)
> Status update (AU5): READY-B ready-to-prove per INDEX.md (237 pool, proven0, NOT PROVEN); HOLD wording below is stale pack history.
- Issue: DesarrolloAntonio/Shiori-Android-Client #49 (2024-10-16, Cyberes, app 1.35, 106w verbatim SHORT-FLAGGED clear steps). Website arm in report: "Pages added through the web interface get an archive as expected."
- App-only fix: commit 7f63bc68b0a00cec4a4042661c914f5539eabf49 "Refactor bookmark editing to handle API requests correctly" (2024-12-20), first-fixed release v1.50.20; adds @SerializedName("create_archive")/@SerializedName("create_ebook") to BookmarkDTO. Pre-fix Bookmark.toBodyJson() serialized field name `createArchive` (unit test asserted `"createArchive":true`). Server go-shiori v1.7.2 internal/model/bookmark.go: CreateArchive `json:"create_archive"`, handler-api.go payload same — unknown field ignored, defaults false. Deterministic code-proven, no race (archive creation itself async server-side: poll API until hasArchive settles / timeout, identical wait both arms).
- Wrong server API data: bookmark.hasArchive=false (and hasEbook=false secondary, do not gate on ebook) after save with archive requested, vs fixed app + website hasArchive=true. Check GET /api/bookmarks (v1.7.2; exact auth header at seed) for seeded account; other fields url/title/tags/public identical.
- Pair: official GitHub release APKs Shiori.v1.50.10.apk (15,877,516 B, vc48, 2024-12-18, immediately prior release) -> Shiori.v1.50.20.apk (15,877,516 B, vc49, 2024-12-20), applicationId com.desarrollodroide.pagekeeper both tags, no abiFilters/splits in presentation/build.gradle.kts (universal, x86_64 screening pass; verify signer/ABI at download stage, nothing downloaded). Reporter version 1.35 also affected (same serialization). Cap: Shiori client 1/3 in merged (shiori-53 READY-B) -> 2/3 if promoted. Distinct mechanism/field from shiori-53 (title vs archive).
- Cleartext exact tags: presentation/src/main/AndroidManifest.xml android:usesCleartextTraffic="true" at BOTH v1.50.10 and v1.50.20 (read raw). http://10.0.2.2:10200 sign-in screening pass.
- Docker pin: ghcr.io/go-shiori/shiori:v1.7.2 (contemporaneous, 2024-12-22; verify image tag exists at prove-prep). Port 10200 (unique vs merged, max merged 10160).
- Editor affordances source-verified both tags (BookmarkEditorView.kt): URL field (ADD_MANUALLY), Create Ebook checkbox, Make bookmark publicly available checkbox, Add Tag field + Add button, Save icon. DIFFERENCE: "Create archive" checkbox shown only for ADD (share) pre-fix; post-fix also ADD_MANUALLY. Pre-fix manual route relies on app-settings "Create archive" default (reporter route); seed that setting ON in both arms (setup, not counted), then fixed arm checkbox arrives pre-checked.

## HOLD-A gates (why not READY-A)
1. Action floor 11, not 12: honest in-app count below is 11 in both arms with archive default seeded. A 12th requires a parent ruling: (a) enabling app-settings "Create archive" as a genuine task action on fresh install (setup-like, currently excluded), (b) a third tag (repeat-padding risk), or (c) share-route ADD journey counting browser navigation (AG audit of shiori-53 rejected that counting). No padding assumed.
2. Short report 106w (clear steps, flagged; precedent exists but parent confirms).
3. Egress: server must fetch https://example.com/ to build archive (stable page); website arm same fetch. Verify at prove-prep; archive async poll window pinned.
4. Server-default interplay: reporter also had server "Create archive by default" ON yet no archive. Seed server default OFF and request archive explicitly in website arm to isolate app field; confirm web UI sends create_archive at v1.7.2, else website arm must mirror reporter server-default-ON setup in all arms (then re-verify buggy still false).
5. Signer/size/ABI verify at approved download; Docker image tag v1.7.2 existence verify (not pulled).

## Neutral goal
Save the Example Domain page to your Shiori library, tagged "parity" and "reading", with an offline archive and ebook, made public. (App settings: Create archive ON, seeded before sign-in journey.)

## App steps (signed in; archive default ON seeded)
1. Tap + (add manually)
2. Tap URL field
3. Type https://example.com/
4. Toggle "Create Ebook" on (verify default off at seed)
5. Toggle "Make bookmark publicly available" on (verify default off)
6. Tap "Add Tag" field
7. Type "parity"
8. Tap Add
9. Type "reading"
10. Tap Add
11. Tap Save
Floor = 11 genuine post-sign-in actions. Archive requested via seeded default (bug step: serialized as createArchive pre-fix). Fixed arm identical steps.

## Website steps (same task)
1. Open Shiori web, sign in seeded account
2. New bookmark, paste https://example.com/
3. Add tags "parity", "reading"
4. Enable create-archive + ebook + public options as offered
5. Save

## Saved data
Buggy: hasArchive=false, hasEbook=false, url/title/tags=[parity,reading]/public=1 correct.
Fixed + website: hasArchive=true (hasEbook=true expected secondary), other fields identical.
