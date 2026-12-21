# Windows full suite: stop the nightly run

Full spec: `docs/specs/windows-support.md` (section 4, Phase D).

## Why

Windows support is built but not implemented yet. The Windows full suite has run every night since 2026-10-14 and ends
red on `main` each time with the same list of tests that do not yet work on Windows. Nobody acts on it while Windows work
is paused, and a check that is always red trains everyone to ignore red runs on `main`. A self-running development setup
needs `main` to be green so that a red run means something.

## What changes

- `.github/workflows/windows-full-suite.yml`: remove the `schedule` trigger. The workflow still runs by hand
  (`workflow_dispatch`) and on a pull request that changes the workflow or its summary script.
- `tests/test_windows_full_suite_workflow.py`: the trigger guard now expects exactly `workflow_dispatch` and
  `pull_request`.
- `docs/specs/windows-support.md`: says the suite runs by hand only, why, and that the schedule comes back when Windows
  work resumes.

Also in this change, because without it no code PR can pass: `.github/workflows/pr-validation.yml` pins
`pip-licenses==5.5.5`. Its unpinned 6.0.x release (December 2026) crashes the license check with
`KeyError: 'license_file'` before checking anything.

## Impact

- No product change. No change to Windows CI (`windows-ci.yml`), which still runs on every pull request.
- One fewer Windows runner job a night.
- The Windows failing-test list is still available by starting the workflow by hand.
