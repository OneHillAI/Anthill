"""First run: the Welcome page finds the earlier Anthill app folder beside this one and offers to bring it in.

The release app ("Anthill") and the beta app ("Anthill Beta") keep their data in sibling folders, so the beta
opens on a Welcome screen while the account lives in the release folder. Spec:
docs/specs/welcome-finds-earlier-copy.md. Model-free; every folder is a temporary one and the Keychain is the
in-memory FakeBackend. Nothing here reads the real home.
"""

from __future__ import annotations

import base64
import re
import shutil
import sqlite3
from pathlib import Path

import pytest
from platformdirs import user_data_dir

import anthill.web.app as app_mod
from anthill import keystore
from anthill.web import bring_in, crypto
from anthill.web.db import Organization, OrgSettings, User
from tests.test_first_run_bring_in import (  # noqa: F401
    EMAIL,
    GOOD_ENV,
    OLD_JWT,
    OLD_KEY,
    PASSWORD,
    STORED_SECRET,
    _bring,
    _client,
    _login,
    _old_project,
    _snapshot,
    dispose_install,
    install_home,
)

FOUND = "We found your Anthill account on this Mac"
NO_ACCOUNT = "There is no account on this Mac yet."  # the notice the Welcome page shows when sent from /login
FLAG = "/setup?reason=no_account"


@pytest.fixture
def beta(tmp_path, monkeypatch) -> Path:
    """This install is the beta app: a fresh data folder named "Anthill Beta" with no account."""
    yield install_home(tmp_path, monkeypatch, "Anthill Beta")
    dispose_install()


def _release_folder(tmp_path: Path, *, env: str | None = GOOD_ENV, name: str = "Anthill") -> Path:
    """The release app's data folder beside the beta's: a flat home with the database, wikis, files and a
    plain secrets.env (no key store), built through the app's models."""
    project = _old_project(tmp_path / "scratch", env=None)
    folder = tmp_path / "App Support" / name
    folder.mkdir(parents=True)
    for item in (project / "data").iterdir():
        shutil.move(str(item), folder / item.name)
    shutil.move(str(project / "workspace"), folder / "workspace")
    if env is not None:
        (folder / "secrets.env").write_text(env)
    return folder


def _sqlite_folder(parent: Path, name: str, *, users: bool = True, tables: bool = True) -> Path:
    folder = parent / name
    folder.mkdir(parents=True)
    with sqlite3.connect(folder / "anthill.db") as con:
        if tables:
            con.execute("CREATE TABLE organizations (id INTEGER PRIMARY KEY)")
            con.execute("CREATE TABLE users (id INTEGER PRIMARY KEY)")
            if users:
                con.execute("INSERT INTO users DEFAULT VALUES")
        else:
            con.execute("CREATE TABLE notes (id INTEGER PRIMARY KEY)")
    return folder


def _offered(html: str) -> list[str]:
    """The folders the page would post from its one-click buttons."""
    return re.findall(r'<input type="hidden" name="folder" value="([^"]*)"', html)


# -- finding the earlier copy ----------------------------------------------------------


def test_the_beta_finds_the_release_folder_beside_it(beta, tmp_path):
    folder = _release_folder(tmp_path)
    assert bring_in.find_earlier_copies() == [bring_in.EarlierCopy("Anthill", str(folder))]


def test_the_release_app_finds_a_beta_folder_beside_it(tmp_path, monkeypatch):
    install_home(tmp_path, monkeypatch, "Anthill")
    try:
        folder = _release_folder(tmp_path, name="Anthill Beta")
        assert bring_in.find_earlier_copies() == [bring_in.EarlierCopy("Anthill Beta", str(folder))]
    finally:
        dispose_install()


def test_both_names_are_the_ones_the_desktop_app_uses_for_its_data_folder():
    # anthill/desktop.py data_dir(): platformdirs.user_data_dir(ANTHILL_APP_NAME or "Anthill", appauthor=False)
    names = {Path(user_data_dir(n, appauthor=False)).name for n in ("Anthill", "Anthill Beta")}
    assert names == set(bring_in.APP_FOLDER_NAMES)


def test_the_current_folder_is_never_offered_even_when_it_holds_an_account(beta, tmp_path):
    s = app_mod._SessionFactory()
    org = Organization(name="Mine", slug="mine")
    s.add(org)
    s.flush()
    s.add(User(org_id=org.id, email="a@b.c", hashed_password="x", role="admin", active=True))
    s.commit()
    s.close()
    assert bring_in.find_earlier_copies() == []


@pytest.mark.parametrize(
    "build",
    [
        pytest.param(lambda p: (p / "Anthill").mkdir(), id="folder-without-a-database"),
        pytest.param(
            lambda p: ((p / "Anthill").mkdir(), (p / "Anthill" / "anthill.db").write_bytes(b"")),
            id="empty-database-file",
        ),
        pytest.param(
            lambda p: (
                (p / "Anthill").mkdir(),
                (p / "Anthill" / "anthill.db").write_bytes(b"not a database " * 50),
            ),
            id="unreadable-database",
        ),
        pytest.param(
            lambda p: _sqlite_folder(p, "Anthill", tables=False), id="not-an-anthill-database"
        ),
        pytest.param(lambda p: _sqlite_folder(p, "Anthill", users=False), id="no-user-yet"),
        pytest.param(
            lambda p: ((p / "Anthill").mkdir(), (p / "Anthill" / "anthill.db").mkdir()),
            id="database-is-a-folder",
        ),
        pytest.param(lambda p: _sqlite_folder(p, "Anthill Old"), id="other-name"),
        pytest.param(lambda p: _sqlite_folder(p, "Anthill Beta Backup"), id="other-name-2"),
        pytest.param(lambda p: _sqlite_folder(p, "anthill-copy"), id="other-name-3"),
    ],
)
def test_a_folder_that_is_not_an_earlier_copy_with_an_account_is_ignored(beta, tmp_path, build):
    build(tmp_path / "App Support")
    assert bring_in.find_earlier_copies() == []
    page = _client().get("/setup").text
    assert FOUND not in page and _offered(page) == [] and "#earlier-copy" not in page
    assert "earlier Anthill account" not in _client().get(FLAG).text  # nor does the notice


def test_a_database_that_is_a_link_is_ignored(beta, tmp_path):
    outside = _sqlite_folder(tmp_path, "elsewhere")
    folder = tmp_path / "App Support" / "Anthill"
    folder.mkdir()
    (folder / "anthill.db").symlink_to(outside / "anthill.db")
    assert bring_in.find_earlier_copies() == []


def test_a_folder_that_is_a_link_is_ignored(beta, tmp_path):
    outside = _sqlite_folder(tmp_path, "elsewhere")
    (tmp_path / "App Support" / "Anthill").symlink_to(outside, target_is_directory=True)
    assert bring_in.find_earlier_copies() == []


def test_a_database_with_a_live_wal_file_is_found_and_left_untouched(beta, tmp_path):
    folder = tmp_path / "App Support" / "Anthill"
    folder.mkdir()
    con = sqlite3.connect(folder / "anthill.db")
    try:
        con.execute("PRAGMA journal_mode=WAL")
        con.execute("CREATE TABLE organizations (id INTEGER PRIMARY KEY)")
        con.execute("CREATE TABLE users (id INTEGER PRIMARY KEY)")
        con.execute("INSERT INTO users DEFAULT VALUES")
        con.commit()
        assert (folder / "anthill.db-wal").exists()
        before = {p.name: p.read_bytes() for p in folder.iterdir()}
        assert [c.label for c in bring_in.find_earlier_copies()] == ["Anthill"]
        after = {p.name: p.read_bytes() for p in folder.iterdir()}
        # The -shm file is the running copy's own reader-slot index and SQLite touches it for any reader;
        # the database and the log, and the set of files, must be exactly as they were.
        assert set(after) == set(before)
        assert {k: v for k, v in after.items() if not k.endswith("-shm")} == {
            k: v for k, v in before.items() if not k.endswith("-shm")
        }
    finally:
        con.close()


def test_finding_a_copy_never_changes_it_and_leaves_no_sidecar_files(beta, tmp_path):
    folder = _release_folder(tmp_path)
    before = _snapshot(folder)
    names = sorted(p.name for p in folder.iterdir())
    assert _client().get("/setup").status_code == 200
    assert _snapshot(folder) == before and sorted(p.name for p in folder.iterdir()) == names


def test_finding_never_raises(beta, tmp_path, monkeypatch):
    _release_folder(tmp_path)

    def boom(*args, **kwargs):
        raise sqlite3.OperationalError("locked")

    monkeypatch.setattr(bring_in, "_open_readonly", boom)
    assert bring_in.find_earlier_copies() == []
    monkeypatch.setattr(Path, "iterdir", lambda self: (_ for _ in ()).throw(PermissionError("no")))
    assert bring_in.find_earlier_copies() == []


def test_the_result_holds_a_label_and_a_folder_and_nothing_about_the_account(beta, tmp_path):
    _release_folder(tmp_path)
    (copy,) = bring_in.find_earlier_copies()
    assert set(vars(copy)) == {"label", "folder"}
    assert EMAIL not in repr(copy) and EMAIL not in _client().get("/setup").text


# -- the Welcome page ----------------------------------------------------------------------


def test_the_welcome_page_shows_the_earlier_copy_with_a_one_click_button(beta, tmp_path):
    folder = _release_folder(tmp_path)
    page = _client().get("/setup").text
    assert f"{FOUND}</b> (Anthill)." in page and "Bring it in</button>" in page
    assert _offered(page) == [str(folder)]
    box = page.index('id="earlier-copy"')
    assert box < page.index('<form method="post" action="/setup">')  # above the account form
    assert 'action="/setup/bring-in"' in page[box:]
    assert (
        'name="folder" id="bring-in-folder"' in page
    )  # the manual field is still there, for other folders


def test_the_first_run_page_has_one_way_to_bring_in_and_keeps_sign_in_and_reset(beta, tmp_path):
    _release_folder(tmp_path)
    page = _client().get("/setup").text
    # One card with one button; no second "bring it in" line (docs/specs/welcome-simple.md). The maintainer's
    # rule stays: the get-started card always offers a login and a password reset.
    assert (
        page.count('action="/setup/bring-in"') == 2
    )  # the card, and the folded "another folder" form
    assert page.count("Bring it in") == 1 and "Already have an account on this Mac?" not in page
    assert 'Already have an account? <a href="/login"' in page and 'href="/forgot"' in page
    assert page.count("Setting up for a team") == 1


def test_with_no_earlier_copy_the_first_run_page_has_one_quiet_link_and_keeps_sign_in(beta):
    page = _client().get("/setup").text
    assert 'Already have an account? <a href="/login"' in page and 'href="/forgot"' in page
    assert FOUND not in page and "Already used Anthill on this Mac? Bring in your account" in page
    assert page.count('action="/setup/bring-in"') == 1  # the folder form, folded under that link
    assert 'name="folder" id="bring-in-folder"' in page


def test_sign_in_and_reset_on_a_first_run_go_to_the_welcome_page_with_the_flag(beta):
    # They used to loop silently; the fixed flag lets the Welcome page say why they landed there.
    c = _client()
    for path in ("/login", "/forgot"):
        r = c.get(path, follow_redirects=False)
        assert r.status_code == 302 and r.headers["location"] == FLAG, path


def test_the_flag_shows_a_plain_notice_and_offers_the_earlier_copy_only_when_found(beta, tmp_path):
    c = _client()
    page = c.get(FLAG).text
    assert (
        NO_ACCOUNT in page
        and "Create one on this page" in page
        and 'id="no-account-notice"' in page
    )
    assert "bring in your earlier Anthill account" not in page  # nothing found, nothing offered
    assert page.index("no-account-notice") < page.index('<form method="post" action="/setup">')
    _release_folder(tmp_path)
    found = c.get(FLAG).text
    assert 'or <a href="#earlier-copy">bring in your earlier Anthill account</a>' in found
    assert found.index("no-account-notice") < found.index(
        'id="earlier-copy"'
    )  # above the box it points at
    assert (
        EMAIL not in found and "<form" not in found.split("no-account-notice")[1].split("</div>")[0]
    )


def test_without_the_flag_there_is_no_notice(beta, tmp_path):
    _release_folder(tmp_path)
    page = _client().get("/setup").text
    assert NO_ACCOUNT not in page and "no-account-notice" not in page


@pytest.mark.parametrize("value", ["other", "NO_ACCOUNT", "no_account ", "", "no_account&x=1"])
def test_any_other_reason_shows_nothing(beta, value):
    r = _client().get("/setup", params={"reason": value})
    assert r.status_code == 200 and "no-account-notice" not in r.text and NO_ACCOUNT not in r.text


def test_a_hostile_reason_is_never_echoed(beta):
    hostile = 'zz-marker"><script>alert(1)</script>'
    r = _client().get("/setup", params={"reason": hostile, "error": hostile})
    assert r.status_code == 200 and "zz-marker" not in r.text and "<script>alert(1)" not in r.text


def test_the_flag_is_ignored_on_an_install_with_an_organisation(beta, tmp_path):
    assert _bring(_client(), _release_folder(tmp_path)).status_code == 302
    page = _client().get(FLAG).text
    assert "no-account-notice" not in page and NO_ACCOUNT not in page


def test_the_notice_offers_no_bring_in_where_the_welcome_page_does_not(beta, tmp_path, monkeypatch):
    folder = _release_folder(tmp_path)
    remote = _client(host="anthill.example.com", client=("203.0.113.5", 50000)).get(FLAG).text
    assert NO_ACCOUNT in remote and "earlier-copy" not in remote and str(folder) not in remote
    monkeypatch.setenv("ANTHILL_LOCAL_ONLY", "0")
    shared = _client().get(FLAG).text
    assert "earlier-copy" not in shared and str(folder) not in shared


def test_a_reset_request_on_a_first_run_answers_every_email_the_same(beta):
    c = _client()
    pages = {
        c.post("/forgot", data={"email": email}).text
        for email in ("nobody@example.com", EMAIL, "someone.else@example.org")
    }
    assert len(pages) == 1  # no account exists, and nothing in the page depends on the email


def test_login_and_forgot_with_an_organisation_are_unchanged(beta, tmp_path):
    assert _bring(_client(), _release_folder(tmp_path)).status_code == 302
    c = _client()
    r = c.get("/login", follow_redirects=False)
    assert r.status_code == 200 and 'action="/login"' in r.text and 'type="password"' in r.text
    forgot = c.get("/forgot", follow_redirects=False)
    assert forgot.status_code == 200 and 'action="/forgot"' in forgot.text
    signed_in = _login(c)
    assert signed_in.status_code == 302 and signed_in.headers["location"] == "/"
    # a signed-in visitor is sent home
    assert c.get("/login", follow_redirects=False).status_code == 302


def test_no_box_for_a_remote_visitor_or_a_server_that_is_not_local(beta, tmp_path, monkeypatch):
    folder = _release_folder(tmp_path)
    remote = _client(host="anthill.example.com", client=("203.0.113.5", 50000)).get("/setup").text
    assert FOUND not in remote and str(folder) not in remote and "earlier-copy" not in remote
    monkeypatch.setenv("ANTHILL_LOCAL_ONLY", "0")
    shared = _client().get("/setup").text
    assert FOUND not in shared and str(folder) not in shared


def test_the_offer_is_only_ever_a_sibling_with_a_known_name(beta, tmp_path):
    _sqlite_folder(tmp_path / "App Support", "Anthill Old")
    _sqlite_folder(tmp_path / "App Support", "Anthill Beta Backup")
    _sqlite_folder(tmp_path, "Anthill")  # one level up, not a sibling
    folder = _release_folder(tmp_path)
    offered = _offered(_client().get("/setup").text)
    assert offered == [str(folder)]
    for each in offered:
        assert Path(each).parent == beta.parent and Path(each).name in bring_in.APP_FOLDER_NAMES


def test_the_button_brings_the_account_in_and_the_sign_in_works(beta, tmp_path):
    folder = _release_folder(tmp_path)
    c = _client()
    (offered,) = _offered(c.get("/setup").text)
    before = _snapshot(folder)
    r = _bring(c, offered)
    assert r.status_code == 302 and r.headers["location"] == "/login?brought_in=1"
    assert _login(c).status_code == 302
    assert (beta / "wikis" / "user-1" / "page.md").read_text() == "# Old page\nkept\n"
    assert _snapshot(folder) == before
    assert (
        'name="folder"' not in c.get("/setup", follow_redirects=False).text
    )  # no first-run page any more


def test_the_button_without_saved_keys_asks_before_carrying_on(beta, tmp_path):
    folder = _release_folder(tmp_path, env=None)
    c = _client()
    r = c.post("/setup/bring-in", data={"folder": str(folder)}, follow_redirects=False)
    assert r.status_code == 200 and "has no saved keys" in r.text
    assert r.text.index("has no saved keys") < r.text.index('<form method="post" action="/setup">')
    assert 'name="without_keys" value="1"' in r.text and str(folder) in r.text
    assert 'id="earlier-copy"' not in r.text  # one clear next step, not two
    again = _bring(c, folder, without_keys="1")
    assert again.status_code == 302 and again.headers["location"] == "/login?brought_in=keys"


# -- sign-in stays where it works ---------------------------------------------------------


def test_an_install_with_an_organisation_keeps_its_sign_in_link_and_login(beta, tmp_path):
    folder = _release_folder(tmp_path)
    c = _client()
    assert _bring(c, folder).status_code == 302
    page = c.get("/setup").text
    assert 'Already have an account? <a href="/login"' in page and FOUND not in page
    login = c.get("/login", follow_redirects=False)
    assert login.status_code == 200 and "Sign in" in login.text


def test_a_closed_signup_keeps_its_sign_in_link(beta, tmp_path, monkeypatch):
    assert _bring(_client(), _release_folder(tmp_path)).status_code == 302
    remote = _client(host="anthill.example.com", client=("203.0.113.5", 50000))
    monkeypatch.setenv("ANTHILL_LOCAL_ONLY", "0")
    page = remote.get("/setup").text
    assert "by invitation" in page and 'href="/login"' in page and NO_ACCOUNT not in page


# -- the guards stay in force ------------------------------------------------------------------


def _refused(home: Path, folder: Path | str, text: str) -> None:
    before = _snapshot(home)
    r = _bring(_client(), folder)
    assert r.status_code == 400 and text in r.text
    assert _snapshot(home) == before and app_mod._db().query(Organization).count() == 0


def test_a_tampered_folder_still_meets_every_guard(beta, tmp_path):
    outside = tmp_path / "outside"
    shutil.copytree(_old_project(tmp_path / "other", env=GOOD_ENV) / "data", outside)
    folder = tmp_path / "App Support" / "Anthill"
    folder.mkdir()
    (folder / "anthill.db").symlink_to(outside / "anthill.db")
    _refused(beta, folder, "points outside it")
    _refused(beta, beta, "folder this app already uses")
    (beta / "wikis").mkdir(exist_ok=True)
    _refused(beta, beta / "wikis", "folder this app already uses")
    _refused(beta, "Anthill", "full path")
    _refused(beta, tmp_path / "App Support" / "Anthill Gone", "not a folder")


def test_the_page_still_refuses_a_post_from_another_site(beta, tmp_path):
    folder = _release_folder(tmp_path)
    r = _client().post(
        "/setup/bring-in",
        data={"folder": str(folder)},
        headers={"Origin": "https://evil.example"},
        follow_redirects=False,
    )
    assert r.status_code == 403 and app_mod._db().query(Organization).count() == 0


# -- release folder (plain secrets.env) into a beta that uses the key store ---------------------


@pytest.fixture
def beta_in_keychain(beta, monkeypatch):
    """The beta keeps its key in a (fake) Keychain item with a key-location.json marker, as a new install does."""
    (beta / "secrets.env").unlink()
    for name in ("ANTHILL_ENCRYPTION_KEY", "ANTHILL_JWT_SECRET", "ANTHILL_ALLOW_EPHEMERAL_KEY"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setattr(crypto, "_KEY", None)
    monkeypatch.setattr(crypto, "_JWT_SECRET", None)
    backend = keystore.FakeBackend()
    keystore.set_backend(backend)
    keystore.ensure_ready()
    yield backend, (beta / "key-location.json").read_text(), keystore.data_key()
    keystore.set_backend(None)


def test_a_release_folder_with_a_plain_secrets_file_comes_into_a_beta_that_uses_the_key_store(
    beta, tmp_path, beta_in_keychain
):
    backend, marker_before, fresh_key = beta_in_keychain
    folder = _release_folder(
        tmp_path
    )  # secrets.env holds the release app's key; there is no key store there
    assert not (folder / "key-location.json").exists()
    c = _client()
    page_offer = _offered(
        c.get("/setup").text
    )  # checked last: the key-store flow itself needs no page
    r = _bring(c, folder)
    assert r.status_code == 302 and r.headers["location"] == "/login?brought_in=1"
    assert _login(c).status_code == 302

    assert keystore.data_key() == base64.b64decode(OLD_KEY) != fresh_key
    assert keystore.jwt_secret() == OLD_JWT
    assert (beta / "key-location.json").read_text() != marker_before
    assert len(backend.items) == 1  # the previous item goes once the bring-in worked
    saved = (beta / "secrets.env").read_text() if (beta / "secrets.env").exists() else ""
    assert (
        "ANTHILL_ENCRYPTION_KEY" not in saved and OLD_KEY not in saved
    )  # the key stays in the key store
    assert (folder / "secrets.env").read_text() == GOOD_ENV  # the release app is left as it was

    keystore.reset()
    keystore.ensure_ready()  # a restart reads the new item, and the stored credential opens with it
    s = app_mod._SessionFactory()
    stored = s.query(OrgSettings).first().org_lambda_tunnel_key_enc
    s.close()
    assert crypto.decrypt(stored) == STORED_SECRET
    assert page_offer == [str(folder)]  # the one-click button offers exactly this folder


def test_a_failed_bring_in_from_the_release_folder_puts_the_key_store_back(
    beta, tmp_path, monkeypatch, beta_in_keychain
):
    backend, marker_before, fresh_key = beta_in_keychain
    items_before = dict(backend.items)
    folder = _release_folder(tmp_path)
    monkeypatch.setattr(
        bring_in, "_swap_database", lambda *a: (_ for _ in ()).throw(OSError("disk full"))
    )
    r = _bring(_client(), folder)
    assert r.status_code == 400 and "Nothing in this app was changed" in r.text
    assert (beta / "key-location.json").read_text() == marker_before
    assert backend.items == items_before and keystore.data_key() == fresh_key
    assert not (beta / "wikis" / "user-1").exists() and not list(beta.rglob(".bring-in-*"))
    assert app_mod._db().query(Organization).count() == 0
    assert "Anthill" in _client().get("/setup").text  # and the earlier copy is still on offer
