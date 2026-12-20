"""Each ingredient weighed or measured by volume, with a sensible default."""
import pytest

from recipe_mcp import display, publish, scaling
from recipe_mcp.storage import RecipeStore


def shown(line, mode):
    r = display.convert_line(line, mode)
    return " ".join(x for x in (r["text_amount"], r["text_unit"]) if x)


def test_automatic_liquids_by_volume_dry_by_weight():
    water = {"name": "water", "amount": 350, "unit": "g"}
    flour = {"name": "bread flour", "amount": 500, "unit": "g"}
    assert shown(water, "metric") == "350 ml"
    assert shown(flour, "metric") == "500 g"
    assert shown(water, "us") == "1 ½ cups"
    assert shown(flour, "us") == "3 ¾ cups"
    # spoonfuls stay spoonfuls; things the app can't pour stay weighed
    assert shown({"name": "table salt", "amount": 1, "unit": "tsp"}, "metric") == "1 tsp"
    assert shown({"name": "chicken thighs", "amount": 600, "unit": "g"}, "us") == "1 lb 5 oz"
    assert shown({"name": "chicken", "amount": 1.5, "unit": "kg"}, "metric") == "1.5 kg"


def test_ingredient_choice_wins_in_every_system():
    water = {"name": "water", "amount": 350, "unit": "g", "measure": "weight"}
    assert shown(water, "metric") == "350 g" and shown(water, "us") == "12 ⅓ oz"
    flour = {"name": "bread flour", "amount": 500, "unit": "g", "measure": "volume"}
    assert shown(flour, "as-written") == "910 ml"       # chosen, so converted even as written
    row = display.convert_line(flour, "metric")
    assert row["measure_set"] == "volume" and row["approx"]
    assert row["options"] == {"weight": "500 g", "volume": "910 ml"}
    # an egg can be weighed but not poured
    egg = display.convert_line({"name": "egg", "amount": 2, "unit": "count"}, "metric")
    assert egg["options"] == {"weight": "100 g", "volume": None}


def test_choice_is_stored_scaled_and_printed(tmp_path):
    rs = RecipeStore(tmp_path)
    r = rs.save("Loaf", [{"name": "water", "amount": 350, "unit": "g", "measure": "weight"},
                         {"name": "bread flour", "amount": 500, "unit": "g"}])
    assert rs.get(r["id"])["ingredients"][0]["measure"] == "weight"
    assert scaling.scale_recipe(r["ingredients"], factor=2)["ingredients"][0]["measure"] == "weight"
    s = publish.styled_recipe(rs.get(r["id"]), {"units": "metric+us"})
    assert s["ingredients"][0]["amount"] == "350 g (12 ⅓ oz)"
    with pytest.raises(ValueError):
        rs.update(r["id"], {"ingredients": [{"name": "water", "amount": 1, "unit": "g", "measure": "by eye"}]})


def test_spoonfuls_stay_spoonfuls_and_conversions_round():
    assert shown({"name": "soy sauce", "amount": 4, "unit": "tbsp"}, "metric") == "4 tbsp"
    assert shown({"name": "soy sauce", "amount": 4, "unit": "tbsp"}, "us") == "¼ cup"
    assert shown({"name": "water", "amount": 6, "unit": "tbsp"}, "us") == "6 tbsp"
    assert shown({"name": "water", "amount": 1.625, "unit": "cup"}, "metric") == "385 ml"
    assert shown({"name": "water", "amount": 1.625, "unit": "cup"}, "as-written") == "1 ⅝ cups"
    assert shown({"name": "milk", "amount": 1, "unit": "cup"}, "us") == "1 cup"
