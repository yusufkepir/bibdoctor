"""BibTeX auditing, deduplication, DOI normalization, and live CrossRef verification."""
from __future__ import annotations
from dataclasses import dataclass, field
from difflib import SequenceMatcher
import json
import re
import urllib.error
import urllib.parse
import urllib.request

from .parser import BibEntry

DOI_REGEX = re.compile(r"^10\.\d{4,9}/[-._;()/:A-Za-z0-9]+$")


@dataclass
class AuditIssue:
    severity: str   # "ERROR" | "WARNING" | "INFO"
    code: str
    key: str
    message: str


@dataclass
class AuditReport:
    total_entries: int
    issues: list[AuditIssue] = field(default_factory=list)
    verified_dois: int = 0
    failed_dois: int = 0

    @property
    def error_count(self) -> int:
        return sum(1 for x in self.issues if x.severity == "ERROR")

    @property
    def warning_count(self) -> int:
        return sum(1 for x in self.issues if x.severity == "WARNING")

    def to_markdown(self) -> str:
        lines = [
            "# bibdoctor Audit Report",
            "",
            f"- **Total entries scanned:** {self.total_entries}",
            f"- **Errors:** {self.error_count}",
            f"- **Warnings:** {self.warning_count}",
            f"- **DOIs verified via CrossRef:** {self.verified_dois} (failed: {self.failed_dois})",
            "",
            "## Findings",
            "",
        ]
        if not self.issues:
            lines.append("No issues found — your bibliography is clean!")
        else:
            lines.append("| Severity | Code | Citation Key | Message |")
            lines.append("| :--- | :--- | :--- | :--- |")
            for iss in self.issues:
                lines.append(f"| **{iss.severity}** | `{iss.code}` | `{iss.key}` | {iss.message} |")
        return "\n".join(lines) + "\n"


def normalize_doi(raw_doi: str) -> str:
    """Strip common URL prefixes and whitespace from a DOI string."""
    s = raw_doi.strip()
    s = re.sub(r"^https?://(dx\.)?doi\.org/", "", s, flags=re.IGNORECASE)
    s = re.sub(r"^doi:\s*", "", s, flags=re.IGNORECASE)
    return s.strip().rstrip(".")


def _clean_title(title: str) -> str:
    s = re.sub(r"[{}]", "", title.lower())
    s = re.sub(r"[^a-z0-9\s]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def verify_doi_crossref(doi: str, timeout: float = 8.0) -> tuple[bool, dict | str]:
    """Verify a DOI against the public CrossRef REST API."""
    clean = normalize_doi(doi)
    url = f"https://api.crossref.org/works/{urllib.parse.quote(clean, safe='')}"
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "bibdoctor/0.1.0 (https://github.com/yusufkepir/bibdoctor)"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return True, data.get("message", {})
    except urllib.error.HTTPError as exc:
        return False, f"HTTP {exc.code}"
    except Exception as exc:
        return False, str(exc)


def audit_entries(
    entries: list[BibEntry],
    verify_online: bool = False,
    doi_verifier=verify_doi_crossref,
) -> tuple[AuditReport, list[BibEntry]]:
    """Audit entries for structural errors, duplicates, malformed DOIs, and CrossRef mismatches.

    Returns ``(AuditReport, cleaned_entries)`` where ``cleaned_entries`` has normalized DOIs
    and exact duplicate keys removed.
    """
    report = AuditReport(total_entries=len(entries))
    seen_keys: set[str] = set()
    seen_titles: list[tuple[str, str]] = []
    cleaned: list[BibEntry] = []

    for entry in entries:
        # 1. Duplicate citation key check
        if entry.key in seen_keys:
            report.issues.append(
                AuditIssue("ERROR", "DUPLICATE_KEY", entry.key, f"Duplicate citation key '{entry.key}' (removed in cleaned output).")
            )
            continue
        seen_keys.add(entry.key)

        new_fields = dict(entry.fields)

        # 2. Required field completeness
        for req_field in ("author", "title", "year"):
            if not new_fields.get(req_field):
                report.issues.append(
                    AuditIssue("ERROR", "MISSING_FIELD", entry.key, f"Missing required field '{req_field}'.")
                )

        if entry.entry_type == "article" and not new_fields.get("journal"):
            report.issues.append(
                AuditIssue("WARNING", "MISSING_JOURNAL", entry.key, "Article entry is missing 'journal' field.")
            )

        # 3. Near-duplicate title detection
        title_clean = _clean_title(new_fields.get("title", ""))
        if title_clean:
            for prev_key, prev_title in seen_titles:
                sim = SequenceMatcher(None, title_clean, prev_title).ratio()
                if sim >= 0.90:
                    report.issues.append(
                        AuditIssue(
                            "WARNING",
                            "DUPLICATE_TITLE",
                            entry.key,
                            f"Title is {sim*100:.0f}% similar to '{prev_key}' — possible duplicate reference.",
                        )
                    )
                    break
            seen_titles.append((entry.key, title_clean))

        # 4. DOI syntax & normalization
        raw_doi = new_fields.get("doi", "")
        if not raw_doi:
            report.issues.append(
                AuditIssue("WARNING", "MISSING_DOI", entry.key, "No DOI present; online verification skipped.")
            )
        else:
            norm = normalize_doi(raw_doi)
            if norm != raw_doi:
                new_fields["doi"] = norm
                report.issues.append(
                    AuditIssue("INFO", "NORMALIZED_DOI", entry.key, f"Normalized DOI '{raw_doi}' -> '{norm}'.")
                )
            if not DOI_REGEX.match(norm):
                report.issues.append(
                    AuditIssue("ERROR", "INVALID_DOI_SYNTAX", entry.key, f"Malformed DOI syntax: '{norm}'.")
                )
            elif verify_online:
                ok, meta = doi_verifier(norm)
                if not ok:
                    report.failed_dois += 1
                    report.issues.append(
                        AuditIssue("ERROR", "BROKEN_DOI", entry.key, f"DOI '{norm}' could not be verified on CrossRef ({meta}).")
                    )
                else:
                    report.verified_dois += 1
                    cr_titles = meta.get("title") or []
                    if cr_titles and title_clean:
                        cr_clean = _clean_title(cr_titles[0])
                        sim = SequenceMatcher(None, title_clean, cr_clean).ratio()
                        if sim < 0.72:
                            report.issues.append(
                                AuditIssue(
                                    "ERROR",
                                    "TITLE_MISMATCH",
                                    entry.key,
                                    f"BibTeX title disagrees with CrossRef metadata for DOI '{norm}' (similarity {sim*100:.0f}%).",
                                )
                            )

        cleaned.append(BibEntry(entry_type=entry.entry_type, key=entry.key, fields=new_fields, line_number=entry.line_number))

    return report, cleaned
