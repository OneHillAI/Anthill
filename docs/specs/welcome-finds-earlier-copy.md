# Spec: the Welcome screen finds the earlier Anthill on this Mac

Status: implemented. Lane: `pillar:platform`. Builds on `docs/specs/first-run-bring-in-existing-data.md`.

## Problem

The release app ("Anthill") and the beta app ("Anthill Beta") keep their data in sibling folders
(`~/Library/Application Support/Anthill` and `~/Library/Application Support/Anthill Beta`; `desktop.data_dir` names
the folder from `ANTHILL_APP_NAME`). A person who opens the beta after using the release app finds a first-run
Welcome screen while the account is in the other folder.

- "Already have an account? Sign in" always shows on that screen and goes to `/login`, which sends an install with no
  organisation straight back to `/setup`. The click visibly does nothing.
- The existing "Bring in your account" section can bring the account over, but only if the person types the
  other folder's path. Nothing looks beside the current folder for the earlier copy.

## Requirements

1. `bring_in.find_earlier_copies()` looks only at the folders directly beside this install's data home that are named
   `Anthill` or `Anthill Beta` (case-sensitive), never the data home itself. Each must be a real folder (not a link)
   with a regular `anthill.db` (not a link) that the bring-in's own read-only open and `_check_is_anthill` accept,
   so it has the account tables and at least one user. It writes nothing, copes with a `-wal` file, and never
   raises: any error means "not found". It returns a label (the folder name) and the folder, nothing from inside the
   database.
2. It is used only where the bring-in section is already offered: no organisation yet, a server that is not shared, a
   request from this machine. Otherwise the list is empty.
3. When a copy is found, the first-run page shows a box above the account form: "We found an earlier Anthill on this
   Mac (<label>) with an account. Bring it in to keep your account, wiki and files", with a button that posts the
   existing `POST /setup/bring-in` form with that folder filled in. There is no new route and the folder is never
   taken from a new place: the route's own guards (same origin, local request, empty install, `_locate`, `_guard`,
   `_inside`) apply as before, and the key-confirmation step is unchanged. The manual folder field stays below.
4. (Changed by `docs/specs/first-run-sign-in-link.md`: the first-run page keeps "Sign in" and "Forgot your password?",
   and `/login` still redirects on a first run, now with a notice flag.) When a copy is found, an extra line "Already have an account on
   this Mac? Bring it in" links to the box. An install that has an organisation keeps "Already have an account? Sign
   in" and "Forgot your password?", including the invitation-only page.
5. After a failed or paused bring-in (a reason, or the "no saved keys" question) the reason and the folder form come
   first on the page and the box is hidden, so there is one clear next step.
6. A copy that keeps its key in a plain `secrets.env` (the release app) comes into an install that keeps its key in
   the key store (`key-location.json` and a Keychain item) with the account and stored credentials readable, and a
   failure puts the old marker back and removes the new item.

## Acceptance

- Tests in `tests/test_welcome_earlier_copy.py` (model-free, temporary folders, the in-memory Keychain) cover: the beta
  finds the release folder and the reverse; the current home, empty, unreadable, non-Anthill, no-user and linked
  databases and other folder names are ignored; finding changes nothing; the page shows the box and the prefilled
  button, and Sign in and Forgot your password links; installs with an organisation keep Sign in and `/login`; the offered folders are
  only known-named siblings; a tampered folder still meets every guard; release folder into a key-store beta works and
  rolls back.
- Whole suite, `ruff`, `mypy` and the diff-scoped complexity gate pass.
