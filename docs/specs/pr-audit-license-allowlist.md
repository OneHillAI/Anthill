# Spec: the pull-request license audit knows the packages whose license is reviewed

Status: implemented. Lane: `pillar:platform`. Issue: #396. Same allowlist as #489 (`security-audit.yml`).

## Problem

The "SAST & license audit" check of PR validation fails on every PR that triggers its full install. Since 2026-12-02 it
ends with `::error::sigstore-models==0.0.6 has UNKNOWN license and ships no license file`. It failed on the release-cut PR
#393 (twice, on two different commits) and on a Dependabot PR, so no such PR can be merged.

`sigstore-models` is MIT (repo LICENSE, "Copyright (c) 2025 Astral"; pulled in by `sigstore` for model-catalog
verification). The package metadata names no license, so `pip-licenses` reports UNKNOWN. `security-audit.yml` already
carries a reviewed allowlist for it (#489); the PR-time audit has none, and relies on reading the license text with
`--with-license-file`. The workflow installs `pip-licenses` unpinned and 6.0.0 came out on 2026-12-02 04:30 UTC, between
the last green run (2026-12-01 22:57 UTC) and the first red one (2026-12-02 08:35 UTC). That is the likely cause. It was
not proven; the fix does not depend on it.

## Reproduction

The audit script is taken from the "License compatibility" step and run on a `licenses.json` with the same row `pip-licenses`
produced in CI. On `main` it exits 1 with the CI message. With this change it exits 0 and prints the notice. A second
package with an UNKNOWN license and no license text still exits 1, with its own name in the message. The spelling
`sigstore_models` is matched like `sigstore-models`.

## Requirements

1. The step SHALL carry an `ALLOWLIST` of normalized package name -> reviewed license, with the one entry that
   `security-audit.yml` has for a PR-time dependency: `sigstore-models` -> MIT.
2. A package on the list that reports UNKNOWN SHALL produce a `::notice::` naming the license it is allowlisted as, and SHALL
   NOT fail the step.
3. A package NOT on the list that reports UNKNOWN, and whose license text cannot be read, SHALL still fail the step.
4. A name SHALL be normalized (lower case, `_` to `-`) before it is looked up.
5. The compatible-license patterns, the NVIDIA/CUDA exclusion and the recovery of a license from a shipped license file
   SHALL NOT change.
6. `security-audit.yml` and every dependency pin SHALL NOT change.

## What this does and does not do

- It makes the two audits agree about `sigstore-models`. A new dependency with a missing license still needs a person to
  look it up and add it, as before.
- It does not pin `pip-licenses`. Pinning would hide a tool change instead of making the audit independent of it; it is a
  possible follow-up.

## Acceptance

- The audit script of the changed workflow exits 0 on the CI row for `sigstore-models` and prints the notice.
- It exits 1 for any other package with UNKNOWN and no license text.
- The workflow file is valid YAML and the repository gates pass.
- After the merge, the release-cut PR #393 passes "SAST & license audit" on a re-run.
