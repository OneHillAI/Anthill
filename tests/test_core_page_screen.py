"""The core page has its own screen (#374): what Anthill always knows about the person, private and kept short. Model-free."""

from bs4 import BeautifulSoup

from anthill.wiki import core_page
from anthill.wiki.workspace import workspace_for
from tests.test_dashboard_org_setup import _client as _solo_client
from tests.test_remove_an_item import _soup
from tests.test_upload_status import _login, _setup


def _ws(ids, who="owner"):
    ws = workspace_for("personal", user_id=ids[who][0])
    if not ws.exists():
        ws.init()
    return ws


def _form(client):
    return _soup(client, "/core-page").find(id="core-page-form")


def test_the_screen_says_what_the_page_is_and_that_it_is_private_and_short(tmp_path, monkeypatch):
    _app, _eng, client, ids = _setup(tmp_path, monkeypatch)
    _login(client, ids["owner"])
    soup = _soup(client, "/core-page")
    text = soup.find(id="core-page-form").get_text(" ", strip=True)
    assert "What your AI always knows about you" in text
    assert "only you read it, and only in your own chats and agent mode" in text
    assert "kept short so it can go into every answer" in text
    assert soup.find("label", string="Profile") and soup.find("label", string="Preferences")
    room = soup.find(id="core-room")
    assert int(room["data-cap"]) == core_page.CAP_CHARS
    assert int(room["data-overhead"]) == len(core_page.compose("", ""))


def test_it_shows_both_parts_as_they_are_on_the_page(tmp_path, monkeypatch):
    _app, _eng, client, ids = _setup(tmp_path, monkeypatch)
    ws = _ws(ids)
    core_page.save(
        ws,
        profile="A baker in Hollis.",
        preferences="- Answer in short sentences.\n- Use metric units.",
    )
    _login(client, ids["owner"])
    form = _form(client)
    assert form.find("textarea", {"name": "profile"}).get_text().strip() == "A baker in Hollis."
    assert "Use metric units." in form.find("textarea", {"name": "preferences"}).get_text()
    assert form.find("input", {"name": "base_hash"})["value"] == core_page.base_hash(ws)


def test_saving_writes_the_page_as_the_persons_own_edit_and_keeps_the_earlier_version(
    tmp_path, monkeypatch
):
    _app, _eng, client, ids = _setup(tmp_path, monkeypatch)
    ws = _ws(ids)
    _login(client, ids["owner"])
    first = client.post(
        "/core-page",
        data={"profile": "A baker.", "preferences": "- Short answers.", "base_hash": ""},
        follow_redirects=False,
    )
    assert first.status_code == 303 and first.headers["location"] == "/core-page?saved=1"
    assert core_page.read(ws) == ("A baker.", "- Short answers.")
    second = client.post(
        "/core-page",
        data={
            "profile": "A baker and a cook.",
            "preferences": "- Short answers.\n- Metric.",
            "base_hash": core_page.base_hash(ws),
        },
        follow_redirects=False,
    )
    assert second.status_code == 303
    assert core_page.read(ws)[0] == "A baker and a cook."
    from anthill.wiki import page_store

    assert page_store.versions(ws, core_page.SLUG)  # the page before the second save is kept
    saved = _soup(client, "/core-page?saved=1").find(id="core-page-saved")
    assert saved is not None and "Saved." in saved.get_text()
    assert saved.find("a", string="History")["href"].endswith("/core-page/history?scope=personal")


def test_a_save_over_the_cap_changes_nothing_says_how_much_to_cut_and_keeps_the_text(
    tmp_path, monkeypatch
):
    _app, _eng, client, ids = _setup(tmp_path, monkeypatch)
    ws = _ws(ids)
    core_page.save(ws, profile="Short.")
    _login(client, ids["owner"])
    too_long = "word " * 1000
    res = client.post(
        "/core-page",
        data={"profile": "Short.", "preferences": too_long, "base_hash": core_page.base_hash(ws)},
    )
    assert res.status_code == 400
    soup = BeautifulSoup(res.text, "html.parser")
    assert "please cut about" in soup.find(id="core-page-error").get_text()
    assert soup.find("textarea", {"name": "preferences"}).get_text().strip() == too_long.strip()
    assert core_page.read(ws) == ("Short.", "")  # nothing was written


def test_a_save_from_an_out_of_date_copy_is_refused_keeps_the_text_and_offers_save_anyway(
    tmp_path, monkeypatch
):
    _app, _eng, client, ids = _setup(tmp_path, monkeypatch)
    ws = _ws(ids)
    core_page.save(ws, profile="A baker.")
    _login(client, ids["owner"])
    opened_with = core_page.base_hash(ws)
    core_page.add_line(ws, "Always metric units.")  # "Remember this" in another window
    res = client.post(
        "/core-page",
        data={"profile": "My edit", "preferences": "My preference", "base_hash": opened_with},
    )
    assert res.status_code == 409
    soup = BeautifulSoup(res.text, "html.parser")
    note = soup.find(id="core-page-conflict")
    assert note is not None and "changed after you opened it" in note.get_text()
    assert note.find("a", string="See your core page as it is now")["target"] == "_blank"
    assert soup.find("button", id="core-save").get_text() == "Save anyway"
    assert soup.find("textarea", {"name": "profile"}).get_text().strip() == "My edit"
    assert core_page.read(ws)[1] == "- Always metric units."  # nothing of theirs was lost
    current = soup.find("input", {"name": "base_hash"})["value"]
    assert current == core_page.base_hash(ws) != opened_with
    again = client.post(
        "/core-page",
        data={"profile": "My edit", "preferences": "My preference", "base_hash": current},
        follow_redirects=False,
    )
    assert again.status_code == 303 and core_page.read(ws) == ("My edit", "My preference")


def test_the_knowledge_bar_has_a_core_page_tab_and_it_is_active_on_the_screen(
    tmp_path, monkeypatch
):
    _app, _eng, client, ids = _setup(tmp_path, monkeypatch)
    _login(client, ids["owner"])
    bar = _soup(client, "/core-page").select_one(".knowledge-tabs")
    assert [a.get_text(" ", strip=True).split(" ")[0] for a in bar.select("a")][:5] == [
        "Wiki",
        "Snippets",
        "Memory",
        "Core",
        "Skills",
    ]
    assert bar.select_one("a.active").get_text() == "Core page"
    other = _soup(client, "/memory").select_one(".knowledge-tabs a.active").get_text()
    assert other == "Memory"


def test_each_person_sees_and_saves_only_their_own_core_page(tmp_path, monkeypatch):
    _app, _eng, client, ids = _setup(tmp_path, monkeypatch)
    core_page.save(_ws(ids), profile="The owner's profile.")
    core_page.save(_ws(ids, "mate"), profile="The mate's profile.")
    _login(client, ids["mate"])
    assert "The mate's profile." in _form(client).get_text()
    assert "owner's profile" not in _form(client).get_text()
    client.post("/core-page", data={"profile": "Changed by the mate", "preferences": ""})
    assert core_page.read(_ws(ids))[0] == "The owner's profile."


def test_the_library_shows_the_core_page_as_private_with_its_own_screen_and_no_remove(
    tmp_path, monkeypatch
):
    _app, _eng, client, ids = _setup(tmp_path, monkeypatch)
    core_page.save(_ws(ids), profile="A baker.")
    _login(client, ids["owner"])
    row = next(
        tr
        for tr in _soup(client, "/wiki").select("table.lib-table tr")
        if "Core page" in tr.get_text()
    )
    assert row.find("a", string="Core page")["href"] == "/core-page"
    assert "Private" in row.get_text()
    assert row.find("a", string="Edit")["href"] == "/core-page"
    assert row.find("a", string="Remove") is None


def test_the_page_view_and_the_item_page_edit_it_on_its_screen_and_do_not_offer_remove(
    tmp_path, monkeypatch
):
    _app, _eng, client, ids = _setup(tmp_path, monkeypatch)
    core_page.save(_ws(ids), profile="A baker.")
    _login(client, ids["owner"])
    view = _soup(client, "/wiki/page/core-page?scope=personal").find(id="page-actions")
    assert view.find("a", string="Edit this page")["href"] == "/core-page"
    assert view.find("a", string="Remove this page") is None
    item = _soup(client, "/wiki/item?kind=page&name=core-page&scope=personal").find(
        id="item-actions"
    )
    assert item.find("a", string="Edit")["href"] == "/core-page"
    assert item.find("a", string="Remove") is None


def test_the_core_page_is_not_counted_as_a_wiki_entry_on_the_dashboard(tmp_path, monkeypatch):
    client = _solo_client(tmp_path, monkeypatch, topology="solo", local_model_chosen=True)
    ws = workspace_for("personal", user_id=1)
    ws.init()
    ws.write_page("ferry", "# Ferry\n\nThe ferry page.\n")
    core_page.save(ws, profile="A baker.")
    text = BeautifulSoup(client.get("/").text, "html.parser").get_text(" ", strip=True)
    assert "1 entry" in text and "2 entries" not in text
