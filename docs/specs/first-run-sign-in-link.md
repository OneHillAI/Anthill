# Spec: the first-run Welcome page always offers a login and a password reset

Status: implemented. Lane: `pillar:platform`. Supersedes requirement 4 of `docs/specs/welcome-finds-earlier-copy.md`.

## Problem

The maintainer's rule is that the get-started card always offers a login and a password reset. PR #380 removed
"Already have an account? Sign in" and "Forgot your password?" from the first-run Welcome page because `/login` and
`/forgot` redirect an install with no organisation to `/setup`, so the click seemed to do nothing. Removing the links
fixed the loop but broke the rule; the right fix is for the links to stay and for the page they lead to to say why
the person is there.

## Requirements

1. The first-run Welcome page shows "Already have an account? Sign in" and "Forgot your password?" in the same place as
   on an install with an organisation. When an earlier copy is found, the line "Already have an account on this Mac?
   Bring it in" is an extra line above them, not instead of them.
2. `GET /login` and `GET /forgot` on an install with no organisation still redirect (302), now to
   `/setup?reason=no_account`. Installs with an organisation, the signed-in redirect to `/`, and `POST /forgot` (the
   same answer for every email, the #199 reset rules) are unchanged. No new page, template or helper.
3. `GET /setup` honours `reason` only when its value is exactly `no_account` and the install has no organisation. Any
   other value, or the flag on an install with an organisation, shows nothing, and no query value is ever written into
   the page. Other query handling on `/setup` is untouched.
4. With the flag, the left column shows a plain notice above the earlier-copy box: "There is no account on this Mac
   yet. Create one on this page", and, only when an earlier copy is found and offered (the same condition as the box), "or
   bring in your earlier Anthill account" linking to `#earlier-copy`. It is text and a link, with no new form.

## Acceptance

- `tests/test_welcome_earlier_copy.py`, `tests/test_login_front_door.py` and `tests/test_first_run_bring_in.py` cover:
  `/login` and `/forgot` on a first run redirect to `/setup?reason=no_account`; the flag shows the notice, with the
  bring-in wording only when a copy is found and where the Welcome page would offer it; without the flag, with another
  value, or on an install with an organisation there is no notice; a hostile value is not echoed; the Welcome page
  shows both links with and without an earlier copy; `/login` and `/forgot` with an organisation are unchanged;
  `POST /forgot` on a first run answers every email the same.
- Whole suite, `ruff`, `mypy` and the diff-scoped complexity gate pass.
