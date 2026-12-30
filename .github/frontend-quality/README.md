# Frontend quality gate

Run from the root (Python 3.13 and Node 24 recommended): build the site, then run scripts/test_build.py. In this directory run npm ci,
npx playwright install chromium, and npm test. The loopback server starts automatically.
On Windows use PORTFOLIO_PYTHON=python (or an explicit Python executable).

Coverage: seven locales × two themes × home/privacy, accessibility checks at 320px
and reflow at 320/375/768/1024/1440. The suite also checks keyboard navigation,
persisted preferences and that the pages make no third-party requests. Visual
comparisons cover en/de/zh-Hans at all five widths in both themes for home and
privacy (viewport screenshots), plus mobile header baselines for home.
Axe results and unresolved checks are attached to the report; automated checks
do not establish full WCAG compliance or replace physical device review.

Baselines were generated on Windows using the pinned Playwright Chromium version;
CI uses Windows as well. If a hosted runner differs in fonts or native controls,
review the visible diff before updating the baseline (never update in ordinary CI).
Normal CI uses updateSnapshots=none. Intentionally changed screenshots must be
reviewed and explicitly regenerated with npm run baseline, then committed;
explain the changes in the PR.

Security scans run in the same PR workflow: Gitleaks on committed changes and npm audit on the test lockfile. The production Python build uses only the standard library. The Pillow dependency was removed after the 2026-12-30 audit identified [CVE-2026-137940](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9) in the newest stable release. There is no vulnerability suppression. To regenerate the social card when portrait or branding changes, run npm run og:image using the already pinned Chromium tooling, inspect the 1200×630 PNG, and commit the updated source asset. Production build copies and validates that image; it does not install a browser or raster library.
