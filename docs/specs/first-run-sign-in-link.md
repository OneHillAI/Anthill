# Spec: the first-run Welcome page always offers a login and a password reset

Status: implemented. Lane: `pillar:platform`. Supersedes requirement 4 of `docs/specs/welcome-finds-earlier-copy.md`
and the `/login` redirect in `docs/specs/first-run-bring-in-existing-data.md`.

## Problem

The maintainer's rule is that the get-started card always offers a login and a password reset. PR #380 removed
"Already have an account? Sign in" and "Forgot your password?" from the first-run Welcome page because `/login` and
`/forgot` redirected an install with no organisation straight back to `/setup`, a loop. Removing the links fixed the
loop but broke the rule; the right fix is for the links to lead somewhere that does not loop.

## Requirements

1. `/login` on an install with no organisation answers 200 with the usual brand block and card, a plain notice "There
   is no account on this Mac yet.", then a "Create your account" button to `/setup`. It has no password form and no
   single sign-on buttons, and says nothing about any account. Where the Welcome page would offer an earlier copy
   (`bring_in_available`: no organisation, not a shared server, a request from this machine) and one is found, a link
   "Bring in your earlier Anthill account" to `/setup#earlier-copy` follows the button. A signed-in visitor is still
   sent to `/`; an install with an organisation is unchanged.
2. `GET /forgot` on an install with no organisation shows the same notice, button and link and "There is nothing to
   reset yet.", with no email form (it cannot work), instead of redirecting. `POST /forgot` is unchanged: with no
   account every email gets the same page, and the reset rules (a link only for an active account, no account
   enumeration, the in-page link only for a solo install from the machine itself) are not touched.
3. The first-run Welcome page shows "Already have an account? Sign in" and "Forgot your password?" in the same place
   as on an install with an organisation. When an earlier copy is found, the line "Already have an account on this
   Mac? Bring it in" is shown as an extra line above them, not instead of them.

## Acceptance

- `tests/test_welcome_earlier_copy.py`, `tests/test_login_front_door.py` and `tests/test_first_run_bring_in.py` cover:
  `/login` on a first run is 200 with the notice and the Create link and no password input; with an earlier copy it
  also offers the bring-in link after the button, and does not where the Welcome page would not; the Welcome page
  shows both links with and without an earlier copy; `/login` and `/forgot` with an organisation are unchanged
  (form, redirect when signed in); `/forgot` on a first run has no form and every email gets the same answer.
- Whole suite, `ruff`, `mypy` and the diff-scoped complexity gate pass.
