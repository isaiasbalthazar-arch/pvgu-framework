# PVGU Studio 0.2.1 — candidate build, 31 December 2026

Status: draft for review. The public release remains 0.2.0. This branch does not authorize publication to Blogger or any scientific execution. The 17 records, physical models and numerical core are unchanged. Version metadata in the JSON export now matches the visible Studio version.

## Editorial integration

The official `build.py` builds the versioned Studio and, optionally, composes both local Blogger previews from the private 0.2.0 publication plan. The plan and the composed page HTML must stay outside this public repository. Nine exact editorial substitutions are defined in `editorial_rules.json`; `blogger_editorial.py` rejects unknown base commits, unexpected text, duplicate managed blocks and existing output files. The existing Apps Script manager still needs a reviewed migration to consume the editorial rules; this branch does not modify it or publish anything.

Run from the studio directory:

```sh
python build.py
node test_core.js
node test_observables.js
python test_browser.py
python test_release.py
python test_editorial.py
python build.py --approved-feed results.json --feed-url https://raw.githubusercontent.com/isaiasbalthazar-arch/pvgu-framework/main/studio/results.json
python test_public.py
```

Optional local composition (choose a new output directory outside the repository):

```sh
python build.py --approved-feed results.json --feed-url https://raw.githubusercontent.com/isaiasbalthazar-arch/pvgu-framework/main/studio/results.json --blogger-plan /private/path/plan.json --blogger-output /private/path/preview-021
```

The approved feed refers to previously approved scientific records, not authorization for the new release. `release_candidate.json` remains draft with auto_publish false. Only the canonical approved feed generates this candidate manifest; fixture tests do not. Verify generated artifact hashes, run the full build and test suite, review the publication plan, and obtain separate approval before deployment.

The candidate HTML and editorial module/rules were independently compared with the local 0.2.1 candidate. Local browser regression checks passed for both composed pages at 390 and 1280 px with a mocked feed, including export version metadata. Full official build and its original test suite still require execution in a GitHub checkout. `tests.log` below records the prior 0.2.0 tests, not a new official run.

## Previous 0.2.0 release documentation (historical)

# PVGU Studio 0.2.0 — 30 December 2026

Public editorial update authorized by the project coordinator. Preserve Marco 46A and all original scientific files. This edition contains 17 public summaries, eight capability sections, the tensor laboratory and three conditional observable calculators. The updated public source is `studio/results.json` on main. The public summaries link to SCIENTIFIC_NOTES.md; raw internal audit packages, reserved data, credentials and private Drive references are not included. This is an editorial publication, not a ratification of PSR, a scientific validation or an opening of S01–S04. VERBO remains independent; GENESIS 005 remains suspended.

## Rebuild and test
Run `python build.py` to generate local preview and fixtures, `node test_core.js`, `node test_observables.js`, `python test_browser.py`, `python test_release.py`. Then run `python build.py --approved-feed results.json --feed-url https://raw.githubusercontent.com/isaiasbalthazar-arch/pvgu-framework/main/studio/results.json` and `python test_public.py`. Browser tests use Chromium (`/usr/bin/chromium`) and Playwright. The 350 numerical/schema checks and browser tests passed locally; network behavior was tested with intercepted responses. The `results.example.json` and `results.draft.json` files are test fixtures, not approved feeds. `PVGU_Studio_Previa.html` is the standalone page; the build also generates `PVGU_Studio_Blogger.txt` (HTML fragment).

## Blogger deployment
Back up the current HTML of each page separately. In the standalone Studio page replace only its previous Studio block; in Portal + Studio keep the portal content and replace only the previous Studio block. Use the generated fragment in the HTML editor, once per page (one `pvgu46` root). Save as draft/preview, check languages, mobile/desktop, calculations, feed and fallback, then publish. No Blogger administrative connection is available in this session. Do not overwrite the portal navigation or content. The public JSON is fetched automatically at load. Updates to records use reviewed changes to JSON; changes to calculations or presentation require a new build and deployment. Never put credentials in the page. The page does not execute Python simulations or perform daily monitoring.

## Scientific scope
The eight capability modules are initial interface sections, not eight independent computation engines. CMB, DESI and JWST links are dated references, not an automated radar. Models, assumptions, units and limits are labeled; no new fit or inference has been undertaken. Keep original negative results and private custody unchanged. See SCIENTIFIC_NOTES.md for the scoped register.
