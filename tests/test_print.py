"""Printing: which recipes, the title page and contents, and pages that break well."""

import re

import pytest

from recipe_mcp import publish
from recipe_mcp.books import BookStore
from recipe_mcp.storage import RecipeStore


@pytest.fixture
def store(tmp_path):
    s = RecipeStore(tmp_path)
    for name in ("Soup", "Bread", "Jam"):
        s.save(name, [{"name": "water", "amount": 1, "unit": "l"}], steps=["Do it"])
    return s


def has_cover(page):
    return '<section class="cover">' in page


def has_contents(page):
    return '<section class="toc">' in page


def test_one_recipe_prints_alone(store):
    page = publish.print_html("Soup", [({"title": ""}, [store.get("soup")])])
    assert not has_cover(page) and not has_contents(page)
    assert page.count('<article class="recipe"') == 1


def test_several_recipes_get_a_title_page_and_contents(store):
    recs = [store.get(i) for i in ("soup", "bread")]
    page = publish.print_html("Mine", [({"title": ""}, recs)])
    assert has_cover(page) and has_contents(page)


@pytest.mark.parametrize("cover,contents", [(True, False), (False, True), (False, False), (True, True)])
def test_title_page_and_contents_are_chosen_separately(store, cover, contents):
    recs = [store.get(i) for i in ("soup", "bread", "jam")]
    page = publish.print_html("Mine", [({"title": ""}, recs)], cover=cover, contents=contents)
    assert has_cover(page) is cover and has_contents(page) is contents
    assert page.count('<article class="recipe"') == 3


def test_recipe_body_can_break_across_pages(store):
    # Firefox will not split a grid across pages: it pushed the whole body to
    # the next page and left the title alone on its page
    page = publish.print_html("Mine", [({"title": ""}, [store.get("soup")])])
    cols = re.search(r"\.cols \{\{?([^}]*)\}", page).group(1)
    assert "grid" not in cols
    assert re.search(r"\.recipe h2[^{]*\{[^}]*break-after: avoid", page)
    assert ".recipe, .chapter { break-before: page; }" in page


def test_book_can_leave_out_title_page_and_contents(tmp_path, store):
    bs = BookStore(tmp_path / "books", store)
    b = bs.create("Family", chapters=["Soups"])
    bs.add_recipe(b["id"], "soup", "Soups")
    assert has_cover(publish.book_print_html(bs, b["id"]))
    page = publish.book_print_html(bs, b["id"], cover=False, contents=False)
    assert not has_cover(page) and not has_contents(page)


def test_print_page_flags(tmp_path, monkeypatch, store):
    pytest.importorskip("starlette")
    from starlette.testclient import TestClient
    from recipe_mcp.web import app as appmod
    monkeypatch.setattr(appmod, "K", appmod.Kitchen(str(tmp_path / "kitchen")))
    c = TestClient(appmod.create_app(), client=("127.0.0.1", 50000))
    for name in ("Soup", "Bread"):
        c.post("/api/recipes", json={"name": name, "servings": 1, "steps": ["Do it"],
                                     "ingredients": [{"name": "water", "amount": 1, "unit": "l"}]})
    one = c.get("/print?ids=soup").text
    assert not has_cover(one) and not has_contents(one)
    two = c.get("/print?ids=soup,bread").text
    assert has_cover(two) and has_contents(two)
    pick = c.get("/print?ids=soup,bread&cover=0&contents=1").text
    assert not has_cover(pick) and has_contents(pick)
    assert has_cover(c.get("/print?ids=soup&cover=1&contents=0").text)


def test_cli_print_flags(tmp_path, monkeypatch, store):
    from recipe_mcp import cli
    monkeypatch.setattr(cli, "_store", lambda: store)
    monkeypatch.setattr(cli, "_books_store", lambda: BookStore(tmp_path / "books", store))
    out = tmp_path / "p.html"
    assert cli.main(["export", "--format", "html", "--recipes", "soup", "bread", "--no-cover", "-o", str(out)]) == 0
    page = out.read_text()
    assert not has_cover(page) and has_contents(page)
    assert cli.main(["export", "--format", "html", "--recipes", "soup", "-o", str(out)]) == 0
    assert not has_contents(out.read_text())
