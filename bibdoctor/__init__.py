"""bibdoctor — Zero-dependency BibTeX & DOI verifier, deduplicator, and repair CLI."""
from .parser import BibEntry, parse_bibtex, format_bibtex
from .checker import AuditIssue, AuditReport, audit_entries, normalize_doi, verify_doi_crossref

__version__ = "0.1.0"
__all__ = [
    "BibEntry",
    "parse_bibtex",
    "format_bibtex",
    "AuditIssue",
    "AuditReport",
    "audit_entries",
    "normalize_doi",
    "verify_doi_crossref",
]
