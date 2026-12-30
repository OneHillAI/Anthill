# Tasks

- [x] Reproduce: the audit script of `main`, run on a `licenses.json` that holds `sigstore-models` as UNKNOWN with no
      license text, exits 1 with the CI message; the changed script exits 0.
- [x] Add the reviewed `ALLOWLIST` to the "License compatibility" step of `pr-validation.yml`.
- [x] Check that another UNKNOWN package still exits 1 (the gate keeps its teeth), and that the spelling `sigstore_models`
      is matched too.
- [x] `docs/specs/pr-audit-license-allowlist.md` and this `openspec/changes/` folder.
- [ ] Local gates (`gates.py`) pass; open the PR as the bot with `Fixes #N`, only after the maintainer says yes.
- [ ] After the merge, the release-cut PR #393 passes "SAST & license audit" on a re-run.
