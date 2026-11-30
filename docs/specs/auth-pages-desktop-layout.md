# Spec: the Welcome page and the sign-in pages fit a desktop window

Status: implemented. Lane: `pillar:platform`. Builds on `docs/specs/first-launch-one-look.md` and
`docs/specs/welcome-finds-earlier-copy.md`.

## Problem

The first-run Welcome page and every page before the app (sign in, forgot password, choose a new password,
accept an invitation, confirm your email) were one narrow card (`.auth-box`, 480px wide), the shape of a phone
screen, floating in the middle of the 1200 x 820 desktop window. On the Welcome page the card also stacked the
brand, the headline, the four steps, the earlier-copy box, the account form, the notes and the bring-in section
in one column, so on an 820px high window the person had to scroll to reach the form.

## Requirements

1. At widths of 860px and up the Welcome page is one card, at most 980px wide, in two columns. The left column
   holds the brand, "Welcome", the subtitle, the four steps as a list, the "Bring in your account" link, the
   earlier-copy box (#380) and the bring-in section. The right column holds the account form (sign-up buttons,
   email, name, password, Get started) and the notes under it. The form starts level with the headline, so it is
   in view on an 820px high window.
2. Below 860px the Welcome page is the single narrow column it was, with the same fields and the same copy.
3. At 860px and up the other pages in the family stay a centred single-column card, a little wider (540px) with
   more room inside; below 860px they are unchanged.
4. Nothing else changes: form field names and ids, routes, button and notes text, labels, the `autofocus` on the
   email field, the #380 rules (the box above the form, hidden after a failed or paused bring-in, the line under
   the form). Reading and tab order are the left column, then the form.
5. CSS and template markup only: the layout classes are `auth-split`, `auth-aside`, `auth-aside-extra`,
   `auth-main` and the `auth-box-split` modifier; the desktop rules sit in one `@media (min-width: 860px)` block.
   The breakpoint is 860px because the desktop app's window is never narrower than 880px (`minWidth` in
   `src-tauri/tauri.conf.json`), so the Welcome page is two columns at every width the app can have.
6. The backdrop behind the card on every page before the app is a faint green wash built from the theme tokens
   (`--accent` over `--bg`), so it follows the light theme, the dark theme and the Appearance override: in dark
   mode the card sits on a dark backdrop, not a pale one. In light mode it stays about what it was.

## Acceptance

- The Welcome page, fresh and with an earlier copy found, shows two columns at 1200 x 820 and at 880 x 700 and at 860 x 700, with
  no horizontal scrolling and nothing clipped, and the form fully in view at 1200 x 820 on a fresh install.
- At 390 x 844 it is one column in the old order, with the earlier-copy box above the form.
- The sign-in page is a centred card of about 540px at 1200 x 820.
- In dark mode the backdrop behind the card on the Welcome and sign-in pages is dark.
- Tests (`tests/test_auth_pages_desktop_layout.py`) check the markup the layout hangs on, that the form, the
  earlier-copy box and the bring-in section are all still there in the right order, and that the stylesheet keeps
  the single column as the default with the desktop rules behind the 860px breakpoint. Pixels are checked by eye.
