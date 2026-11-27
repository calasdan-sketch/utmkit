<!-- Image URLs are absolute on purpose: GitHub resolves relative paths, PyPI does not. -->
![utmkit: campaign links, done consistently](https://raw.githubusercontent.com/calasdan-sketch/utmkit/main/docs/brand/utmkit-banner.png)

**Batch-build UTM-tagged campaign links from a CSV, with consistent names, validation that catches analytics-wrecking mistakes, optional QR codes and a static index page.**

```bash
pip install utmkit
```

```text
$ utmkit validate spec.csv
WARN  row 2: not_lowercase: utm_source='Instagram' should be lowercase (analytics tools split cases)
1 finding(s)
$ utmkit batch spec.csv --out-dir out --fix --html
INFO  row 2: fixed: utm_source: 'Instagram' -> 'instagram'
2 link(s) -> out/links.csv
```

*Real output from a throwaway folder with the two-row `spec.csv` shown under [Batch](#batch).*

- **One spec, many links.** One CSV row per link; stable file names; `out/links.csv` and a printable `out/index.html`.
- **Catches the quiet mistakes.** `Instagram` vs `instagram`, missing source, duplicate final URLs, off-list values.
- **Optional QR codes.** PNG or print-ready SVG, same names as the links.

[![CI](https://github.com/calasdan-sketch/utmkit/actions/workflows/ci.yml/badge.svg)](https://github.com/calasdan-sketch/utmkit/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/utmkit)](https://pypi.org/project/utmkit/)
![License](https://img.shields.io/badge/license-MIT-blue)
![Python](https://img.shields.io/badge/python-3.9%2B-blue)

## Quickstart

```bash
pip install utmkit            # links, slugs, validation
pip install 'utmkit[qr]'      # + QR code generation
utmkit --help                 # examples and exit codes
```

## One link

```bash
utmkit gen https://calasautomations.com/onfile \
  --source instagram --medium social --campaign launch26
# https://calasautomations.com/onfile?utm_source=instagram&utm_medium=social&utm_campaign=launch26

utmkit gen ... --qr launch26-ig.png    # QR for the same URL (needs [qr] extra)
utmkit gen ... --qr launch26-ig.svg    # vector SVG for print: needs only the qrcode package, no Pillow
```

## Batch

`spec.csv`:

```csv
url,source,medium,campaign,name
https://calasautomations.com/onfile,instagram,social,launch26,Spring Ad
https://calasautomations.com/quote,newsletter,email,launch26,Quote Nudge
```

```bash
utmkit batch spec.csv --out-dir out/ --qr --html
```

Produces `out/links.csv` (slug, final URL, QR filename), one QR code per row when enabled (PNG, or vector SVG with `--qr-format svg`), and `out/index.html` — a table of every link with clickable URLs and QR images.

## Validation

`utmkit validate spec.csv` flags the classics without building anything:

- **error** — missing `utm_source`, empty URL
- **warn** (`batch` only) — `duplicate_url`: two rows build the exact same final URL, so their clicks can't be told apart in analytics; the warning names both rows
- **warn** — uppercase values (analytics tools split `Instagram` from `instagram`), spaces in values, unusual `utm_medium` values, URLs without a scheme

`--fix` on `gen` and `batch` cleans the five UTM values before validation: lowercase, trim, and inner spaces to `-` (`" Instagram Ads "` becomes `instagram-ads`). Each change is reported as an `info` finding naming the old and new value. Without `--fix`, nothing is changed.

Warnings don't fail the build unless `--strict`. In `batch`, a row with an error is reported and skipped (no link built) and the run exits 1.

## Audit an existing link

```bash
utmkit parse "https://x.com/?utm_source=IG&utm_medium=social"
# url: https://x.com/
# utm_source: IG
# utm_medium: social
# WARN  not_lowercase: utm_source='IG' should be lowercase (analytics tools split cases)
# WARN  no_campaign: utm_campaign is missing
```

Splits a tagged URL someone else made into its base URL and UTM values, then runs the same checks as `validate` (plus `--rules` if given). `parse` also warns when `utm_campaign` is missing (`gen`/`batch` don't). Exit 1 on an error such as a missing `utm_source`; `--json` for automation.

## Naming rules (allow-list)

Lock the values your team may use, so nobody invents `Insta` next to `instagram`:

```json
{"source": ["instagram", "facebook"], "medium": ["social", "email", "cpc", "qr"], "campaign_pattern": "^[a-z0-9-]+$"}
```

```bash
utmkit validate spec.csv --rules rules.json      # also on gen and batch
```

All three keys are optional. A `source` or `medium` outside its list, or a `campaign` that doesn't match the regex, is an **error** (`not_allowed`): the row is skipped in `batch` and the run exits 1. When you give a `medium` list, it replaces the built-in "unusual medium" warning. A missing or malformed rules file (bad JSON, a list that isn't a list of strings, an invalid regex, an unknown key) exits 2 with a message. Use `--fix` together with `--rules` to lowercase values before they are checked.

## Limits up front

- utmkit builds links; it doesn't track clicks. Pair it with your analytics tool.
- It checks the five UTM values and your allow-list. It does not check that the destination page exists.
- QR PNG needs the `[qr]` extra (Pillow); SVG needs only the `qrcode` package.
- Without `--fix`, nothing is changed in your values.

## Design notes

- **Deterministic slugs**: the `name` column (else the final tagged URL) becomes the filename slug; collisions get `-2`, `-3` suffixes — same input, same output names, every run.
- **Existing params survive**: `?id=7&ref=nav` stays intact; stale values for the five standard keys (`utm_source`, `utm_medium`, `utm_campaign`, `utm_term`, `utm_content`) are replaced by the campaign (the campaign is the source of truth); other params such as `utm_id` are kept.
- **QR is optional**: the core has zero dependencies; `qrcode` is only imported when you pass `--qr` and installs via the `[qr]` extra. PNG needs Pillow (the extra pulls it in); SVG output uses qrcode's own SVG writer and works without Pillow. Custom backends can be injected through the Python API.
- **Static `index.html`**: host it, print it, or hand it to whoever is running the campaign — no JS, no build step.

## Python API

```python
from utmkit import Campaign, build_url, slugify

url = build_url(Campaign("https://ex.com", source="ig", medium="social", campaign="c1"))
assert slugify("Spring Sale — 20% OFF!") == "spring-sale-20-off"
```

## License

MIT. Use it, ship it, no warranty. Changes: [CHANGELOG.md](./CHANGELOG.md).

---

Made by Calas Automations (CAL-us). Need help? Call Cara 431-244-9026.
