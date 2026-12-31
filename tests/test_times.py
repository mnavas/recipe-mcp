"""Optional estimated times: prep (hands-on) and ready in (start to table)."""

import json

import pytest

from recipe_mcp import display, publish, times
from recipe_mcp.books import BookStore
from recipe_mcp.storage import RecipeStore


@pytest.fixture
def store(tmp_path):
    return RecipeStore(tmp_path)


ING = [{"name": "bread flour", "amount": 500, "unit": "g"}]


@pytest.mark.parametrize("text,mins", [
    (90, 90), ("90", 90), ("45 min", 45), ("1 h 30", 90), ("1:30", 90), ("1½ h", 90),
    ("1 hour 15 minutes", 75), ("2 days", 2880), ("3 horas", 180), ("", None), (0, None), (None, None),
])
def test_reads_times_the_way_people_write_them(text, mins):
    assert times.minutes(text) == mins


@pytest.mark.parametrize("bad", ["soon", "5 parsecs", "-3", "20 weeks"])
def test_rejects_what_is_not_a_time(bad):
    with pytest.raises(ValueError):
        times.minutes(bad)


def test_writes_times_back():
    assert times.text(45) == "45 min"
    assert times.text(90) == "1 h 30 min"
    assert times.text(840) == "14 h"
    assert times.text(1500) == "1 day 1 h"
    assert times.summary({"prep_minutes": 20, "total_minutes": 840}) == "Prep 20 min · Ready in 14 h"
    assert times.summary({}) == ""


def test_store_saves_updates_and_clears(store):
    r = store.save("Loaf", ING, steps=["Mix", "Bake"], prep_minutes="20 min", total_minutes="14 h")
    assert (r["prep_minutes"], r["total_minutes"]) == (20, 840)
    plain = store.save("Plain", ING)
    assert "prep_minutes" not in plain and "total_minutes" not in plain   # optional: no keys at all
    r = store.update("loaf", {"total_minutes": "1 day"})
    assert r["total_minutes"] == 1440 and r["prep_minutes"] == 20
    r = store.update("loaf", {"prep_minutes": None, "total_minutes": ""})
    assert "prep_minutes" not in r and "total_minutes" not in r
    assert "prep_minutes" not in store.get("loaf")
    with pytest.raises(ValueError):
        store.update("loaf", {"prep_minutes": "a while"})
    assert {"id": "loaf"}.items() <= store.list()[0].items()


def test_view_markdown_print_and_book(store, tmp_path):
    r = store.save("Loaf", ING, steps=["Mix", "Bake"], prep_minutes=15, total_minutes=1080)
    v = display.recipe_view(r)
    assert v["times"]["total_minutes"] == {"minutes": 1080, "text": "18 h"}
    books = BookStore(tmp_path, store)
    b = books.create("Family")
    ed = books.add_recipe(b["id"], r["id"])
    assert ed["total_minutes"] == 1080
    md = publish.book_markdown(books, b["id"])
    assert "**Makes** 1 serving · Prep 15 min · Ready in 18 h" in md
    html = publish.print_html("Family", books.recipes_in_order(b["id"]))
    assert "Prep 15 min · Ready in 18 h" in html
    # the edition can differ, and refreshing from the family recipe brings its times back
    assert "prep_minutes" not in books.update_recipe(b["id"], r["id"], {"prep_minutes": 0})
    store.update("loaf", {"total_minutes": 600})
    ed = books.refresh_from_origin(b["id"], r["id"])
    assert (ed["prep_minutes"], ed["total_minutes"]) == (15, 600)


def test_mcp_tool_and_cli(tmp_path, monkeypatch, capsys):
    from recipe_mcp import cli, server
    monkeypatch.setattr(server, "_RECIPES", RecipeStore(tmp_path))
    r = server.save_recipe("Rice", [{"name": "rice", "amount": 300, "unit": "g"}],
                           steps=["Rinse", "Simmer 15 min"], prep_minutes="5 min", total_minutes=35)
    assert (r["prep_minutes"], r["total_minutes"]) == (5, 35)
    scaled = server.scale_stored_recipe("rice", factor=2, save_as="Rice for 8")
    assert server.get_recipe(scaled["saved_recipe_id"])["total_minutes"] == 35
    monkeypatch.setattr(cli, "_store", lambda: RecipeStore(tmp_path))
    assert cli.main(["time", "rice", "--total", "40 min"]) == 0
    assert "Prep 5 min · Ready in 40 min" in capsys.readouterr().out
    cli.main(["show", "rice"])
    assert "Prep 5 min · Ready in 40 min" in capsys.readouterr().out


def _client(tmp_path, monkeypatch):
    pytest.importorskip("starlette")
    from starlette.testclient import TestClient
    from recipe_mcp.web import app as appmod
    monkeypatch.setattr(appmod, "K", appmod.Kitchen(str(tmp_path)))
    return appmod, TestClient(appmod.create_app(), client=("127.0.0.1", 50000))


def test_cookbook_page_saves_times(tmp_path, monkeypatch):
    _, c = _client(tmp_path, monkeypatch)
    body = {"name": "Toast", "servings": 1, "ingredients": [{"name": "bread", "amount": 1, "unit": "slice"}],
            "steps": ["Toast it"], "prep_minutes": "", "total_minutes": "1:05"}
    r = c.post("/api/recipes", json=body).json()
    assert r["total_minutes"] == 65 and "prep_minutes" not in r
    assert c.put(f"/api/recipes/{r['id']}", json={**body, "total_minutes": "soon"}).status_code == 400
    r = c.put(f"/api/recipes/{r['id']}", json={**body, "total_minutes": 0}).json()
    assert "total_minutes" not in r
    card = next(x for x in c.get("/api/state").json()["recipes"] if x["id"] == r["id"])
    assert "total_minutes" not in card


def test_examples_have_times_and_old_copies_get_them(tmp_path, monkeypatch):
    appmod, c = _client(tmp_path, monkeypatch)
    k = appmod.K
    rice = k.recipes.get("white-rice")
    assert rice["total_minutes"] == 35
    # a copy from before times existed, still untouched, gets the shipped estimate…
    old = {x: y for x, y in rice.items() if x not in times.FIELDS}
    k.write(old)
    # …and one the cook changed is left alone
    mine = {x: y for x, y in k.recipes.get("pancakes").items() if x not in times.FIELDS}
    mine["notes"] = "Ours, with blueberries"
    k.write(mine)
    k.upgrade_examples()
    assert k.recipes.get("white-rice")["total_minutes"] == 35
    assert "total_minutes" not in k.recipes.get("pancakes")


def test_import_reads_times(tmp_path, monkeypatch):
    appmod, c = _client(tmp_path, monkeypatch)

    async def fake_chat(run, **kw):
        assert "total_minutes" in kw["json_schema"]["properties"]
        yield {"type": "result", "structured": {
            "ok": True, "name": "Stew", "servings": 4, "prep_minutes": 25, "total_minutes": 0,
            "ingredients": [{"name": "beef", "amount": 800, "unit": "g"}], "steps": [{"text": "Simmer 2 h"}]}}

    monkeypatch.setattr(appmod.claude, "chat", fake_chat)
    d = c.post("/api/import", json={"text": "a stew"}).json()["draft"]
    assert d["prep_minutes"] == 25 and "total_minutes" not in d


def test_every_example_parses_with_times():
    from pathlib import Path
    for f in sorted((Path(__file__).parents[1] / "examples").glob("*.json")):
        r = json.loads(f.read_text())
        assert r.get("total_minutes"), f.name
        assert not r.get("prep_minutes") or r["prep_minutes"] <= r["total_minutes"], f.name


def test_demo_book_pages_get_times_if_untouched(tmp_path, monkeypatch):
    appmod, _ = _client(tmp_path, monkeypatch)
    k = appmod.K
    bid = k.demo_book_ids()[0]
    p = k.books._recipe_path(bid, "no-knead-bread")
    ed = json.loads(p.read_text())
    assert ed["total_minutes"] == 1080
    # a book made before times existed…
    for f in times.FIELDS:
        ed.pop(f, None)
    p.write_text(json.dumps(ed))
    k.upgrade_examples()
    assert k.books.get_recipe(bid, "no-knead-bread")["total_minutes"] == 1080
    assert k.demo_book_ids() == [bid]          # still counts as the untouched demo


def test_page_asks_for_the_current_script(tmp_path, monkeypatch):
    # a browser must not keep running an old app.js after an update
    appmod, c = _client(tmp_path, monkeypatch)
    page = c.get("/").text
    assert "app.js?v=1\"" not in page and f"app.js?v={appmod.VERSION}-" in page
    assert f"app.css?v={appmod.VERSION}-" in page


# -- ranges: "20-30 min" keeps 20 in prep_minutes and 30 in prep_max_minutes
@pytest.mark.parametrize("text,lo,hi,shown", [
    ("20-30 min", 20, 30, "20–30 min"),
    ("1-2 h", 60, 120, "1–2 h"),
    ("45 min - 1 h", 45, 60, "45 min – 1 h"),
    ("1 h 30 – 2 h", 90, 120, "1 h 30 min – 2 h"),
    ("30-20", 20, 30, "20–30 min"),
    ("30-30 min", 30, None, "30 min"),
    ("2-3 días", 2880, 4320, "2–3 days"),
    ("1:30", 90, None, "1 h 30 min"),
])
def test_time_range(text, lo, hi, shown):
    assert times.time_range(text) == (lo, hi)
    assert times.range_text(lo, hi) == shown


def test_time_range_typo():
    with pytest.raises(ValueError):
        times.time_range("20-abc")


def test_range_saved_and_dropped(store):
    r = store.save("Stew", ING, prep_minutes="20-30 min", total_minutes="1-2 h")
    assert (r["prep_minutes"], r["prep_max_minutes"]) == (20, 30)
    assert (r["total_minutes"], r["total_max_minutes"]) == (60, 120)
    assert times.summary(r) == "Prep 20–30 min · Ready in 1–2 h"
    r = store.update(r["id"], {"prep_minutes": 15})      # one time again: the range goes
    assert r["prep_minutes"] == 15 and "prep_max_minutes" not in r
    assert r["total_max_minutes"] == 120
    assert display.recipe_view(r)["times"]["total_minutes"]["text"] == "1–2 h"


# -- step timers: ranges in English, Spanish and Japanese
@pytest.mark.parametrize("text,label,sec,mx", [
    ("Bulk ferment 4-6 h", "4-6 h", 4 * 3600, 6 * 3600),
    ("Rest 4 to 6 hours", "4 to 6 hours", 4 * 3600, 6 * 3600),
    ("Hornear 20 a 30 minutos", "20 a 30 minutos", 1200, 1800),
    ("Dejar reposar 1 o 2 horas", "1 o 2 horas", 3600, 7200),
    ("Bake 45 min - 1 h", "45 min - 1 h", 2700, 3600),
    ("20〜30分焼く", "20〜30分", 1200, 1800),
    ("Hornear durante 35 - 40 minutos a 180°C", "35 - 40 minutos", 2100, 2400),
    ("cocinar 5 minutos", "5 minutos", 300, None),
])
def test_step_timer_ranges(text, label, sec, mx):
    (t,) = display.timers(text)
    assert (t["label"], t["seconds"], t["max_seconds"]) == (label, sec, mx)


def test_step_timer_ignores_non_times():
    assert display.timers("Heat to 180 °C for 2 m") == []


# -- one timer for a time in parts or in words
@pytest.mark.parametrize("text,label,sec,mx", [
    ("Cocinar 1 hora y 30 minutos", "1 hora y 30 minutos", 5400, None),
    ("Bake 1 h 30 min", "1 h 30 min", 5400, None),
    ("1h30 en el horno", "1h30", 5400, None),
    ("1時間30分煮る", "1時間30分", 5400, None),
    ("Hornear 2 horas y media", "2 horas y media", 9000, None),
    ("Reposar media hora", "media hora", 1800, None),
    ("Rest half an hour", "half an hour", 1800, None),
    ("Cocinar una hora", "una hora", 3600, None),
    ("dos a tres horas", "dos a tres horas", 7200, 10800),
    ("Hornear 1 h 30 - 2 h", "1 h 30 - 2 h", 5400, 7200),
])
def test_step_timer_compound_and_words(text, label, sec, mx):
    (t,) = display.timers(text)
    assert (t["label"], t["seconds"], t["max_seconds"]) == (label, sec, mx)


@pytest.mark.parametrize("text,labels", [
    ("2 horas y 3 huevos", ["2 horas"]),
    ("Añadir una taza de agua", []),
    ("Luego de un rato", []),
    ("Hornear 2 horas a 180°C", ["2 horas"]),
    ("Bulk ferment 4-6 h, rest 30 min", ["4-6 h", "30 min"]),
])
def test_step_timer_leaves_the_rest(text, labels):
    assert [t["label"] for t in display.timers(text)] == labels
