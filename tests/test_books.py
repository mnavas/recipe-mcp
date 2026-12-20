"""Books, house style, packages and Markdown: the core the Cookbook and MCP share."""

import json

import pytest

from recipe_mcp import books, publish, storage


@pytest.fixture()
def stores(tmp_path):
    rs = storage.RecipeStore(tmp_path)
    rs.save("Sourdough Loaf", [{"name": "bread flour", "amount": 500, "unit": "g"},
                               {"name": "water", "amount": 350, "unit": "g"},
                               {"name": "salt", "amount": 10, "unit": "g"}],
            steps=["Mix and rest 30 min.", "Bake 20 min at 245C, then at 230C."],
            tags=["bread"], recipe_id="sourdough")
    rs.save("Tomato Sauce", [{"name": "tomatoes", "amount": 800, "unit": "g"},
                             {"name": "salt", "amount": 0, "unit": "to taste"}],
            steps=["Simmer 20 min."], tags=["sauce"], recipe_id="tomato-sauce")
    return rs, books.BookStore(tmp_path, rs)


def test_book_edition_is_separate_from_household(stores):
    rs, bs = stores
    b = bs.create("Bread at Altitude", chapters=["Breads"])
    bs.add_recipe(b["id"], "sourdough", "Breads")
    bs.update_recipe(b["id"], "sourdough", {"name": "Quito Sourdough", "headnote": "Our loaf.",
                                            "status": "edited"})
    assert rs.get("sourdough")["name"] == "Sourdough Loaf"          # household untouched
    ed = bs.get_recipe(b["id"], "sourdough")
    assert ed["name"] == "Quito Sourdough" and ed["origin"] == "sourdough"
    assert bs.list()[0]["status"] == {"draft": 0, "edited": 1, "ready": 0}


def test_refresh_from_household_and_changed_flag(stores):
    rs, bs = stores
    b = bs.create("Book")
    bs.add_recipe(b["id"], "sourdough")
    assert not bs.origin_changed(b["id"], "sourdough")
    import time
    time.sleep(1.1)
    rs.update("sourdough", {"notes": "Use 75% hydration in winter."})
    assert bs.origin_changed(b["id"], "sourdough")
    bs.update_recipe(b["id"], "sourdough", {"headnote": "Keep me"})
    r = bs.refresh_from_origin(b["id"], "sourdough")
    assert r["notes"].startswith("Use 75%") and r["headnote"] == "Keep me" and r["status"] == "draft"


def test_reordering_chapters_never_drops_recipes(stores):
    _, bs = stores
    b = bs.create("Book", chapters=["A", "B"])
    bs.add_recipe(b["id"], "sourdough", "A")
    bs.add_recipe(b["id"], "tomato-sauce", "B")
    out = bs.update(b["id"], {"chapters": [{"title": "Only", "recipes": ["tomato-sauce"]}]})
    assert [r for ch in out["chapters"] for r in ch["recipes"]] == ["tomato-sauce", "sourdough"]


def test_house_style_units_and_temperatures(stores):
    rs, _ = stores
    s = publish.styled_recipe(rs.get("sourdough"), {"units": "metric+us", "temperature": "c+f"})
    assert s["ingredients"][0]["amount"].startswith("500 g (")
    assert "245 °C (475 °F)" in s["steps"][1] and "230 °C (450 °F)" in s["steps"][1]
    f_only = publish.styled_recipe(rs.get("sourdough"), {"units": "metric", "temperature": "f"})
    assert "475 °F" in f_only["steps"][1] and "°C" not in f_only["steps"][1]
    sauce = publish.styled_recipe(rs.get("tomato-sauce"), {"units": "us"})
    assert sauce["ingredients"][1] == {"amount": "", "name": "salt, to taste"}


def test_package_roundtrip_with_book_and_conflicts(stores, tmp_path):
    rs, bs = stores
    b = bs.create("Bread at Altitude", author="M", chapters=["Breads"])
    bs.add_recipe(b["id"], "sourdough", "Breads")
    data, name = publish.export_package(rs, bs, book_id=b["id"])
    assert name == "bread-at-altitude.cookbook.zip"
    recipes_only, _ = publish.export_package(rs, bs, recipe_ids=["sourdough", "tomato-sauce"])

    other = tmp_path / "friend"
    rs2 = storage.RecipeStore(other)
    bs2 = books.BookStore(other, rs2)
    rs2.save("Sourdough Loaf", [{"name": "flour", "amount": 1, "unit": "kg"}], recipe_id="sourdough")
    pv = publish.preview_package(rs2, bs2, recipes_only)
    assert {r["id"]: r["exists"] for r in pv["recipes"]} == {"sourdough": True, "tomato-sauce": False}
    res = publish.import_package(rs2, bs2, recipes_only, on_conflict="copy")
    assert sorted(res["added"]) == ["sourdough-2", "tomato-sauce"]
    assert rs2.get("sourdough")["ingredients"][0]["unit"] == "kg"            # theirs kept
    res = publish.import_package(rs2, bs2, recipes_only, choices={"sourdough": "replace", "tomato-sauce": "skip"})
    assert res["replaced"] == ["sourdough"] and res["skipped"] == ["tomato-sauce"]
    res = publish.import_package(rs2, bs2, data)
    nb = bs2.get(res["book"])
    assert nb["title"] == "Bread at Altitude" and nb["chapters"][0]["recipes"] == ["sourdough"]


def test_import_rejects_junk_and_single_json_works(stores):
    rs, bs = stores
    with pytest.raises(ValueError):
        publish.preview_package(rs, bs, b"hello")
    one = json.dumps({"name": "Toast", "ingredients": [{"name": "bread", "amount": 2, "unit": "slice"}]}).encode()
    res = publish.import_package(rs, bs, one)
    assert res["added"] == ["toast"]


def test_markdown_and_print_html(stores):
    rs, bs = stores
    b = bs.create("Bread & <Things>", subtitle="S", author="A", chapters=["Breads"])
    bs.add_recipe(b["id"], "sourdough", "Breads")
    bs.update_recipe(b["id"], "sourdough", {"headnote": "Crackly crust."})
    md = publish.book_markdown(bs, b["id"])
    assert md.startswith("# Bread & <Things>") and "*Crackly crust.*" in md and "1. Mix and rest" in md
    page = publish.book_print_html(bs, b["id"])
    assert "Bread &amp; &lt;Things&gt;" in page and "Save as PDF" in page
    assert "data:font/woff2" in publish.embed_fonts(page)


def test_temperature_written_twice_prints_once():
    from recipe_mcp.publish import temps
    assert temps("Heat the oven to 190C/375F.", "c+f") == "Heat the oven to 190 °C (375 °F)."
    assert temps("Bake at 220 °C (425 °F).", "c+f") == "Bake at 220 °C (425 °F)."
