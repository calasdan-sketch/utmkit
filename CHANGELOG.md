# Changelog

## 0.1.2 - 2026-11-27

- `batch --qr` without the `qrcode` package now exits 1 with a clear message instead of a warning and exit 0.
- Index page and `links.csv` hardened: HTML escaping covered by tests (slug, link, QR name, quotes, obfuscated `javascript:`/`data:` schemes never linked); spreadsheet formula cells in `links.csv` are neutralised with a leading `'`.

## 0.1.1 - 2026-11-27

- `python -m utmkit` now works.

## 0.1.0 - 2026-11-08

First release on PyPI.

- `utmkit` CLI that builds batches of UTM-tagged campaign links from CSV with consistent slugs and validation.
- Optional `--rules` allow-list for source, medium and campaign; warns on duplicate final URLs.
- `parse` command to decode and check a tagged URL.
- Optional QR codes (SVG needs only the `qrcode` package; PNG needs the `qr` extra) and a static index page.
