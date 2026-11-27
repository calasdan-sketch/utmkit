"""Batch processing: campaign spec CSV -> tracked links, slugs, optional QR + HTML."""

from __future__ import annotations

import csv
import html
import os
from dataclasses import dataclass, field
from typing import List, Optional

from .core import Campaign, Finding, build_url, normalize, slugify, unique_slug, validate_campaign
from .qr import Backend, QrUnavailable, get_backend

COLUMNS = ("url", "source", "medium", "campaign", "term", "content", "name")


def load_campaigns(path: str) -> List[tuple]:
    """Read the spec CSV; returns [(row_number, Campaign)]."""
    out = []
    with open(path, newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        if not reader.fieldnames or "url" not in {f.strip().lower() for f in reader.fieldnames}:
            raise ValueError("spec CSV needs a 'url' column")
        for i, row in enumerate(reader, start=2):
            norm = {(k or "").strip().lower(): (v or "").strip() for k, v in row.items()}
            out.append(
                (
                    i,
                    Campaign(
                        url=norm.get("url", ""),
                        source=norm.get("source", ""),
                        medium=norm.get("medium", ""),
                        campaign=norm.get("campaign", ""),
                        term=norm.get("term", ""),
                        content=norm.get("content", ""),
                        name=norm.get("name", ""),
                    ),
                )
            )
    return out


@dataclass
class BatchResult:
    rows: List[dict] = field(default_factory=list)
    findings: List[Finding] = field(default_factory=list)
    qr_written: List[str] = field(default_factory=list)


def run_batch(
    campaigns: List[tuple],
    out_dir: str,
    qr: bool = False,
    html_index: bool = False,
    qr_backend: Optional[Backend] = None,
    fix: bool = False,
    rules: Optional[dict] = None,
    qr_format: str = "png",
) -> BatchResult:
    result = BatchResult()
    os.makedirs(out_dir, exist_ok=True)
    backend = None
    if qr:
        try:
            backend = get_backend(qr_backend)
        except QrUnavailable as e:
            result.findings.append(Finding("warn", "qr_unavailable", "", str(e)))
    taken: List[str] = []
    seen: dict = {}  # final_url -> first row number
    for row_no, campaign in campaigns:
        where = f"row {row_no}"
        if fix:
            campaign, fixed = normalize(campaign, where=where)
            result.findings.extend(fixed)
        row_findings = validate_campaign(campaign, where=where, rules=rules)
        result.findings.extend(row_findings)
        if any(f.severity == "error" for f in row_findings):
            continue  # reported above; don't build a broken link (or crash on no url)
        url = build_url(campaign)
        if url in seen:  # same tracked link twice: clicks can't be told apart
            result.findings.append(
                Finding("warn", "duplicate_url", where, f"same final URL as row {seen[url]}: {url}")
            )
        else:
            seen[url] = row_no
        base = slugify(campaign.name or url)
        slug = unique_slug(base, taken)
        taken.append(slug)
        entry = {"slug": slug, "url": campaign.url, "final_url": url, "qr": ""}
        if backend is not None:
            qr_path = os.path.join(out_dir, f"{slug}.{qr_format}")
            try:
                backend(url, qr_path)
                entry["qr"] = os.path.basename(qr_path)
                result.qr_written.append(qr_path)
            except Exception as e:  # backend failure shouldn't kill the batch
                result.findings.append(Finding("warn", "qr_failed", where, str(e)))
        result.rows.append(entry)
    if html_index:
        write_html_index(result, os.path.join(out_dir, "index.html"))
    return result


def _csv_safe(value: str) -> str:
    """Stop spreadsheets from running a cell that starts like a formula."""
    return "'" + value if value[:1] in ("=", "+", "-", "@") or value[:1].isspace() else value


def write_csv(result: BatchResult, path: str) -> None:
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=["slug", "final_url", "qr"])
        writer.writeheader()
        for row in result.rows:
            writer.writerow({k: _csv_safe(row[k]) for k in ("slug", "final_url", "qr")})


def write_html_index(result: BatchResult, path: str) -> None:
    lines = [
        "<!doctype html><meta charset='utf-8'><title>Campaign links</title>",
        "<table border='1' cellpadding='6'><tr><th>slug</th><th>link</th><th>QR</th></tr>",
    ]
    for row in result.rows:
        qr_cell = f"<img src='{html.escape(row['qr'])}' width='120' alt='QR'>" if row["qr"] else ""
        link = html.escape(row["final_url"])
        if row["final_url"].lower().startswith(("http://", "https://")):  # no javascript: hrefs
            link = f"<a href='{link}'>{link}</a>"
        lines.append(
            f"<tr><td>{html.escape(row['slug'])}</td><td>{link}</td><td>{qr_cell}</td></tr>"
        )
    lines.append("</table>")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
