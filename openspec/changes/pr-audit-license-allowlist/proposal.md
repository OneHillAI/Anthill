# The pull-request license audit blocks every PR that installs the dependencies, because it reports a package that is MIT as UNKNOWN

Lane: `pillar:platform`. Priority: high (it blocks the release-cut PR #393). Category: bug.
Full spec, added by the PR that builds this: `docs/specs/pr-audit-license-allowlist.md`. Issue #396.

## Why

The "SAST & license audit" check of PR validation fails, since 2026-12-02, on every PR that triggers its full install (any
PR that touches `pyproject.toml`: the release-cut PR #393, a Dependabot PR) with
`sigstore-models==0.0.6 has UNKNOWN license and ships no license file`. That package is MIT (Astral; its repo LICENSE says
"Copyright (c) 2025 Astral"). It is already reviewed and allowlisted in `.github/workflows/security-audit.yml` (issue
#489), but the PR-time audit in `pr-validation.yml` has no allowlist: it only tries to read the license text through
`pip-licenses --with-license-file`.

Likely cause, not proven: the workflow installs `pip-licenses` unpinned, and `pip-licenses` 6.0.0 was released on
2026-12-02 04:30 UTC, between the last green run of this job (2026-12-01 22:57 UTC) and the first failing one
(2026-12-02 08:35 UTC). Nothing else changed in between.

## What changes

- The "License compatibility" step of `pr-validation.yml` gets the same reviewed `ALLOWLIST` as `security-audit.yml`
  (`sigstore-models` -> MIT) and prints a notice for an allowlisted package instead of failing.
- Any other package that reports UNKNOWN with no readable license file still blocks.

## Decision (taken by saying "yes" to building the PR)

Allowlist only, the same resolution as #489. Pinning `pip-licenses` below 6 as well is a possible follow-up; it would
hide a tool change instead of making the audit independent of it, so it is not part of this change.

## Guardrails (do NOT touch)

- The compatible-license patterns, the NVIDIA/CUDA exclusion, and the recovery of a license from a shipped license file.
- `security-audit.yml` and every dependency pin.

## Impact

`.github/workflows/pr-validation.yml` (CI, a protected path), a spec, this folder. No user-facing change, so no changelog
fragment.
