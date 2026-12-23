"""Automated tests for bibdoctor parser, auditor, CrossRef mismatch detection, and CLI."""
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from bibdoctor import parse_bibtex, format_bibtex, audit_entries, normalize_doi
from bibdoctor.cli import main as cli_main


def test_normalize_doi():
    assert normalize_doi("https://doi.org/10.1021/ac60214a047.") == "10.1021/ac60214a047"
    assert normalize_doi("doi: 10.1037/0003-066X.54.7.493") == "10.1037/0003-066X.54.7.493"


def test_parse_and_offline_audit():
    raw = (ROOT / "examples" / "sample_references.bib").read_text(encoding="utf-8")
    entries = parse_bibtex(raw)
    assert len(entries) == 4

    report, cleaned = audit_entries(entries, verify_online=False)
    codes = {i.code for i in report.issues}
    assert "DUPLICATE_KEY" in codes
    assert "NORMALIZED_DOI" in codes
    assert "MISSING_FIELD" in codes
    assert "INVALID_DOI_SYNTAX" in codes
    assert len(cleaned) == 3  # exact duplicate removed
    assert cleaned[0].get("doi") == "10.1021/ac60214a047"

    # Round-trip formatting check
    formatted = format_bibtex(cleaned)
    reparsed = parse_bibtex(formatted)
    assert len(reparsed) == 3


def test_online_verifier_mock_and_mismatch():
    sample = """
    @article{valid2020,
      author = {Smith, A.},
      title = {Real Paper Title},
      journal = {Nature},
      year = {2020},
      doi = {10.1000/real}
    }
    @article{hallucinated2024,
      author = {Fake, B.},
      title = {Completely Unrelated Fabricated Title},
      journal = {Science},
      year = {2024},
      doi = {10.1000/mismatch}
    }
    @article{broken2024,
      author = {Lost, C.},
      title = {Missing DOI Paper},
      journal = {Cell},
      year = {2024},
      doi = {10.1000/404}
    }
    """

    def fake_crossref(doi: str):
        if doi == "10.1000/real":
            return True, {"title": ["Real Paper Title"]}
        if doi == "10.1000/mismatch":
            return True, {"title": ["Actual Polymer Composites Study"]}
        return False, "HTTP 404"

    entries = parse_bibtex(sample)
    report, _ = audit_entries(entries, verify_online=True, doi_verifier=fake_crossref)
    codes = {i.code for i in report.issues}
    assert report.verified_dois == 2
    assert report.failed_dois == 1
    assert "TITLE_MISMATCH" in codes
    assert "BROKEN_DOI" in codes


def test_cli_fix_and_report():
    with tempfile.TemporaryDirectory() as tmp:
        out_bib = Path(tmp) / "cleaned.bib"
        out_md = Path(tmp) / "report.md"
        # Sample file has intentional errors so exit code is 1
        rc = cli_main([
            "fix",
            str(ROOT / "examples" / "sample_references.bib"),
            "--out", str(out_bib),
            "--report", str(out_md),
        ])
        assert rc == 1
        assert out_bib.exists()
        assert out_md.exists()
        assert "bibdoctor Audit Report" in out_md.read_text(encoding="utf-8")


if __name__ == "__main__":
    test_normalize_doi()
    test_parse_and_offline_audit()
    test_online_verifier_mock_and_mismatch()
    test_cli_fix_and_report()
    print("ALL BIBDOCTOR TESTS PASSED")
