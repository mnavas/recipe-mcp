"""The examples and demo book shipped with the Cookbook, and removing them."""
import json

import pytest

pytest.importorskip("starlette")
from recipe_mcp.web.app import Kitchen  # noqa: E402


def test_first_run_seeds_examples_and_demo_book(tmp_path):
    k = Kitchen(str(tmp_path))
    assert len(k.example_ids()) == 16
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
    assert res["recipes"] == 15 and res["books"] == 1 and res["kept"] == 1
    left = sorted(f.stem for f in k.recipes.dir.glob("*.json"))
    assert left == ["grandmas-soup", "pancakes"]
    assert k.books.list() == []
    assert k.example_ids() == [] and k.demo_book_ids() == []

    k.restore(k.undo.pop(res["undo"])["before"])
    assert len(k.example_ids()) == 15
    assert [b["title"] for b in k.books.list()] == ["Bread at Altitude"]


def test_existing_cookbook_without_examples_gets_no_demo_book(tmp_path):
    k0 = Kitchen(str(tmp_path))
    k0.remove_examples()
    s = json.loads((tmp_path / "cookbook.json").read_text())
    s.pop("demo_books_seeded")
    (tmp_path / "cookbook.json").write_text(json.dumps(s))
    assert Kitchen(str(tmp_path)).books.list() == []
