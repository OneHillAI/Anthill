# pypdf 7.4.2: take the 2026 security fixes for uploaded PDFs

Full spec: `docs/specs/pypdf-7-security-upgrade.md`.

## Why

Anthill reads PDFs that people upload with pypdf. pypdf 6 has CVE-2026-150312: a crafted character map in a PDF makes
pypdf use a very large amount of memory. It is fixed in pypdf 7.2.0. pypdf 7.4.2 also fixes six more pypdf security
advisories from 2026. Since 2026-12-28 the `Security audit` and the PR "Dependency vulnerability audit" checks fail on
every pull request because of this CVE, so no pull request can pass.

## What changes

- `pyproject.toml`: `pypdf>=7.4.2,<8` (was `>=6.8,<7`).
- `requirements.lock`: pypdf 7.4.2 with its two PyPI sha256 hashes.
- `anthill/multimodal/reader.py`: pypdf 7 refuses short filter names such as `/Fl` or `/A85` in a content stream. The
  PDF format allows those names only in inline images, but some old tools write them anyway (pypdf issue #4371, not yet
  fixed upstream). Such a PDF now gets a clear message that names the file and says to save it again as a PDF from
  another app, instead of "Could not safely inspect every image".
- `tests/test_pdf_short_filter_names.py`: the clear message, model-free.

## Impact

- People who upload PDFs are protected from the 2026 pypdf memory and parsing flaws.
- A rare PDF with short filter names that pypdf 6 read is now refused with the clear message, until pypdf ships its fix.
- `pyproject.toml` is a protected path and needs the code owner's review.
