"""The examples and demo book shipped with the Cookbook, and removing them."""
import json

import pytest

pytest.importorskip("starlette")
from recipe_mcp.web.app import Kitchen  # noqa: E402


def test_first_run_seeds_examples_and_demo_book(tmp_path):
    k = Kitchen(str(tmp_path))
    assert len(k.example_ids()) == 17
    books = k.books.list()
    assert [b["title"] for b in books] == ["Bread at Altitude"]
    r = k.books.get_recipe("bread-at-altitude", "no-knead-bread")
    assert r["status"] == "ready" and r["headnote"]
    # a second start adds nothing
    k2 = Kitchen(str(tmp_path))
    assert len(k2.books.list()) == 1


def test_remove_examples_keeps_changed_and_own_recipes_and_undoes(tmp_path):
    k = Kitchen(str(tmp_path))
    # one example the user changed, and one recipe of their own
    p = k.recipes.dir / "pancakes.json"
    r = json.loads(p.read_text())
    r["steps"].append("Serve with maple syrup.")
    p.write_text(json.dumps(r))
    k.write({"id": "grandmas-soup", "name": "Grandma's soup", "ingredients": [], "steps": []})

    res = k.remove_examples()
    assert res["recipes"] == 16 and res["books"] == 1 and res["kept"] == 1
    left = sorted(f.stem for f in k.recipes.dir.glob("*.json"))
    assert left == ["grandmas-soup", "pancakes"]
    assert k.books.list() == []
    assert k.example_ids() == [] and k.demo_book_ids() == []

    k.restore(k.undo.pop(res["undo"])["before"])
    assert len(k.example_ids()) == 16
    assert [b["title"] for b in k.books.list()] == ["Bread at Altitude"]


def test_existing_cookbook_without_examples_gets_no_demo_book(tmp_path):
    k0 = Kitchen(str(tmp_path))
    k0.remove_examples()
    s = json.loads((tmp_path / "cookbook.json").read_text())
    s.pop("demo_books_seeded")
    (tmp_path / "cookbook.json").write_text(json.dumps(s))
    assert Kitchen(str(tmp_path)).books.list() == []


def test_old_untouched_examples_are_upgraded(tmp_path):
    from recipe_mcp.web import app as appmod
    k = Kitchen(str(tmp_path))
    old = json.loads((tmp_path / "recipes" / "stir-fry-sauce.json").read_text())
    # pretend the cookbook holds the earlier, all-grams version
    old["ingredients"] = [{"name": "soy sauce", "amount": 60, "unit": "g"}]
    (tmp_path / "recipes" / "stir-fry-sauce.json").write_text(json.dumps(old))
    mine = json.loads((tmp_path / "recipes" / "pancakes.json").read_text())
    mine["ingredients"] = [{"name": "flour", "amount": 1, "unit": "cup"}]   # one the cook changed
    (tmp_path / "recipes" / "pancakes.json").write_text(json.dumps(mine))
    retired = {"stir-fry-sauce": [appmod._fingerprint(old)]}
    orig = appmod.RETIRED
    try:
        appmod.RETIRED = tmp_path / "retired.json"
        appmod.RETIRED.write_text(json.dumps(retired))
        k2 = Kitchen(str(tmp_path))            # starting the app upgrades the old copy
    finally:
        appmod.RETIRED = orig
    sauce = json.loads((tmp_path / "recipes" / "stir-fry-sauce.json").read_text())
    assert sauce["ingredients"][0] == {"name": "soy sauce", "amount": 4, "unit": "tbsp"}
    assert json.loads((tmp_path / "recipes" / "pancakes.json").read_text())["ingredients"] == mine["ingredients"]
    assert [b["title"] for b in k2.books.list()] == ["Bread at Altitude"]


def test_retired_fingerprints_cover_every_example():
    from recipe_mcp.web import app as appmod
    retired = json.loads(appmod.RETIRED.read_text())
    assert set(retired) == {p.stem for p in appmod.EXAMPLES.glob("*.json")}
