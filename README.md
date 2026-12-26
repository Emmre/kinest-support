# Kinest — Official website and support

Free, ad-free, native offline video player for iPhone and iPad. No account or subscription required.

- [Website](https://emmre.github.io/kinest-support/)
- [App Store](https://apps.apple.com/app/id6828201465)
- [Guides](https://emmre.github.io/kinest-support/guides/)
- [Compare video players](https://emmre.github.io/kinest-support/comparisons/)
- [Support](https://emmre.github.io/kinest-support/support/)
- [Privacy](https://emmre.github.io/kinest-support/privacy/)

## Structure

- `_src/`: shared layout, translated navigation and landing copy, page metadata, guides, comparison data and verified source links, schema and content fragments.
- `assets/`: actual app visuals, a single graphite stylesheet, and a progressive-enhancement support script.
- `scripts/`: dependency-free Python 3 generator, validator, and prefix-aware local preview.
- `guides/<topic>/index.html`, `comparisons/<topic>/index.html`, `support/index.html`, `privacy/index.html`, locale directories: generated canonical HTML.
- Legacy .html files: permanent compatibility stubs for bookmarks, installed-app links and indexed URLs.
- `release.json`: one source for app version metadata.
- `googlea32b2021a4d5378d.html`, `BingSiteAuth.xml`: preserve verification files.

## Development

Edit source, not generated HTML. No frontend framework, runtime layout injection, backend or analytics.

```sh
python3 scripts/build_site.py
python3 scripts/check_site.py
python3 scripts/build_site.py --check
python3 scripts/serve_site.py --port 8000
```

Open http://localhost:8000/kinest-support/. GitHub Pages deploys committed static files from main. Commit source and generated output together. Keep the old root style.css only for cached legacy pages.

For each app release edit release.json and run the generator/checks; review affected guides and screenshot accuracy, not just the version. Design images contain no version-specific marketing copy. See [SEO/GEO maintenance](SEO_AND_GEO.md) and [design system](DESIGN.md).

The support form prepares an email draft. It does not transmit user information or report a delivery success; the visitor sends it in their email client.

Copyright © 2026 Emre Saraç.
