"""The Welcome page and the sign-in family fit a desktop window (docs/specs/auth-pages-desktop-layout.md).

Model-free and pixel-free: it checks the markup that the two-column layout hangs on, that nothing the page
offered has gone, and that the stylesheet keeps the single narrow column as the default with the desktop rules
behind an 860px breakpoint. How it looks is checked by eye (screenshots in the pull request notes).
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from tests.test_welcome_earlier_copy import (  # noqa: F401
    FOUND,
    _client,
    _offered,
    _release_folder,
    beta,
)

CSS = Path("anthill/web/static/style.css").read_text()


def _desktop_rules() -> str:
    """The body of the one ``@media (min-width: 860px)`` block that carries the auth-page rules."""
    start = CSS.index("@media (min-width: 860px) {\n  .auth-wrap")
    end = CSS.index("\n}\n", start)
    return CSS[start:end]


@pytest.mark.usefixtures("beta")
def test_the_welcome_page_has_a_left_column_and_a_form_column():
    page = _client().get("/setup").text
    assert '<div class="auth-box auth-box-split">' in page
    aside, main = page.index('class="auth-aside"'), page.index('class="auth-main"')
    assert aside < main  # reading and tab order: the story first, then the form
    assert aside < page.index("<h1>Welcome</h1>") < page.index("wiz-steps") < main
    form = page.index('<form method="post" action="/setup">')
    assert main < form
    for name in ("admin_email", "admin_name", "admin_password"):
        assert f'name="{name}"' in page[form:]
    assert 'id="setup-email"' in page and "autofocus" in page[form:]
    assert "Get started" in page and "Setting up for a team?" in page


@pytest.mark.usefixtures("beta")
def test_the_earlier_copy_box_and_the_bring_in_section_sit_in_the_left_column(tmp_path):
    folder = _release_folder(tmp_path)
    page = _client().get("/setup").text
    main = page.index('class="auth-main"')
    assert FOUND in page and _offered(page) == [str(folder)]
    assert page.index('id="earlier-copy"') < main  # left column, above the form
    assert (
        page.index('id="bring-in"') > main
    )  # the manual section follows the form in the markup ...
    assert page.index('class="auth-aside-extra"') < page.index(
        'id="bring-in"'
    )  # ... but is a left-column block


@pytest.mark.usefixtures("beta")
def test_a_paused_bring_in_puts_its_section_before_the_form_and_hides_the_box(tmp_path):
    folder = _release_folder(tmp_path, env=None)
    r = _client().post("/setup/bring-in", data={"folder": str(folder)}, follow_redirects=False)
    assert r.status_code == 200 and "has no saved keys" in r.text
    assert r.text.index('id="bring-in"') < r.text.index('class="auth-main"')
    assert 'id="earlier-copy"' not in r.text


def test_the_invitation_only_page_keeps_its_message_in_the_form_column():
    import anthill.web.app as app_mod

    page = app_mod.templates.get_template("setup.html").render(
        {"request": None, "signup_closed": True, "bring_in_available": True, "earlier_copies": []}
    )
    assert page.index("Sign-up is by invitation") > page.index('class="auth-main"')
    assert 'id="bring-in"' not in page and "<form" not in page


def test_the_stylesheet_keeps_one_narrow_column_by_default():
    # the base rules are the phone layout, exactly as before the desktop rules existed
    assert re.search(r"\.auth-box \{[^}]*padding: 40px;[^}]*max-width: 480px", CSS)
    assert ".auth-split {" not in CSS.split("@media (min-width: 860px) {\n  .auth-wrap")[0]
    assert not re.search(r"\n\.auth-(aside|main)\b", CSS)  # no column rule outside the breakpoint


def test_the_desktop_rules_sit_behind_the_860px_breakpoint():
    rules = _desktop_rules()
    assert (
        ".auth-box { max-width: 540px;" in rules
    )  # a comfortable centred card for sign in, forgot, reset ...
    assert ".auth-box.auth-box-split { max-width: 980px;" in rules
    assert "display: grid" in rules and "grid-template-columns" in rules
    assert ".auth-main {" in rules and ".auth-aside {" in rules


def test_every_other_page_in_the_family_still_uses_the_plain_card():
    # login, forgot, reset, invite, verify_sent and the message page keep one column: no split markup
    for name in ("login", "forgot", "reset", "invite", "verify_sent", "message"):
        html = Path(f"anthill/web/templates/{name}.html").read_text()
        assert '<div class="auth-box">' in html and "auth-split" not in html, name


def test_the_backdrop_follows_the_theme_tokens_not_fixed_colours():
    # light and dark (system or forced) both come from --accent and --bg, which the dark blocks redefine
    base = re.search(r"\n\.auth-wrap \{[^}]*\}", CSS).group(0)
    assert "#" not in base and "background: var(--bg)" in base
    wash = CSS[CSS.index("@supports (background: color-mix") :].split("\n}\n")[0]
    assert "var(--accent)" in wash and "var(--bg)" in wash and "#" not in wash
    assert "#EEF2EF" not in CSS and "#E3EAE6" not in CSS
    assert CSS.count("--bg:#141619") == 2  # the system-dark and the forced-dark token blocks
