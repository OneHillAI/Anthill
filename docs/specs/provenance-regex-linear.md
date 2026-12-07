# Spec: the page provenance tag is found in linear time

Status: implemented. Lane: `pillar:platform`. Issue: #398. Builds on `docs/specs/content-provenance.md`.

## Problem

`PROVENANCE_RE` (`anthill/lifecycle/version.py`) finds the trailing `<!-- anthill: model=... -->` tag of a page. Its
fields were `\S+`, which also matches the text `<!--anthill:model=`. On a body made of that text repeated, a search that
fails at one `<!--` runs on to the end of the whitespace-free run before it tries the next, so the time grows with the
square of the length: 0.1 s at 20,000 characters, 0.4 s at 40,000, 1.6 s at 80,000. The regex runs on page text a
person pasted or an upload produced, and CodeQL reports it as `py/polynomial-redos` (alerts on its uses in
`anthill/lifecycle/version.py` and `anthill/web/app.py`).

## Fix

1. The model, date, pipeline and source fields exclude `<` (`[^\s<]+`). A tag written by `tag_page` never holds one: model
   names and dates have none, and the source is percent-encoded. A failed attempt now stops at the next `<`, so the search
   is linear in the length of the page.
2. Nothing else changes: what `tag_page` writes, what `read_provenance` returns, the tags already on pages, and every
   use of the pattern in the web code.

## Acceptance

- A hostile body of about 200,000 characters is searched, substituted and read in under two seconds (the old pattern
  took minutes).
- A tag with every field (model, date, pipeline, quoted source) is still read back, and the existing provenance, short
  note, page edit and PDF ingest tests pass.
- Whole suite, `ruff`, `mypy` and the diff-scoped complexity gate pass. Whether the hosted CodeQL alerts clear is
  seen on the PR; it cannot be run locally.
