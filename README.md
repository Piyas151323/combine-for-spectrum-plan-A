# Study Library · Phase 6

Formetofy, Bangugenic and Englishify are available from the homepage and product directory. This is a local integration release. The package includes source and the assembled production dist directory.

## Run the assembled preview

Using Node 24 and npm from the project root:

```sh
npm ci
npm run preview
```

Open the URL printed by Vite. The server uses separate entries for the homepage and directory and handles HTML navigation under /tools/formetofy/. The included dist is ready to preview. For a source rebuild or development session, also install the product's locked dependencies:

```sh
npm ci --prefix products/formetofy
npm run build
npm run preview
```

Use npm run dev to work on the parent. It stages the Formetofy production build and both language product documents at startup. Restart it after editing product files to rebuild and restage them. For product-only hot reload run npm --prefix products/formetofy run dev and open its printed base URL; the platform directory is served by the parent.

## Phase 6 · Platform test report

**Local test result:** production build and browser regression checks pass. **Public release decision:** hold pending the deployment-specific cutover checks below. The approved local history recovery is included.

### Change and regression

On Phase 5, browser Back from an active Formetofy test returned to the practice hub with its bottom navigation missing. The practice component now clears its active-test flag when it unmounts. Repeating the sequence restored navigation, and abandoning the test did not create a completed attempt. The integration changes are in Formetofy’s src/pages/Practice.tsx, src/pages/TestPlay.tsx and src/lib/storage.ts. Added qa/browser_checks.py and qa/history_checks.mjs, updated this report and rebuilt dist. The parent source, both language products, existing data keys and original uploads were preserved.

### Approved learner-history recovery

The previous validator discarded the entire in-memory list if one attempt failed validation. A subsequent save could overwrite otherwise valid attempts. The integrated reader now validates each attempt independently and displays valid records in their original order, including optional or additional legacy fields. Reading the progress screen makes no repair write.

Before a save or mistake-review edit changes damaged history, Formetofy retains the **exact original localStorage string** on the same device under a separate key beginning with `trig-attempts-recovery:`. It reads the backup back to verify it. Identical raw content can reuse a backup. Distinct damaged payloads retain separate backups. The source is checked again before the active history write. The normal latest-50 retention policy still applies on a new completed test. Lifetime statistics stay separate.

If a backup cannot be written or verified, or the active history cannot be written, the attempted history edit stops. On the finish screen a message lets the learner retry. Fully unreadable JSON is kept verbatim in the backup; only records in a parseable array can be validated and automatically recovered. Backups stay on the learner’s browser origin. A different hostname or cleared browser data still requires a separate transfer or restore process.

### Tests performed

| Check | Result |
| --- | --- |
| Clean build | Installed both locked dependency trees in a new copy, built Formetofy and the parent, and rebuilt after the fix. Parent and Formetofy TypeScript checks passed. Formetofy ESLint returned zero errors and the same 11 warnings as Phase 5. The existing large-chunk warning remains. |
| Browser matrix | Headless Chromium 133 and Firefox 153 both passed the seven test groups in the included suite. Used fresh local profiles and synthetic progress. For presentation comparisons, used the original Tailwind CDN script cached locally and blocked external resource requests. |
| Routing and keyboard access | Opened the parent pages, all three products, and all five Formetofy formula and practice chapter URLs directly. Missing resources and unknown product paths returned 404. Verified keyboard skip navigation and checked for horizontal overflow at 320, 390, 768 and 1366 CSS pixels. The responsive measurements cover the parent pages and representative product screens. |
| Learning flows | Answered a quiz in every Bangugenic chapter. Completed Englishify’s eight-step guide, ordinary flashcards, passage reveal and answer keys, and a correctly scored rearranging sequence and retry. Verified chapter-specific reset, cancel and preservation of a second chapter’s saved card in each language tool. |
| Shared profile | At 390 and 1366 px in Chromium, completed Formetofy mistake review, verified the lifetime count increased from 75 to 76, saved and marked cards in both language tools, reloaded and returned through the directory. Other products’ seeded records remained intact. |
| History retention | The actual storage module retained the newest 50 attempts and advanced the independent lifetime count from 120 to 121. Recovery fixtures covered mixed records, unreadable JSON, malformed top-level values, retained legacy fields, blocked backups, failed verification, failed history writes and repeat saves. A six-question browser exercise injected a backup quota failure and then retried successfully with the valid attempt retained, the raw string backed up and the lifetime test count incremented once. |
| Offline and isolation | Formetofy’s manifest, start URL, icons and worker scope passed. A cached chapter reopened with browser offline emulation and, separately, after stopping the HTTP server in each browser. The parent and language pages were outside that worker’s control. The directory and language products could not open fresh documents with the origin server stopped. |
| Upgrade and rollback | Switched a disposable same-origin preview from the Phase 5 scoped worker to Phase 6 and back. Chromium observed each replacement, retained seeded storage values and reopened a chapter offline on both releases. Existing root-scoped installs are a separate case. |

### Outstanding issues

1. **Live cutover remains unverified.** Existing root-scoped Formetofy workers can intercept the parent directory. Rehearse their retirement and installed-app launch behavior on a representative device before public cutover. A changed hostname needs a separate data-transfer plan. Live Firebase auth, concurrent-device sync, hosted analytics, real Netlify responses, Safari/iOS and physical device installation are outside the verified matrix.
2. **Demo connectivity matters.** Plan for an available host and the language products’ presentation assets. The scoped Formetofy offline pass does not provide full-platform offline coverage.

### Repeating the tests

Run `node qa/history_checks.mjs` on Node 24 after installing the product dependencies to exercise storage recovery against in-memory records. Simulated quota and verification failures intentionally log storage errors. Each recovery group should finish with PASS.

Start the included preview following the instructions above. The QA runner is optional and adds no runtime dependencies. In a Python environment with Playwright and its chosen browser installed, run from the project root:

```sh
python qa/browser_checks.py http://127.0.0.1:4173 --engine chromium
python qa/browser_checks.py http://127.0.0.1:4173 --engine firefox
```

Use --executable for an existing compatible browser binary. Supply --tailwind with a local copy of the original CDN script to repeat the controlled-resource test. Without that option the browser uses the application's ordinary network requests. All storage and reset tests run in new browser contexts. The runner expects a local preview, never a live learner profile.

## Phase 5 · Platform integration

The homepage and directory share the registry in src/products.ts. Each available product has a stable ID, display information, an output kind and optional internal routes. The platform derives entry URLs, development and preview routing, staged product directories and the generated Netlify _redirects file from this registry. The directory stores its selected subject in the URL, so reload and browser Back recover the selection. Each product link has a distinct accessible name. All tools inside a product opens the complete directory.

### Add a product

For a static product, place its deployable files in products/<id>/ with an index.html. Add its metadata to src/products.ts using a unique URL-safe ID and output 'static'. Keep source-only files outside that public folder. For a compiled product, use output 'dist' and arrange for its own build to finish before the parent build. List internal document routes that need entry-point rewrites. The current build command already builds Formetofy. A new product with an independent build system will need an appropriate build step. Each product owns its learner data and styles.

### Phase report

- Changed src/products.ts, src/main.tsx, vite.config.ts, package.json, netlify.toml, this README and generated dist. Retired scripts/stage-product.mjs. The parent TypeScript check and the production builds passed. Formetofy retained its existing bundle-size warning.
- The previous release required the same static product IDs in its directory, staging script and routing configuration. The registry now drives all three. The parent also used to lose its subject filter on reload; a subject URL now restores it.
- Chromium tests used one same-origin profile per viewport, at 390 and 1366 px. Each learner started with a historical Formetofy attempt and a lifetime count of 75 tests. A real keyboard answer raised the count to 76. The learner then saved and marked cards in Bangugenic and Englishify, returned to the directory, reloaded the products, and revisited Formetofy progress. The saved cards and statuses survived. Formetofy's storage matched exactly before and after the language sessions. Visiting Englishify left the Bangugenic record intact.
- Checked directory filtering, reload, Back, product-specific accessible link names, product return links and the Formetofy worker's scope. Its worker controlled neither parent route nor either language document. Tests used simulated learner data, local Tailwind for the language screens and blocked external network resources.
- In a temporary build, a fourth static product was added with one registry record, its document and a companion asset. Both entry URL forms and the asset resolved. Missing files and unknown product paths returned 404. That fixture is excluded from this release.
- Verified that product source files and compiled product artifacts match the Phase 4 ZIP byte for byte. The three original uploads also match the originals used during the audit.
- No production origin or deploy was selected. This phase does not transfer existing users between origins. Existing Formetofy root-worker retirement, live hosting and Firebase checks, and a deployment rollback rehearsal remain open. Platform-wide Phase 6 testing is pending.

Earlier sections below record how each product was originally integrated. The Phase 5 instructions above describe the current build.

## Phase 4 · Englishify

Open /tools/englishify/ to use Englishify. Its settings menu includes **সব লার্নিং টুল** to return to the platform directory. The product keeps its own chapter navigation, theme, fonts, screen history, practice controls and onboarding. No new dependency or backend was added.

### Implementation

Added products/englishify/index.html and enabled its registry entry in src/products.ts. Updated scripts/stage-product.mjs and vite.config.ts to stage and serve both language products at their own directory URLs. Regenerated dist and updated this guide. In Englishify itself, the changes are the return link and the cloud snapshot correction described below. Formetofy and Bangugenic source and built files are identical to the preceding package. Checksums of all original uploads matched.

### Verification

- The production build and parent TypeScript check passed. Development checks covered both spellings of the Englishify entry URL, the Bangugenic directory, a Formetofy deep link, and a missing Englishify asset. The missing asset returned 404.
- Browser tests compared the original and integrated data for all 1,904 learning items. Counts were 175 changing sentences, 179 prepositions, 35 rearranging exercises, 45 modifiers, 31 preposition passages, and 1,439 synonym/antonym items.
- The eight-step guide completed on first visit, stayed closed on reload, and reopened from settings. A returning learner with legacy progress retained a saved card, review status and dark theme, and received the existing-user onboarding flag. The saved card also survived a trip through the directory. Bangugenic and Formetofy control keys retained their seeded values.
- Tested flipping, saving and marking ordinary cards, list search, browser Back and chapter reload. For rearranging, an accepted sequence received full marks. Retry reset the answer sheet and a shifted sequence received review status. Modifiers and preposition passages retained individual blank reveal, reveal-all and answer-key controls.
- Home and modifier-passage screenshots matched at mobile (390 px) and desktop (1366 px) widths after the screens settled. An earlier mobile home capture differed shortly after guide dismissal. These comparisons used identical cached Tailwind code and fallback fonts in Chromium.

### Defects and remaining issues

The original could suppress the upload when local progress was newer than the Firestore snapshot. A simulated snapshot reproduced the skipped write. Englishify now checks timestamps before suppressing writes during a remote update. The simulated newer-local case produced a write to the original document path, and the newer-remote case updated local state without an echo write. The original auth mode, default app ID, data keys and chapter document names are preserved.

The local server returns 404 for the Vercel analytics endpoint. Learning flows passed with that endpoint unavailable. Live Firebase authentication and multi-device sync, hosted analytics, external font delivery, and device-level PWA cutover remain deployment checks. Progress from a different origin still requires a transfer decision. The earlier Formetofy root-worker release blocker remains open.

## Phase 3 · Bangugenic

The directory opens the original Bangla application at /tools/bangugenic/. The settings menu includes **সব লার্নিং টুল** to return to the directory. Chapter data, Bengali copy, CSS, fonts, localStorage keys and Firebase document paths come from the original product. Existing host-injected Firebase settings are deployment-specific and must be supplied per product when used.

### Work and files

- Added products/bangugenic/index.html, with the directory link and a focused sync correction.
- Enabled the entry in src/products.ts and extended scripts/stage-product.mjs to stage the document. vite.config.ts resolves its directory entry in development and preview. The assembled production dist contains the actual directory index.
- Updated this guide and rebuilt dist. The platform uses the existing dependency set. All three original upload hashes matched their original SHA-256 values.

### Verification

The production build and parent TypeScript check passed. Browser comparisons covered all seven chapters. Each chapter was opened in the original and integrated apps, with a card flipped, saved, marked for review and a quiz answered. The tests exercised list search, browser Back, reload, a legacy grammar record, theme persistence and the return trip through the platform directory. Formetofy's storage key was seeded separately to verify isolation. A desktop pronunciation exercise covered the saved filter, a rule dialog, Escape, and an incorrect quiz answer. Home screenshots matched at 390 and 1366 CSS pixels under the same resource conditions. The tests used a cached copy of the external Tailwind script, local fallback fonts, and simulated Firebase modules.

| Chapter | Cards |
| --- | ---: |
| শব্দশ্রেণি | 200 |
| পরিভাষা | 308 |
| উচ্চারণ | 212 |
| বানান | 170 |
| বাক্য রূপান্তর | 245 |
| সমাস | 221 |
| অপপ্রয়োগ শুদ্ধিকরণ | 234 |

### Defects and remaining issues

The original cloud snapshot handler suppressed an attempted upload when the local record was newer. The integrated handler checks timestamps before entering its remote-application guard. It leaves save status to the pending write and always releases the guard after reading a snapshot. Simulated snapshots reproduced the skipped write in the baseline and verified a newer-local upload and newer-remote application in the integrated copy. Production Firebase authentication, access rules, live writes and concurrent devices still require validation in the intended hosting environment.

A development-server check also caught a 404 at the directory URL while the explicit HTML URL worked. The route now resolves in both development and production preview. Bangugenic continues to rely on external presentation assets and has no standalone offline service worker. Old-domain device progress still needs an origin-aware cutover decision. The earlier Formetofy root-worker issue remains a production release dependency.

## Architecture and changed files

The typed registry in src/products.ts enables the Formetofy entry. Parent package.json orchestrates the build. scripts/stage-product.mjs copies the product build into .generated, which the parent Vite build includes in dist. vite.config.ts gives HTML navigation under the product path its own entry document. netlify.toml specifies the production build and the product's known deep routes. Future hosts must implement equivalent routing.

Inside the product, vite.config.ts sets the build and PWA bases, scopes navigation fallback and names product caches. index.html relies on one generated manifest. src/App.tsx sets the router basename, src/pages/NotFound.tsx returns to the scoped home, and src/components/Layout.tsx adds All tools on the home screen. Product-local root hosting rules are excluded from this copy. All original uploads are retained. No database migration or change to a storage key, learner schema, formula, scoring algorithm, or chapter was required.

## Phase 2 verification and release status

Both original and integrated production builds succeeded, with the existing bundle-size warning. Checks used local Chromium and synthetic learner records. Fourteen screen texts were compared across both builds, including formulas and practice settings in every chapter. A settled trigonometry formula-screen screenshot matched pixel for pixel at 390 and 1366 pixels. A seeded legacy attempt with no correctFormulaIds loaded, and 75 lifetime tests survived alongside one retained attempt. A correct mistake-review answer updated statistics and removed the old mistake in both builds. A six-question differentiation session produced the same 2/6 score, four mistakes, correct formula IDs 115 and 119, and personal best in both builds. Opening the product from the directory and returning from its home succeeded.

The integrated app exposes a single scoped manifest. Its icons loaded, a previously cached app shell opened a chapter offline, and the worker did not control the parent directory in a fresh profile. A simulated worker update replaced the controller and preserved a preference on reload. Nonintegrated products and a missing product asset returned 404 in preview. Upload SHA-256 hashes remained identical.

## Existing installation cutover

A same-origin deployment rehearsal reproduced the legacy root worker serving old Formetofy HTML at /tools/ after the server switched to the new platform. Installing the new scoped worker is insufficient to retire that registration. On an already-used production origin, inventory active registrations and existing installed-app identities first. Prepare and validate a staged legacy worker update at its original script URL and a route for old launch URLs in a representative device profile. Preserve browser storage throughout. Keep the existing deployment available until old installed clients, returning web learners, and rollback are verified. The local rehearsal retired the old registration only in a disposable profile. This package performs no automatic retirement.

A new hostname needs a separate learner-data transfer decision. Installing the new PWA on a new hostname cannot retrieve records from the previous hostname. Live hosting, deployed analytics, OS-level installed-app upgrades and real-user data transfer remain unverified.
