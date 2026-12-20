"""Photos: storing, attaching to the dish or a step, and carrying them through exports."""
import io
import json
import zipfile

import pytest

PIL = pytest.importorskip("PIL")
from PIL import Image  # noqa: E402

from recipe_mcp import photos, publish  # noqa: E402
from recipe_mcp.books import BookStore  # noqa: E402
from recipe_mcp.storage import RecipeStore  # noqa: E402


def _jpeg(w=3000, h=2000, color=(200, 120, 40), exif_rotate=False) -> bytes:
    im = Image.new("RGB", (w, h), color)
    buf = io.BytesIO()
    if exif_rotate:
        ex = Image.Exif()
        ex[0x0112] = 6                         # camera held upright: rotate 90°
        im.save(buf, "JPEG", exif=ex)
    else:
        im.save(buf, "JPEG")
    return buf.getvalue()


@pytest.fixture
def kit(tmp_path):
    rs = RecipeStore(tmp_path)
    r = rs.save("Loaf", [{"name": "flour", "amount": 500, "unit": "g"}],
                steps=["Mix", "Shape", "Bake"])
    return tmp_path, rs, BookStore(tmp_path, rs), photos.PhotoStore(tmp_path), r["id"]


def test_store_resizes_turns_upright_and_dedupes(kit):
    _, _, _, ps, _ = kit
    a = ps.add(_jpeg())
    assert (a["w"], a["h"]) == (2400, 1600) and a["ext"] == "jpg"
    assert ps.add(_jpeg()) ["id"] == a["id"]              # same picture, one file
    up = ps.add(_jpeg(exif_rotate=True, color=(10, 200, 10)))
    assert up["h"] > up["w"]                               # phone photo stands upright
    assert ps.path(a["id"], thumb=True).name.endswith("-t.jpg")
    with pytest.raises(ValueError):
        ps.add(b"not an image")


def test_attach_edit_detach_and_steps_moving(kit):
    _, rs, _, ps, rid = kit
    r = rs.get(rid)
    dish = photos.attach(r, ps.add(_jpeg(color=(1, 2, 3))), caption="The crumb")
    shaped = photos.attach(r, ps.add(_jpeg(color=(4, 5, 6))), step=1)
    assert dish["step"] is None and shaped["step"] == 1
    with pytest.raises(ValueError):
        photos.attach(r, ps.add(_jpeg(color=(7, 8, 9))), step=7)
    photos.edit(r, shaped["id"], caption="Seam side down", position=0)
    assert r["photos"][0]["caption"] == "Seam side down"
    rs.update(rid, {"photos": r["photos"]})
    # the recipe loses steps: a photo of a step that's gone goes with the dish
    r = rs.update(rid, {"steps": ["Mix"]})
    assert [p["step"] for p in r["photos"]] == [None, None]
    assert photos.detach(r, dish["id"]) and len(r["photos"]) == 1


def test_package_markdown_and_print_carry_photos(kit, tmp_path_factory):
    data_dir, rs, bs, ps, rid = kit
    r = rs.get(rid)
    e = ps.add(_jpeg(color=(9, 9, 9)))
    photos.attach(r, e, caption="Golden", step=2)
    rs.update(rid, {"photos": r["photos"]})

    blob, _ = publish.export_package(rs, bs, recipe_ids=[rid])
    names = zipfile.ZipFile(io.BytesIO(blob)).namelist()
    assert f"photos/{e['id']}.jpg" in names

    other = tmp_path_factory.mktemp("friend")
    rs2 = RecipeStore(other)
    res = publish.import_package(rs2, BookStore(other, rs2), blob)
    assert res["photos"] == 1 and (other / "photos" / f"{e['id']}.jpg").exists()
    assert rs2.get(rid)["photos"][0]["caption"] == "Golden"

    md = publish.recipes_markdown(rs, [rid])
    assert f"![Golden](photos/{e['id']}.jpg)" in md
    data, name, mime = publish.markdown_bundle(md, [rs.get(rid)], rs, "loaf")
    assert name == "loaf-markdown.zip" and f"loaf/photos/{e['id']}.jpg" in zipfile.ZipFile(io.BytesIO(data)).namelist()

    page = publish.print_html("Loaf", [({"title": ""}, [rs.get(rid)])])
    assert f'src="/photos/{e["id"]}.jpg"' in page and "Golden" in page
    assert "data:image/jpeg;base64," in publish.embed_photos(page, data_dir / "photos")


def test_book_edition_keeps_its_own_photo_list(kit):
    _, rs, bs, ps, rid = kit
    r = rs.get(rid)
    photos.attach(r, ps.add(_jpeg(color=(50, 50, 50))))
    rs.update(rid, {"photos": r["photos"]})
    b = bs.create("Bread")
    bs.add_recipe(b["id"], rid)
    ed = bs.get_recipe(b["id"], rid)
    photos.detach(ed, ed["photos"][0]["id"])
    bs.update_recipe(b["id"], rid, {"photos": ed["photos"]})
    assert bs.get_recipe(b["id"], rid)["photos"] == [] and len(rs.get(rid)["photos"]) == 1
