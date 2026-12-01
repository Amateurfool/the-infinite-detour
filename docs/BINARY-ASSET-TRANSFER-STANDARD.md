# Binary Asset Transfer Standard v1.0

Approved: 1 December 2026.

Scope: generated or otherwise authorised binary assets for The Infinite Detour. Complements the shared design specification, image register and copyright standard.

## Procedure

1. Prepare and optimise the approved asset. Preserve format, aspect ratio, animation where relevant, provenance and accessibility metadata. Calculate byte count and SHA-256.
2. Create a temporary UTF-8 HTML transfer envelope with a data URI containing the complete Base64 payload, exact repository destination, media type, byte count and hash. For larger assets use bounded, numbered envelopes if necessary; reconstruct the complete payload before upload. Keep transfer files outside the published website.
3. Read the full envelope through the file reader. Check for truncation and ensure the decoded byte count and hash agree with the source.
4. Create a Git blob using the GitHub binary blob API with encoding set to base64. Do not pass binary bytes through UTF-8 text-file create/update operations.
5. Create a Git tree referencing the returned blob SHA at the intended asset path. Stage on a separate branch alongside approved referencing pages.
6. Fetch the staged file through the repository file API with encoding set to base64. Compare the complete normalised Base64 payload or independently calculated SHA-256 against the source. Verify the file path and format.
7. Review the complete staged diff, confirm the current main head and publish only with explicit release approval. Verify both hosting platforms after deployment, including the HTTP status, content type and image hash.
8. Record failures explicitly; never claim upload or live verification without evidence. No credentials or private assets in public transfer files. If an envelope cannot be read completely or the asset exceeds connector/hosting limits, use an approved alternative or request manual upload.

## First verified transfer

- Asset: assets/images/unexpected-detour.webp
- Format: WebP, 1448 × 1086
- Bytes: 323506
- SHA-256 (source): 618c08752b817b56feb7cebbba5cec5e58f86e0cfc1d8395436c686175001389
- Git blob SHA: 75485465a79136e039c4172bc47728ac146b203d
- Release: 19023524ecac3018ef175122cb45ec90ca84cf23
- Verification: complete Base64 payload retrieved from staged repository matched original envelope exactly.
- Artwork: AI-generated for the website; no third-party licence claimed.

The method has been demonstrated for this WebP file, not yet for every binary format or large file. Preserve this distinction in future reports.
