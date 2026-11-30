# Consolidation v1.1 — release checklist

Source changes proposed, not visually certified.

- Verify both deployed hosts and root/subpath mapping; absolute HTML paths remain in the source.
- Check both themes at 320, 390, 768, 1100 and 1440px: font loading, contrast (WCAG AA), card wrapping, overflow, image crops and keyboard focus.
- Verify all legacy redirects, duplicate-free menus, active states, reading controls and theme persistence.
- Check all remaining Wildernet and game pages, assets and internal anchors. Do not change game mechanics or story content.
- Compare rendered pages before extracting duplicate Learning/Technology components or inline music CSS.
- Review whether development templates should remain in published directories.

## Automated review branch checks
Run `python scripts/audit_site.py` for the local reference inventory. `scripts/browser_audit.py` uses Playwright with a local server mounted at `/the-infinite-detour/`. The non-deploying Consolidation quality checks workflow runs on maintenance branch pushes; it uploads JSON findings and screenshots. Findings are reported even if checks finish successfully. Review them before merging; use `--strict` to fail on findings. This is a local simulation, not verification of live Cloudflare or GitHub Pages routing, font loading, or visual design.

## First full QA result (run 46482595734)
- Static: 249 HTML files (188 editorial, 42 redirects, 17 standalone games, 2 other); no reported issues; one empty asset-directory placeholder.
- Browser: 934 checks, 124 screenshots; 60 overflow findings (30 pages at 320px in both themes), 8 false-positive active-link findings for the 404 page, 187 external-image load failures covering 44 distinct reported sources. No local image failures were reported.
- Follow-up: narrow header sizing fixes, more detailed overflow diagnostics, explicit 404 navigation exception, and a non-destructive image failure notice for externally hosted figures. External source failures are separately reported; they are not assumed to be permanently broken or fixed by the notice. A second run is required to confirm the layout changes.

## Functional smoke checks
The workflow also exercises shared mobile-menu controls, theme persistence, legacy redirects, the Wildernet chapter selector, bookmarks and font-size controls, and launches all standalone browser games without playing them. Results are reported separately in interaction-audit.json. A launch check is not a full gameplay test. Third-party image failures require independent source review; no image licences or replacement artworks have been assumed.

## Second full QA result (run 46484567844)
- Static: 249 HTML files, zero issues; one intentionally empty asset placeholder.
- Browser: 934 checks, 124 screenshots, zero reported layout/navigation/local asset issues (previously 60 overflow and 8 404 exceptions). 200 external-image failure observations across 47 distinct URLs; transient availability varies between runs.
- Functional: 56 of 61 checks passed. The reader bookmark failed. Four standalone games reported launch errors: cartographers_procedural_exploration_engine.html (Unexpected token ')'), cartographers_ship_management.html (Unexpected identifier 'buyFuel'), magnificently_inconvenient_rpg.html (Invalid or unexpected token), orbital_dead_station.html (nav(...).join is not a function). No game source was changed. These are a separate functional repair backlog requiring approval; launch checks are not gameplay tests.
- Reader correction: align explicit chapter jumps with measured sticky control height and remove intermediate smooth-scroll bookmark updates; preserve all manuscript bytes before the reader script. Retest required.

## Deployment and font checks
A read-only browser probe tests the two existing public hosts separately from the branch preview. It reports response status, final URL, loaded shared stylesheet presence and background token, and samples declared and loaded font faces on the local preview. Shared foreground/background token contrast ratios are reported for dark and light themes. This is not exhaustive per-element WCAG compliance or human visual inspection. Dark faint metadata has been strengthened for readability. No production deployment is initiated by this workflow.

Light-mode shared accent and secondary accent were also darkened to reach at least 4.5:1 on the three standard neutral surfaces; the warm/teal colour identities remain intact. All per-section accent and image-overlay combinations still require review.

## Third completed QA result (run 46487778137)
- 249 HTML files: zero static issues; 934 browser checks: zero local layout/navigation/asset issues; 124 screenshots.
- 57/61 functional checks passed, including Wildernet chapter/bookmark/size controls. Four original standalone game errors remain out of maintenance scope.
- All 30 sampled shared text/background token combinations meet 4.5:1; minimum measured light-mode combination 4.55:1. This is token contrast, not exhaustive per-element verification.
- DM Sans and DM Mono loaded on all nine root sections in both themes; Playfair Display loaded on eight, not reported loaded on Journal. Body font was DM Sans throughout.
- Published probes: 21/22 sampled routes returned 200, one Cloudflare root Faith route returned 404. GitHub Pages Faith worked. The repository contains all Faith pages and its stylesheet. The production Cloudflare deployment configuration is not available in this repository; do not assume cause.
- 198 external-image failure observations across 49 distinct URLs. No local failures. Separate image reliability follow-up; original sources retained.
- Preserve authored navigation paths pending Cloudflare diagnostics rather than force root-domain links. A separate read-only production route job checks both root and prefixed Faith routes and actual links on the home page. No production configuration changes or deployment.
