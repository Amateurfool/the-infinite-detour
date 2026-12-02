# Mixtape v1.0 — Phase One

Static HTML/CSS/JS; no build dependencies or external music API. Production publication requires explicit approval.

## Checks performed
- JavaScript parsed successfully.
- All referenced DOM IDs exist in the page.
- Music entry link and local stylesheet/script references present.

## Browser acceptance checks outstanding
- Both hosts: navigation, theme, mobile layout, existing Music features.
- C60/C90/C120 capacity, exact fit, overflow, editing, moving, ordering and removal.
- Multiple saves, reload, import/export round trip, invalid import, unavailable storage.
- Keyboard access, focus, print preview, console errors.

## Limitations
Local storage is per browser and origin. Collection categories await author selections. Playlist URL is stored as metadata. Print layout is a basic insert, not verified against physical cassette cases. Track ordering uses buttons. No browser execution has been verified.

## Phase Two
Optional Spotify search, metadata/durations, artwork, playlist import and ordered playlist export, subject to API access and authentication feasibility. Preserve standalone operation; no client secret in browser code. Separate approval and release.

## v1.1 development review
Three sources: manual, MusicBrainz and authorised Spotify. PKCE uses temporary session state and memory-only access token. No client secret. Private playlist creation only. Existing local storage key retained. Metadata is optional. Mixed-source export prompts for recording matches; matches are not persisted. Import appends to selected side and rejects playlists beyond 500 items. Artwork availability varies. Native drag and drop supplements keyboard buttons.

Static review: all literal JavaScript DOM IDs present; no duplicate HTML IDs. Browser execution, API authentication, API endpoint compatibility, accessibility, responsive layout and storage migration remain unverified. Do not mark release accepted until tested. Spotify development access is restricted; manual and MusicBrainz remain available independently. No automatic token refresh. Save before connecting. Code remains three isolated sections in one script.

## Release candidate 1 — static verification
JavaScript parsed successfully using an ECMAScript engine. Literal DOM ID references resolved; no duplicate IDs. Existing local storage key retained. PKCE S256 and private playlist creation present; no client_secret field found. These are static checks only, not security certification or runtime regression tests.

Preview deployment: use the Cloudflare Pages branch preview if enabled. MusicBrainz and manual workflows can be tested there. Spotify requires an exact registered redirect URI; register the stable preview URL plus /explore/music/mixtape/ before authentication testing. Do not alter production redirect URIs. GitHub Pages production remains unchanged. Preview origin has separate local storage. Use test JSON backups, not production data. No production merge authorised.

## Preview acceptance — 2026-12-02
User-reported Cloudflare branch preview browser verification: 33/33 passed, 0 failed, 0 N/A. Original Workbench 9/9; MusicBrainz 6/6; Spotify 11/11; presentation and resilience 7/7. Candidate accepted for production approval; production remains v1.0.3 until explicit publication approval. Repeat acceptance checks on both production origins after deployment. Independent security/accessibility assessment not performed.

## v1.1 production acceptance
GitHub Pages 37/37 passed; Cloudflare Pages user confirmed all works normally. Baseline 5a1e08d9e9824d8c79178fa3fdba81b21c79da4f.

## v1.1.1 usability maintenance candidate
Successful add returns focus and scroll to discovery query (clears query/results) or manual title. Delete saved tape requires native confirmation; persists updated library before resetting current tape. Spotify playlists unaffected. Static syntax and DOM ID checks passed. Isolated deletion handler tests: cancel PASS, failure PASS, success PASS, unsaved PASS. Browser regression pending. No production publication authorised.

## v1.1.1 preview acceptance
User-reported browser verification: 24/24 passed, 0 failed, none outstanding. Search return 7/7, deletion 9/9, regression 8/8. Combined with seven automated checks, candidate ready for explicit production publication approval. Repeat browser verification on both production origins. Native confirmation retained; no independent accessibility or security assessment.

## v1.2 discovery candidate
Baseline 0865658d98b90fd5ab4600a022f9c06e4f591ca7. User waived 20-track live benchmark after work-network fetch failures; comparative quality and live API verification remain outstanding. iTunes UK default for new users; saved source preferences retained. Shared track/album search, heuristic ranking and reversible grouping, five-minute bounded cache for public APIs, no iTunes artwork. Spotify album browsing limited to 50 tracks (explicit error for larger albums); iTunes lookup capped at 200 results. Existing storage key and Spotify PKCE retained. Static syntax and DOM checks plus six isolated ranking/grouping tests passed. Browser regression pending. No independent security/accessibility assessment. Do not publish without explicit approval.

## v1.2 preview acceptance — 2 December 2026
User-reported browser verification: 51/51 passed, zero failed or outstanding (iTunes 12, search refinement 12, existing functionality 17, usability 10). Combined with 10 automated checks: 61/61. Live provider functionality accepted on the basis of user verification, not independent testing. Comparative 20-track benchmark remains waived; no quantitative superiority claim. All documented limitations retained. Candidate ready for explicit production publication approval; production remains v1.1.1 until approved.

## v1.2.1 layout maintenance candidate
Published v1.2 baseline f5b73dbd42c37f86aeffe0d8a7aef5627797867f. User production verification GitHub Pages 49/51, desktop/mobile layout failed; Cloudflare 51 pending. Screenshots showed inline track buttons and misaligned form controls. Dedicated title/action containers preserve original callbacks and drag handlers; scoped CSS removes label margin mismatch, standardises control sizing and wraps controls responsively. Syntax, reversible JS structural diff, CSS prefix preservation, mocked track structure and unchanged HTML/discovery/artwork checks passed. Browser layout and regression acceptance pending; no independent security/accessibility assessment. Comparative benchmark remains waived. No production publication authorised.

## v1.2.1 preview acceptance — 2 December 2026
User-reported browser verification 34/34 passed, zero failed or outstanding: track listing 6/6, alignment 7/7, responsive presentation 8/8, functional regression 13/13. Combined with 10 automated checks: 44/44. Candidate ready for explicit publication approval. Production v1.2 acceptance remains open; verify both hosts after corrective publication. Comparative benchmark waived; independent security/accessibility assessment outstanding. Browser results are user-reported, not independently reproduced.

## v1.3 Cassette Cover Studio candidate
Baseline b1974f1cca348efd4b0574d7e04b6ea270c60510. Reference: The Infinite Road Trip – Awesome Mix One, C90, 18 tracks, supplied six-page PDF (four blank pages). Removed visibility-only print CSS; isolated raster artwork print document, A4 landscape. Local procedural artwork, editable typography, prompt generation, JPEG-normalised uploads, six print formats and PNG export. Design stored in existing tape JSON; old records default safely; import limit 4 MB, image data capped at 650000 characters, uploads 10 MB and 1000px longest edge after resizing. Local storage quota remains; save/export backups recommended. Default J-card dimensions 100 x 65 mm, spine 12 mm, flap 26 mm; measure physical case, print 100%, disable headers/footers. Labels rectangular 89 x 22 mm without cutouts; physical fit not verified. Overflow generates additional sheets; long cover/spine/label text requires visual review. Fonts depend on installed system fonts. No direct AI API. Static syntax, DOM IDs, seven validation tests, persistence hooks, old print rule removal and unchanged discovery/artwork verified. No actual browser print or physical measurement performed; reference tape not imported or rendered in automated tests. User preview and full regression pending. Comparative benchmark waived and independent security/accessibility assessments outstanding. Do not publish without explicit approval.

## v1.3 typography refinement
Initial preview 63/67 passed, alignment failed; message, image fitting and guides pending. Mixtape test 2 PDF shows two pages with severe overlapping title/spine and track text. Correct canvas font units to px in millimetre-scaled coordinates; measured line spacing, explicit numeric bounds, independent sizes and alignments, multiline message, fit-to-space, overflow print guard, clear image fitting labels, solid outer cut and dashed internal fold lines. Ten mocked typography assertions passed; syntax and source preservation checks performed. Fit enabled by default, minimum title 6 pt and tracks 4 pt; fit reduces individual text blocks, not whole compilation uniformly. Browser canvas metrics, visual print output and physical dimensions still require user verification; PDF used as defect evidence, not automatically reproduced. No production publication authorised.

## J-card geometry refinement
User typography verification 32/33 passed; physical fit failed. Approved geometry 65 mm front width, 102 mm height, 12.7 mm spine, 27 mm flap. Extra panels precede front opposite spine; selectable 0–3, with A4 capacity guard (267 mm usable width). Legacy unversioned geometry swaps width/height, replaces original default dimensions, preserves other design settings; geometryVersion 2 prevents repeat migration. Reset preset and isolated ink-saving fitting sheet with horizontal and vertical 50 mm rulers added. Six geometry/migration assertions passed and JS syntax checked; actual browser printing and physical fit pending. Three default extra panels exceed A4 capacity and are rejected, not split or scaled. No production publication authorised. Prior benchmark waiver and independent assessment limitations retained.

## Final preview acceptance
User reported J-card geometry verification 23/23 passed, 0 failed, 0 blocked, including physical standard and extended case fit, both 50 mm calibration rulers, printing and preservation checks. Earlier typography verification 32/33 passed; remaining physical fit failure superseded by this result. Preview accepted on user-reported evidence; independent browser, security and accessibility assessments not performed. Waived music benchmark retained. Publication awaits explicit approval; production remains v1.2.1.

## Track listing layout refinement
Independent rear flap and insert rotation (0/90/180/270 degrees), distributed/flap/insert/duplicate placement, rotation-aware panel dimensions and clipping, separate labelled continuation sheets for duplicate overflow. Personal message appears once in duplicate mode, on insert or its continuation. Standard or zero-extra-panel format temporarily uses rear flap for incompatible saved placement and warns without discarding preference. Defaults preserve distributed upright layout. Twelve mocked logic assertions passed on initial implementation; final syntax checked and geometry/calibration/front/panel/print functions compared unchanged. Browser rendering, persistence roundtrip and print regression require user verification. No publication authorised.

## Final track listing layout acceptance
User reported 33/33 browser verification checks passed, 0 failed, 0 blocked, no outstanding checks. All rotation, placement, typography, overflow, printing, geometry, physical fit, persistence and regression checks accepted. Previous 23/23 geometry acceptance retained. Acceptance is user-reported, not independently reproduced. Existing A4 capacity, continuation-sheet, waived benchmark and independent security/accessibility assessment limitations remain. Final candidate awaits explicit publication approval; production remains v1.2.1.


## v1.4 — Advanced Panel Design (development candidate)
Baseline: production merge 122f90eb1880b83366aedfab1da40f49533d1fe8; v1.3 accepted by user on GitHub Pages and Cloudflare Pages (107/107 each). Separate branch mixtape-panel-v1.4; no production publication authorised.

- Versioned flat panel settings preserve v1.3 shared fonts, colours, sizes, rotation, existing cover artwork and geometry. Shared formatting defaults to the prior appearance; spine defaults to centred line block on both axes with existing manual longitudinal alignment retained. Each of three possible additional panels (numbered left-to-right) and rear flap has independent font, size, style, line spacing, alignment, text/background/accent colour and rotation when shared formatting is disabled. Shared track defaults and front font style are retained. Spine has independent font/style/colour/background and rotation, size and alignment.
- Rear flap and insert art can be none, front artwork or local upload; fill/fit, positioning, opacity and colour/opacity readability overlay. Procedural front artwork can be reused; its fit/position is determined by the procedural composition, not image crop controls. Accent colour currently controls the split-column divider. Ink saving suppresses panel artwork and decorative colours.
- Existing continuous listing plus fixed 90-degree two-column layout, and separate A/B insert panels requiring two additional panels. Separate mode puts Side A on first leftmost insert and Side B on second; optional third panel takes remaining A then B or note. Distributed placement can spill remaining A/B onto rear flap; duplicate keeps separate copies without duplicating personal message. Overflow on side-labelled continuation sheets uses shared track formatting for readability. Notes placed once in remaining space or on a separate continuation. Standard J-card fallback retained.
- Collapsible native details sections, only selected insert panels shown, responsive preview alongside controls on wide screens. Physical geometry, guides, calibration and isolated A4 print dimensions retained. Front uploads retain prior 650,000-character cap; each new panel JPEG capped at 350,000 characters, 10 MB input, 40M decoded pixel limit, max 1000 px dimension. Existing browser quota and 4 MB JSON import cap still apply; export backup recommended.
- 52/52 mocked Canvas/DOM regression assertions passed on final code; reproducible tests/panel-regression.cjs. Tests cover migration, roundtrip, geometry, controls, all 12 placement/layout combinations with track and note counts, opacity, ink saving and centring. JS syntax checked. index.html, mixtape.js, discovery.js and cassette.svg byte-identical to baseline; geometry/calibration/guides/border/labels source unchanged. No actual browser/physical printing, storage quota stress, independent accessibility/security audit or cross-host verification performed here. Browser preview acceptance pending. Prior benchmark waiver and all assessment limitations retained. Do not merge without explicit approval.

## v1.4 preview acceptance
User confirms 72/72 Advanced Panel Design browser and physical verification checks passed, 0 failed, 0 blocked, no outstanding checks. Combined with 52/52 mocked regression assertions, 124/124 checks passed across the two test sets. All eight acceptance categories confirmed. Browser and physical results are user-reported, not independently reproduced. Existing storage quota, paper capacity, continuation-sheet, benchmark waiver and independent security/accessibility assessment limitations retained. Publication preparation complete; explicit publication approval required. Production remains accepted v1.3 at 122f90eb1880b83366aedfab1da40f49533d1fe8.
