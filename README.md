# Mattia Rengo's portfolio

Run `python3 build_site.py` from this directory and serve `dist/` locally with `python3 -m http.server 8000 --directory dist`. GitHub Actions runs the same build and publishes that directory.

`content/shared.json` holds links and shared facts. The seven localized files in `content/` (`en.json`, `it.json`, `es.json`, `pt-BR.json`, `fr.json`, `de.json`, `zh-Hans.json`) hold interface labels and professional descriptions. The build renders all seven HTML pages from the same layout: English at `/`, Italian at `/it/`, Spanish at `/es/`, Brazilian Portuguese at `/pt-br/`, French at `/fr/`, German at `/de/` and Simplified Chinese at `/zh-hans/`. Language and theme initially follow the device (English fallback), and each page carries localized title/description, `hreflang` alternates and Open Graph/Twitter metadata pointing at the 1200×630 `images/og-image.png`, generated with the existing Playwright tooling (`npm run og:image` in `.github/frontend-quality`) when the visual identity changes. The standard-library-only production build validates its dimensions and copies it into `dist/images/og-image.png` without installing a raster library or browser. The existing Europass PDFs remain in `cv/` (English and Italian only). The publishing build copies only the assets and documents it uses.

The build also publishes localized privacy notices at `/privacy/` and each locale-specific subdirectory. All 14 routes carry canonical URLs and reciprocal hreflang, and are included in the sitemap.

Frontend quality: see [test and baseline coverage](.github/frontend-quality/README.md). The PR workflow runs static build checks, axe and Playwright visual comparisons.
