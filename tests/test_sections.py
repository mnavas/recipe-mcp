"""Sections inside a recipe: Dough / Filling, Sauce / Meat…"""

import pytest

from recipe_mcp import display, publish, scaling, sections
from recipe_mcp.books import BookStore
from recipe_mcp.cooking import CookingStore
from recipe_mcp.storage import RecipeStore


@pytest.fixture
def store(tmp_path):
    return RecipeStore(tmp_path)


def _empanadas(store, **kw):
    return store.save(
        "Empanadas",
        [{"section": "Dough"},
         {"name": "all-purpose flour", "amount": 500, "unit": "g"},
         {"name": "table salt", "amount": 1, "unit": "tsp"},
         {"name": "butter", "amount": 100, "unit": "g"},
         {"section": "Filling"},
         {"name": "fresh cheese", "amount": 300, "unit": "g"},
         {"name": "table salt", "amount": 0.5, "unit": "tsp"},
         {"section": ""},
         {"name": "oil for frying", "amount": 0, "unit": "to taste"}],
        steps=[{"section": "Dough"}, "Mix flour and salt", "Rub in butter", "Rest 30 min",
               {"text": "Crumble the cheese", "section": "Filling"},
               {"text": "Fill and seal", "section": "Assemble"}, "Fry 4 min a side"],
        servings=12, **kw)


def test_heading_rows_become_sections(store):
    r = _empanadas(store)
    secs = [l.get("section") for l in r["ingredients"]]
    assert secs == ["Dough", "Dough", "Dough", "Filling", "Filling", None]
    assert r["steps"][0] == "Mix flour and salt" and len(r["steps"]) == 6
    assert r["step_sections"] == [{"title": "Dough", "start": 0},
                                  {"title": "Filling", "start": 3},
                                  {"title": "Assemble", "start": 4}]
    assert store.get(r["id"]) == r


def test_recipe_without_sections_unchanged(store):
    r = store.save("Toast", [{"name": "bread", "amount": 1, "unit": "slice"}], steps=["Toast it"])
    assert "step_sections" not in r and "section" not in r["ingredients"][0]


def test_titles_are_cleaned():
    assert sections.title("  For the   dough: ") == "For the dough"


def test_line_section_does_not_spill_over(store):
    r = store.save("X", [{"name": "a", "amount": 1, "unit": "g", "group": "Sauce"},
                         {"name": "b", "amount": 1, "unit": "g"}])
    assert r["ingredients"][0]["section"] == "Sauce" and "section" not in r["ingredients"][1]


def test_plain_step_edit_keeps_sections(store):
    r = _empanadas(store)
    steps = list(r["steps"])
    steps[0] = "Mix the flour and salt"
    r2 = store.update(r["id"], {"steps": steps})
    assert r2["step_sections"] == r["step_sections"]
    r3 = store.update(r["id"], {"step_sections": []})
    assert "step_sections" not in r3


def test_fewer_steps_drop_sections_out_of_range(store):
    r = _empanadas(store)
    r2 = store.update(r["id"], {"steps": r["steps"][:4]})
    assert r2["step_sections"] == [{"title": "Dough", "start": 0}, {"title": "Filling", "start": 3}]


def test_same_ingredient_in_two_sections(store):
    r = _empanadas(store)
    with pytest.raises(ValueError, match="Say which section"):
        store.set_ingredient_unit(r["id"], "table salt", "g")
    r2 = store.set_ingredient_unit(r["id"], "table salt", "g", section="filling")
    filling_salt = [l for l in r2["ingredients"] if l["name"] == "table salt" and l.get("section") == "Filling"][0]
    assert filling_salt["unit"] == "g"


def test_groups():
    lines = [{"name": "a", "section": "Dough"}, {"name": "b", "section": "Dough"},
             {"name": "c", "section": "Filling"}, {"name": "d"}]
    g = sections.ingredient_groups(lines)
    assert [x["title"] for x in g] == ["Dough", "Filling", None]
    assert [i["index"] for i in g[1]["items"]] == [2]
    sg = sections.step_groups(["1", "2", "3"], [{"title": "", "start": 0}, {"title": "B", "start": 1}])
    assert [(x["title"], len(x["items"])) for x in sg] == [(None, 1), ("B", 2)]


def test_scaling_view_and_cooking_keep_sections(store, tmp_path):
    r = _empanadas(store)
    scaled = scaling.scale_recipe(r["ingredients"], factor=2)["ingredients"]
    assert scaled[3]["section"] == "Filling" and scaled[3]["amount"] == 600
    v = display.recipe_view(r, factor=2, mode="metric")
    assert v["ingredients"][0]["section"] == "Dough"
    assert [s["heading"] for s in v["steps"]] == ["Dough", None, None, "Filling", "Assemble", None]
    cook = CookingStore(tmp_path, store).start(r["id"], servings=24)
    assert cook["current_step"]["section"] == "Dough"
    assert cook["ingredients"][3]["section"] == "Filling"


def test_markdown_and_print_show_headings(store, tmp_path):
    r = _empanadas(store)
    books = BookStore(tmp_path, store)
    b = books.create("Family")
    books.add_recipe(b["id"], r["id"])
    md = publish.book_markdown(books, b["id"])
    assert "**Dough**" in md and "**Filling**" in md and "**Assemble**" in md
    assert md.index("**Dough**") < md.index("fresh cheese") and "6. Fry 4 min a side" in md
    html = publish.print_html("Family", books.recipes_in_order(b["id"]))
    assert '<li class="sec">Filling</li>' in html


def test_book_edition_keeps_and_refreshes_sections(store, tmp_path):
    r = _empanadas(store)
    books = BookStore(tmp_path, store)
    b = books.create("Family")
    ed = books.add_recipe(b["id"], r["id"])
    assert ed["step_sections"] == r["step_sections"]
    ed2 = books.update_recipe(b["id"], r["id"], {"steps": [{"section": "All"}, "One", "Two"]})
    assert ed2["step_sections"] == [{"title": "All", "start": 0}]
    ed3 = books.refresh_from_origin(b["id"], r["id"])
    assert ed3["step_sections"] == r["step_sections"]


def test_bakers_percent_only_for_the_dough(store):
    r = _empanadas(store)
    v = display.recipe_view(r)
    rows = {(x["name"], x.get("section")): x.get("bakers_percent") for x in v["ingredients"]}
    assert rows[("all-purpose flour", "Dough")] == 100
    assert rows[("butter", "Dough")] == 20
    assert rows[("fresh cheese", "Filling")] is None


def test_import_keeps_sections(tmp_path, monkeypatch):
    pytest.importorskip("starlette")
    from starlette.testclient import TestClient
    from recipe_mcp.web import app as appmod

    async def fake_chat(run, **kw):
        assert kw["json_schema"]["properties"]["steps"]["items"]["properties"]["section"]
        yield {"type": "result", "structured": {
            "ok": True, "name": "Pie", "servings": 8, "yield_unit": "slice",
            "ingredients": [{"name": "flour", "amount": 250, "unit": "g", "section": "Crust"},
                            {"name": "apples", "amount": 6, "unit": "count", "section": "Filling"},
                            {"name": "salt", "amount": 0, "unit": "to taste", "section": ""}],
            "steps": [{"text": "Make the crust", "section": "Crust"}, {"text": "Chill", "section": "Crust"},
                      {"text": "Slice apples", "section": "Filling"}, {"text": "", "section": "Filling"},
                      {"text": "Bake 50 min", "section": ""}]}}

    monkeypatch.setattr(appmod, "K", appmod.Kitchen(str(tmp_path)))
    monkeypatch.setattr(appmod.claude, "chat", fake_chat)
    c = TestClient(appmod.create_app(), client=("127.0.0.1", 50000))
    d = c.post("/api/import", json={"text": "a pie"}).json()["draft"]
    assert [i.get("section") for i in d["ingredients"]] == ["Crust", "Filling", None]
    assert d["steps"] == ["Make the crust", "Chill", "Slice apples", "Bake 50 min"]
    assert d["step_sections"] == [{"title": "Crust", "start": 0}, {"title": "Filling", "start": 2},
                                  {"title": "", "start": 3}]
