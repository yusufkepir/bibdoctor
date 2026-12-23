"""Command-line interface for bibdoctor."""
from __future__ import annotations
import argparse
from pathlib import Path

from .parser import parse_bibtex, format_bibtex
from .checker import audit_entries


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="bibdoctor",
        description="bibdoctor — Zero-dependency BibTeX & CrossRef DOI verifier, deduplicator, and repair CLI",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_chk = sub.add_parser("check", help="Audit a .bib file for errors, duplicates, and broken DOIs")
    p_chk.add_argument("file", type=Path, help="Path to input .bib file")
    p_chk.add_argument("--verify-doi", action="store_true", help="Verify every DOI live against CrossRef API")
    p_chk.add_argument("--report", type=Path, default=None, help="Optional Markdown report output path")

    p_fix = sub.add_parser("fix", help="Clean/normalize a .bib file and export a repaired copy + report")
    p_fix.add_argument("file", type=Path, help="Path to input .bib file")
    p_fix.add_argument("--out", type=Path, required=True, help="Path to write cleaned .bib file")
    p_fix.add_argument("--verify-doi", action="store_true", help="Verify every DOI live against CrossRef API")
    p_fix.add_argument("--report", type=Path, default=None, help="Optional Markdown report output path")

    args = parser.parse_args(argv)
    text = args.file.read_text(encoding="utf-8-sig", errors="replace")
    entries = parse_bibtex(text)
    report, cleaned = audit_entries(entries, verify_online=args.verify_doi)

    md = report.to_markdown()
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(md, encoding="utf-8")

    if args.command == "fix":
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(format_bibtex(cleaned), encoding="utf-8")
        print(f"Cleaned {len(cleaned)} entries written to {args.out}")

    print(md)
    return 0 if report.error_count == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
