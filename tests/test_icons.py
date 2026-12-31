"""A recipe's icon: an emoji or a picture of its own."""
from recipe_mcp import photos
from recipe_mcp.storage import RecipeStore


def test_clean_icon():
    assert photos.clean_icon("🍗") == "🍗"
    assert photos.clean_icon(" 🌶️ ") == "🌶️"
    assert photos.clean_icon("photo:0123456789abcdef.jpg") == "photo:0123456789abcdef.jpg"
    assert photos.clean_icon("photo:../etc/passwd") == ""
    assert photos.clean_icon("<b>") == ""
    assert photos.clean_icon("x" * 17) == ""
    assert photos.clean_icon(None) == ""


def test_icon_file():
    assert photos.icon_file("photo:0123456789abcdef.png") == "0123456789abcdef.png"
    assert photos.icon_file("🍗") is None


def test_save_keeps_the_icon(tmp_path):
    store = RecipeStore(tmp_path)
    store.save("Pollo", [{"name": "pollo", "amount": 1, "unit": "count"}], recipe_id="pollo")
    store.update("pollo", {"icon": "🍗"})
    store.save("Pollo", [{"name": "pollo", "amount": 2, "unit": "count"}], recipe_id="pollo")
    assert store.get("pollo")["icon"] == "🍗"
