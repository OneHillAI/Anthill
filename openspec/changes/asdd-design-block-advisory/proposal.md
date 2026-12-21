# ASDD review: the adversarial pass's own `block` stays a design objection

Spec: `docs/specs/asdd-design-concerns-advisory.md`, amended in section 6.

## Why

The `asdd/review` status went red on #364 and #400 although the code, security and spec lenses were all ok.
The only objection came from the adversarial quality pass ("a careful maintainer would block this because
..."), filed as a `block` finding, which the quality lens prompt allows for "a net-negative change". The
design-only rule excluded a `block` in any lens, so the rule meant to keep design objections advisory never
applied, and a PR with no defect showed red.

## What changes

- `.github/asdd/set-status.sh`: a `block` finding from the `quality` lens no longer stops a review from being
  design-only. A `block` in the code, security or spec lens, a security `block`, a `warn` outside the quality
  lens, and every other failure case keep their failure.
- `tests/test_asdd_honest_status.py`: a new case for a quality-only `block` (fails on the old script, passes
  now); the block case is pinned for code and spec.
- The spec's R1 and acceptance criteria, with an amendment section.

## Impact

Fewer red `asdd/review` statuses on PRs without a defect. The objection is still posted in full and named in the
status description. Security warnings still fail the status (as on #404).
