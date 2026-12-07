# Spec: the first-run Welcome screen says each thing once

Status: implemented. Lane: `pillar:platform`. Issue: #387. Replaces requirement 4 of
`docs/specs/welcome-finds-earlier-copy.md` (the extra bring-in line); keeps `docs/specs/first-run-sign-in-link.md`;
changes the left-column layout of
`docs/specs/auth-pages-desktop-layout.md`.

## Problem

On a first run with an earlier copy found, the Welcome screen offers to bring the account in four times: a link
under the steps, the "We found an earlier Anthill" card, a long folder form, and "Already have an account on this
Mac? Bring it in" under the form. Under "Get started" three lines follow: the team pointer, that bring-in line,
and "Already have an account? Sign in . Forgot your password?". The bring-in line repeats the card.

## Requirements

1. With an earlier copy found, the left column shows one card: "We found your Anthill account on this Mac
   (<label>)." with one button, "Bring it in", that posts the existing `POST /setup/bring-in` with that folder.
   Under it a folded "Choose another folder" holds the folder form.
2. With none found, the left column shows one folded line, "Already used Anthill on this Mac? Bring in your account",
   that opens the same folder form. No second link, heading or explanation of the same thing.
3. After a failed or paused bring-in the reason and the folder form are shown open, as before, and the card is
   hidden.
4. Under "Get started" a first run keeps the team pointer of `docs/specs/first-run-org-pointer.md` and the line
   "Already have an account? Sign in . Forgot your password?" of `docs/specs/first-run-sign-in-link.md`, both
   unchanged. The line "Already have an account on this Mac? Bring it in" is removed: the card is the one way.
5. `/login` and `/forgot` still redirect an install with no organisation to `/setup?reason=no_account`, and the
   notice there is unchanged. No route, field name or id changes; the `auth-aside-extra` block is removed.

## Acceptance

- `tests/test_welcome_earlier_copy.py`, `tests/test_auth_pages_desktop_layout.py` and `tests/test_login_front_door.py`
  cover: one "Bring it in" and no second bring-in line on a first run with a copy found; one folded link with none
  found; the sign in and forgot password links and the team pointer on a first run; an install with an organisation
  keeps its sign in line.
- Looked at on a running copy at 1200 x 820 in light and dark theme.
- Whole suite, `ruff`, `mypy` and the diff-scoped complexity gate pass.
