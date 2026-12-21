# Tasks

- [x] Remove the `schedule` trigger from `.github/workflows/windows-full-suite.yml`; keep `workflow_dispatch` and the
  path-filtered `pull_request` trigger.
- [x] Update the workflow guard test to expect exactly `workflow_dispatch` and `pull_request`.
- [x] Update `docs/specs/windows-support.md` (status line and section 4).
- [x] Changelog fragment.
- [ ] Acceptance: no "Windows full suite" run is scheduled on `main` after merge; a run by hand still starts and writes
  its job summary.
