# ASDD merge reviewer: one advisory merge verdict per PR

Spec: the agent's fixed prompt and contract are `.github/asdd/agents/review-merge.md`, copied unchanged from
OneHillAI/ASDD (`agents/review-merge.md`). The process page `docs/asdd-anthill-process.md` lists it.

## Why

Before a merge, the maintainer reads CI, intake, the review status and the changed paths one by one. ASDD
specifies a merge reviewer that does this check on a model different from the builder and the tester and
returns one verdict, but nothing ran it. It is the second of the three ASDD agents the founder asked to
install (triage done in #404, then merge reviewer, then impact reviewer).

## What changes

- `.github/workflows/asdd-merge-review.yml`: after `CI`, `ASDD intake` or `ASDD review (publish)` finishes on a
  pull request. The evidence job (read-only token, the model key only) collects the changed paths, check
  results and statuses, and `merge-review.py` returns `block`, `human-approve` or `autonomous-approve`. The
  publish job (the only write scope) authorises each action through `policy-check.sh`, sets the
  `asdd/merge-review` status and keeps one comment of its own current.
- `.github/asdd/merge-review.py`: the deterministic floor decides first (missing or failed required check,
  security block, review not live -> block; checks still running -> waiting; protected path ->
  human-approve; earned-automerge and every path in `auto_merge_class` -> autonomous). The model reads the
  same evidence as fenced data and may only make the verdict stricter.
- `.github/asdd/post-merge-review.sh`, and in `.asdd.yml`: `merge_required_checks` (mirrors the main
  ruleset) and `auto_merge_class: []`.

## Guardrails

Advisory: `merge_posture` stays `advisory`, so `autonomous-approve` cannot happen; protected paths are always
human-approve (STANDARD 2.2, 5.2). It never reads or runs PR code, never merges, approves or labels.
Untrusted evidence is data (3.1), write scope only in the publish job (3.4), actions through the policy
decision point (3.5). The status is not a required check.
