# Spec: uploaded PDFs are read with pypdf 7.4.2

Status: implemented. Lane: `pillar:privacy`. Issue: #409. OpenSpec change: `openspec/changes/pypdf-7-security-upgrade/`.

## Problem

Anthill reads uploaded PDFs with pypdf (`anthill/multimodal/reader.py`). pypdf 6 has CVE-2026-150312: a crafted
character map makes pypdf use a very large amount of memory. It is fixed in pypdf 7.2.0; pypdf 7.4.2 also fixes six more
pypdf security advisories from 2026. Since 2026-12-28 the `Security audit` and the PR "Dependency vulnerability audit"
checks fail on every pull request because of this CVE.

## Change

1. `pyproject.toml` requires `pypdf>=7.4.2,<8`; `requirements.lock` pins 7.4.2 with its two PyPI sha256 hashes.
2. pypdf 7 refuses short filter names such as `/Fl` or `/A85` in a content stream with a `DeprecationError`. The PDF
   format allows those names only in inline images, but some old tools write them anyway (pypdf issue #4371, not fixed
   upstream yet). `_raise_if_outdated_filter_names` looks for that error in the cause chain, both when `PdfReader` opens
   the file and when a page is inspected, and turns it into: "<file> uses an outdated PDF format (short filter names
   such as /Fl) that Anthill cannot read safely. Save it again as a PDF from another app and upload that copy." Before,
   the person saw "Could not safely inspect every image".
3. Accepted trade-off: such a PDF, which pypdf 6 read, is refused with that message until pypdf ships its fix. No other
   reading behaviour changes; the private pypdf names `reader.py` imports still exist in 7.4.2.

## Verification

- `tests/test_pdf_short_filter_names.py` (model-free): a PDF with `/Filter /Fl` gets the new message naming the file on
  pypdf 7 (skipped on pypdf 6, which still reads it); the message follows the error chain; other errors are left alone.
- The whole suite passes with pypdf 7.4.2, including the PDF ingest, routing and benchmark tests.
- `Security audit` and "Dependency vulnerability audit" pass on the pull request.
