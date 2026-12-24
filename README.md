# Kinest — Official website and support

Kinest is a free, ad-free, native offline video player for iPhone and iPad. No account or subscription is required.

- [Website](https://emmre.github.io/kinest-support/)
- [App Store](https://apps.apple.com/app/id6828201465)
- [Guides](https://emmre.github.io/kinest-support/guides.html)
- [Support](https://emmre.github.io/kinest-support/support.html)
- [Privacy Policy](https://emmre.github.io/kinest-support/privacy.html)

## Website structure

Static HTML/CSS on GitHub Pages. Six localized landing pages (EN, TR, JA, KO, ES, PT-BR), six focused English guides with real Kinest screenshots, support, privacy, sitemap, crawler policy reference and optional llms.txt. No backend, JavaScript framework, tracking SDK or paid service.

See [SEO_AND_GEO.md](SEO_AND_GEO.md) for maintenance, indexing and post-deployment verification.

## Local preview

Run `python3 -m http.server 8000` from the repository root and open http://localhost:8000/. Run `python3 scripts/check_site.py` for offline metadata, links, schema and sitemap validation.

Copyright © 2026 Emre Saraç.

## Release version

Edit the single source `release.json` on each release. Run `python3 scripts/sync_release.py` to regenerate static version values in the HTML, JSON-LD and llms.txt, then `python3 scripts/check_site.py` to reject stale release metadata before committing. Review feature descriptions and screenshots separately; the release version does not imply any feature was added unless verified.
