# MB Secure

GitHub Pages serves the static files at the root of main on www.mbsecure.nl.
A push to main publishes the site. No build step or prototype is required.

## Editing

Serve the repository root on loopback with `python3 -m http.server 8000 --bind 127.0.0.1`.
Open http://127.0.0.1:8000/ with the trailing slash. Check both themes.
The shared typography, palette and font licences live in Peil. Layout and
article styles live in assets/css. Keep shared header, footer and theme
markup consistent across pages. Preserve the active navigation item.

For a new post, copy a similar article into blog/YYYY/MM/slug.html. Update
the title, metadata, canonical URL, structured data, date and article.
Use local images with dimensions, alt text and a fallback format. Include
the viewer and syntax highlighting only where used. Check relative URLs
from the article and add a directory redirect for the extensionless URL.
Update adjacent article links, both archive pages, sitemap and feed.
Preserve existing RSS GUIDs and public paths. Keep the tests' page inventory
and archive counts aligned with any pagination changes.

## Checks

Use Node 24, Python 3.11+, Chrome and the Lighthouse CLI. Install dependencies
with `npm ci --ignore-scripts` and install the dependencies listed in
pyproject.toml into a virtual environment. Run `python -m playwright install chromium firefox`
and `./scripts/check.sh` with that environment active.

Chromium compares both themes at 375 and 1280 pixels with local, untracked
references in tests/snapshots/peil-svg. Keep a separate copy of the approved
references. For a fresh checkout use an independently verified production
checkout as the source for missing screenshots. Use the capture and reference
helpers in tests/test_visual.py with a fresh Chromium page per case. Never
overwrite a failed reference with the candidate. Verify intentional design
changes against a separately approved design before publication.
