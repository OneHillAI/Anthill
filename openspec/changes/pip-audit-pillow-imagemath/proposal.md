# Dependency audits: a documented exception for the unfixed Pillow ImageMath CVE

## Why

Since 2026-12-28 the dependency audit (`Dependency vulnerability audit` on every PR and the scheduled `Security
audit` on main) fails on CVE-2026-137940 in Pillow 13.0.0: `ImageMath` integer divide and modulo crash on
`INT32_MIN / -1`. No fixed Pillow exists yet. Anthill never calls `ImageMath` (it imports only `Image`,
`ImageDraw` and `ImageFont`), and no installed dependency does either, so the flaw is not reachable here. Every
open PR shows the audit and the merge reviewer red for a finding no PR can fix, which teaches everyone to ignore
both.

## What changes

- `.github/workflows/pr-validation.yml` and `.github/workflows/security-audit.yml`: `--ignore-vuln
  CVE-2026-137940`, with the written reason next to it (the process the workflows already document), and the
  instruction to remove it as soon as a fixed Pillow ships.
- `tests/test_pip_audit_exceptions.py`: both audits ignore exactly the same ids, and every ignored id has a reason
  in a comment.

## Impact

The audits go green again unless another vulnerability appears. The pypdf CVE is fixed separately (#409 / #410).
