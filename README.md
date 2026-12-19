# Mattia Rengo's portfolio

Run `python build_site.py` from this directory and serve `dist/` locally with `python -m http.server 8000 --directory dist`. GitHub Actions runs the same build and publishes that directory.

`content/shared.json` holds links and shared facts. `content/en.json` and `content/it.json` hold localized interface labels and professional descriptions. The build renders both HTML pages from the same layout, with English at `/` and Italian at `/it/`. The existing Europass PDFs remain in `cv/`. The publishing build copies only the assets and documents it uses.
