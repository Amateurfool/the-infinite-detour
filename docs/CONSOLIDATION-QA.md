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
