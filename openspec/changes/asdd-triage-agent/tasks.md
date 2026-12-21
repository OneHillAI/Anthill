# Tasks

- [x] Copy ASDD's `agents/triage.md` to `.github/asdd/agents/triage.md`.
- [x] `run-triage.sh`: fenced untrusted issue, allow-list from `.asdd.yml`, at most three labels,
  `needs-triage` fallback, dry run without a model.
- [x] `apply-triage.sh`: allow-list again, fixed notes only, dry run applies nothing.
- [x] `policy-check.sh` accepts `asdd/triage/v0.1` with its rate limit.
- [x] The two workflows: read-only analysis on `issues: opened` (people only), publish via `workflow_run`.
- [x] Tests: `tests/test_asdd_triage.py` (labels, fallback, fencing, welcome, publish, policy point, workflow guards).
- [x] Process page and `.asdd.yml` comment.
- [ ] Acceptance: the first issue a person opens after merge gets allow-listed labels and at most one fixed note.
