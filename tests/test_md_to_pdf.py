"""Tests for scripts/md_to_pdf.py — Markdown to PDF converter."""
import subprocess
from pathlib import Path

import pypdf
import pytest

REPO_ROOT = Path(__file__).parent.parent
SCRIPT = REPO_ROOT / "scripts" / "md_to_pdf.py"
FIXTURES = REPO_ROOT / "tests" / "fixtures"


def run_script(md_path: Path) -> subprocess.CompletedProcess:
    """Run the script with the given .md path."""
    return subprocess.run(
        ["python", str(SCRIPT), str(md_path)],
        capture_output=True,
        text=True,
    )


def expected_pdf_path(md_path: Path) -> Path:
    return md_path.with_suffix(".pdf")


def test_minimal_cv_converts(tmp_path):
    src = tmp_path / "minimal_cv.md"
    src.write_text((FIXTURES / "minimal_cv.md").read_text())
    result = run_script(src)
    assert result.returncode == 0, f"stderr: {result.stderr}"
    pdf = expected_pdf_path(src)
    assert pdf.exists()
    assert pdf.stat().st_size > 500  # not empty


def test_full_cv_converts_and_is_parseable(tmp_path):
    src = tmp_path / "full_cv.md"
    src.write_text((FIXTURES / "full_cv.md").read_text())
    result = run_script(src)
    assert result.returncode == 0, f"stderr: {result.stderr}"
    pdf = expected_pdf_path(src)
    reader = pypdf.PdfReader(str(pdf))
    text = "\n".join(page.extract_text() for page in reader.pages)
    assert "Jane Doe" in text
    assert "Acme Corp" in text


def test_edge_cases_unicode(tmp_path):
    src = tmp_path / "edge_cases.md"
    src.write_text((FIXTURES / "edge_cases.md").read_text())
    result = run_script(src)
    assert result.returncode == 0, f"stderr: {result.stderr}"
    pdf = expected_pdf_path(src)
    reader = pypdf.PdfReader(str(pdf))
    text = "\n".join(page.extract_text() for page in reader.pages)
    assert "José" in text or "Jose" in text  # PDF text extraction sometimes drops diacritics


def test_output_filename_pattern(tmp_path):
    src = tmp_path / "weird.name.with.dots.md"
    src.write_text("# Hi")
    result = run_script(src)
    assert result.returncode == 0
    assert (tmp_path / "weird.name.with.dots.pdf").exists()


def test_missing_input_fails(tmp_path):
    missing = tmp_path / "does_not_exist.md"
    result = run_script(missing)
    assert result.returncode != 0
    assert result.stderr.strip() != ""


def test_empty_input_fails(tmp_path):
    src = tmp_path / "empty.md"
    src.write_text("")
    result = run_script(src)
    assert result.returncode != 0
    assert result.stderr.strip() != ""


def test_no_args_fails():
    result = subprocess.run(
        ["python", str(SCRIPT)], capture_output=True, text=True
    )
    assert result.returncode != 0
