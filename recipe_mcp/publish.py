"""Sharing and publishing: cookbook packages, Markdown and print-ready HTML.

* A **cookbook package** (``.cookbook.zip``) holds recipes as JSON, plus a book
  if one was exported. Anyone with recipe-mcp can import it.
* **Markdown** is the editable manuscript of a book (or a set of recipes).
* **Print HTML** is the same content laid out for paper; the browser turns it
  into a PDF ("Save as PDF").

House style (from the book) decides units and temperatures, so the exported
text is consistent even if recipes were written in different ways.
"""

from __future__ import annotations

import html
import io
import json
import re
import time
import zipfile
from pathlib import Path

from . import display, photos as photos_mod, sections, temperature, times
from .books import DEFAULT_STYLE, BookStore
from .storage import RecipeStore, slugify

FORMAT = "recipe-mcp-cookbook"
FORMAT_VERSION = 1


# ------------------------------------------------------------ house style
def amount_text(line: dict, units: str) -> str:
    """'500 g (4 ¼ cups) bread flour' etc. — one ingredient line in house style."""
    def one(mode):
        c = display.convert_line(line, mode)
        return f"{c['text_amount']} {c['text_unit']}".strip(), c
    if units in ("metric+us", "us+metric"):
        first, second = ("metric", "us") if units == "metric+us" else ("us", "metric")
        a, ca = one(first)
        b, cb = one(second)
        if b and b != a and (ca.get("unit") != cb.get("unit")):
            return f"{a} ({b})"
        return a
    a, _ = one(units if units in display.UNIT_MODES else "as-written")
    return a


_TEMP = re.compile(r"(\d{2,3})\s*(?:°|º|degrees?\s*)?\s*([CF])\b(?!\w)")


# "190C/375F" or "190 °C (375 °F)": one temperature written twice; keep the first
_TEMP_PAIR = re.compile(r"(\d{2,3})\s*(?:°|º)?\s*([CF])\b\s*(?:/|\(|or\s)\s*(\d{2,3})\s*(?:°|º)?\s*([CF])\b\)?")


def temps(text: str, style: str) -> str:
    """'245C' -> '245 °C (475 °F)' following the house style (c, f, c+f)."""
    text = _TEMP_PAIR.sub(lambda m: f"{m.group(1)} {m.group(2)}" if m.group(2).upper() != m.group(4).upper()
                          else m.group(0), text)
    def fix(m):
        v, u = float(m.group(1)), m.group(2).upper()
        c = v if u == "C" else temperature.convert_temperature(v, "F", "C")
        f = v if u == "F" else temperature.convert_temperature(v, "C", "F")
        rc = int(round(c / 5) * 5) if u == "F" else int(v)
        step = 25 if f >= 250 else 5          # oven dials go in 25 °F steps
        rf = int(round(f / step) * step) if u == "C" else int(v)
        if style == "f":
            return f"{rf} °F"
        if style == "c":
            return f"{rc} °C"
        return f"{rc} °C ({rf} °F)"
    return _TEMP.sub(fix, text)


def styled_recipe(r: dict, style: dict) -> dict:
    """A recipe ready for print: amounts and temperatures in house style."""
    st = {**DEFAULT_STYLE, **(style or {})}
    ings = []
    for line in r.get("ingredients", []):
        a = amount_text(line, st["units"])
        if (line.get("unit") or "").strip().lower() in ("to taste", "to_taste"):
            ings.append({"amount": "", "name": f"{line['name']}, to taste"})
        else:
            ings.append({"amount": a, "name": line["name"]})
        if line.get("section"):
            ings[-1]["section"] = line["section"]
    return {
        "id": r.get("id"), "name": r.get("name", ""), "headnote": r.get("headnote", ""),
        "makes": f"{display.number_text(float(r.get('servings') or 1))} "
                 f"{_plural(r.get('yield_unit') or 'serving', float(r.get('servings') or 1))}",
        "times": times.summary(r),
        "ingredients": ings,
        "steps": [temps(s, st["temperature"]) for s in r.get("steps", [])],
        "step_titles": sections.step_section_titles(len(r.get("steps") or []), r.get("step_sections")),
        "notes": temps(r.get("notes", ""), st["temperature"]),
        "source": r.get("source", ""), "tags": r.get("tags", []),
        "photos": photos_mod.clean(r.get("photos"), len(r.get("steps") or [])),
    }


def _photo_dir(recipes: RecipeStore) -> Path:
    return recipes.dir.parent / "photos"


def _photo_files(recipe_list) -> list[str]:
    """File names of every photo the recipes use, in order, once each."""
    seen = []
    for r in recipe_list:
        for ph in photos_mod.clean(r.get("photos"), len(r.get("steps") or [])):
            n = photos_mod.file_name(ph)
            if n not in seen:
                seen.append(n)
        n = photos_mod.icon_file(r.get("icon"))  # a picture icon travels with the recipe
        if n and n not in seen:
            seen.append(n)
    return seen


def _write_photos(z: zipfile.ZipFile, folder: Path, names: list[str], prefix: str = "photos/") -> int:
    n = 0
    for name in names:
        p = folder / name
        if p.exists():
            z.write(p, prefix + name)
            n += 1
    return n


def _plural(unit: str, n: float) -> str:
    if abs(n - 1) < 1e-9:
        return unit
    irr = {"loaf": "loaves", "leaf": "leaves", "serving": "servings", "batch": "batches"}
    if unit in irr:
        return irr[unit]
    if re.search(r"(s|x|ch|sh)$", unit):
        return unit
    return unit + "s"


# -------------------------------------------------------------- packages
def export_package(recipes: RecipeStore, books: BookStore, *, recipe_ids: list[str] | None = None,
                   book_id: str | None = None, title: str = "") -> tuple[bytes, str]:
    """A .cookbook.zip with recipes (and the book, if given). Returns (bytes, filename)."""
    buf = io.BytesIO()
    manifest = {"format": FORMAT, "version": FORMAT_VERSION, "exported_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
                "app": "recipe-mcp", "title": title, "recipes": [], "book": None}
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        if book_id:
            b = books.get(book_id)
            manifest["title"] = title or b["title"]
            manifest["book"] = b["id"]
            z.writestr(f"book/{b['id']}/book.json", json.dumps(b, indent=2, ensure_ascii=False))
            used = []
            for ch, rs in books.recipes_in_order(book_id):
                for r in rs:
                    z.writestr(f"book/{b['id']}/recipes/{r['id']}.json", json.dumps(r, indent=2, ensure_ascii=False))
                    manifest["recipes"].append(r["id"])
                    used.append(r)
            manifest["photos"] = _write_photos(z, _photo_dir(recipes), _photo_files(used))
            name = f"{b['id']}.cookbook.zip"
        else:
            ids = recipe_ids if recipe_ids is not None else [s["id"] for s in recipes.list()]
            used = []
            for rid in ids:
                r = recipes.get(rid)
                z.writestr(f"recipes/{rid}.json", json.dumps(r, indent=2, ensure_ascii=False))
                manifest["recipes"].append(rid)
                used.append(r)
            manifest["photos"] = _write_photos(z, _photo_dir(recipes), _photo_files(used))
            name = f"{slugify(title) if title else 'recipes'}.cookbook.zip"
        manifest["title"] = manifest["title"] or f"{len(manifest['recipes'])} recipes"
        z.writestr("manifest.json", json.dumps(manifest, indent=2, ensure_ascii=False))
        z.writestr("README.txt", "A cookbook package from recipe-mcp (https://github.com/mnavas/recipe-mcp).\n"
                                 "Import it in the Cookbook app (Import → Cookbook file) or with:\n"
                                 "  python -m recipe_mcp.cli import-package this-file.cookbook.zip\n"
                                 "Each recipe is a plain JSON file, readable without the app.\n")
    return buf.getvalue(), name


def _read_package(data: bytes) -> dict:
    """{'manifest', 'recipes': {rid: recipe}, 'book': book|None, 'book_recipes': {rid: recipe}}"""
    if data[:2] != b"PK":                              # a single recipe .json, or a list of them
        try:
            j = json.loads(data.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise ValueError("That isn't a cookbook package (.cookbook.zip) or a recipe .json file")
        items = j if isinstance(j, list) else j.get("recipes") if isinstance(j, dict) and "recipes" in j else [j]
        recs = {}
        for r in items:
            if not isinstance(r, dict) or "name" not in r or "ingredients" not in r:
                raise ValueError("The JSON doesn't look like a recipe (it needs name and ingredients)")
            recs[r.get("id") or slugify(r["name"])] = r
        return {"manifest": {"title": f"{len(recs)} recipe(s)"}, "recipes": recs, "book": None, "book_recipes": {},
                "photos": {}}
    try:
        z = zipfile.ZipFile(io.BytesIO(data))
    except zipfile.BadZipFile:
        raise ValueError("The file is damaged or isn't a cookbook package")
    with z:
        names = z.namelist()
        if any(n.startswith("/") or ".." in n.split("/") for n in names):
            raise ValueError("The package has unsafe file names")
        if sum(i.file_size for i in z.infolist()) > 300 * 1024 * 1024:
            raise ValueError("The package is too big")
        manifest = json.loads(z.read("manifest.json")) if "manifest.json" in names else {}
        if manifest and manifest.get("format") != FORMAT:
            raise ValueError("That zip isn't a recipe-mcp cookbook package")
        out = {"manifest": manifest, "recipes": {}, "book": None, "book_recipes": {}, "photos": {}}
        for n in names:
            parts = n.split("/")
            if parts[0] == "photos" and len(parts) == 2 and photos_mod.ID_RE.match(parts[1].rpartition(".")[0]):
                out["photos"][parts[1]] = z.read(n)
                continue
            if not n.endswith(".json") or n == "manifest.json":
                continue
            j = json.loads(z.read(n))
            parts = n.split("/")
            if parts[0] == "recipes" and len(parts) == 2:
                out["recipes"][Path(n).stem] = j
            elif parts[0] == "book" and parts[-1] == "book.json":
                out["book"] = j
            elif parts[0] == "book" and parts[-2] == "recipes":
                out["book_recipes"][Path(n).stem] = j
        return out


def preview_package(recipes: RecipeStore, books: BookStore, data: bytes) -> dict:
    """What importing would do, so the cook can decide about duplicates."""
    pkg = _read_package(data)
    have = {s["id"]: s for s in recipes.list()}
    rows = []
    for rid, r in pkg["recipes"].items():
        rows.append({"id": rid, "name": r.get("name", rid), "exists": rid in have,
                     "n_ingredients": len(r.get("ingredients", []))})
    book = None
    if pkg["book"]:
        b = pkg["book"]
        book = {"title": b.get("title"), "author": b.get("author", ""),
                "n_recipes": len(pkg["book_recipes"]), "n_chapters": len(b.get("chapters", [])),
                "exists": any(x["title"] == b.get("title") for x in books.list())}
    return {"title": pkg["manifest"].get("title", ""), "recipes": rows, "book": book,
            "photos": len(pkg["photos"])}


def import_package(recipes: RecipeStore, books: BookStore, data: bytes, *,
                   on_conflict: str = "copy", choices: dict[str, str] | None = None,
                   add_book_recipes_to_household: bool = False) -> dict:
    """Import a package. on_conflict (or per-recipe choices): skip | replace | copy."""
    pkg = _read_package(data)
    choices = choices or {}
    added, replaced, skipped = [], [], []
    if pkg["photos"]:
        store = photos_mod.PhotoStore(recipes.dir.parent)
        for name, blob in pkg["photos"].items():
            store.put_raw(name, blob)

    def put_household(rid: str, r: dict):
        mode = choices.get(rid, on_conflict)
        exists = (recipes.dir / f"{rid}.json").exists()
        if exists and mode == "skip":
            skipped.append(rid)
            return
        if exists and mode == "copy":
            base, n = rid, 2
            while (recipes.dir / f"{rid}.json").exists():
                rid, n = f"{base}-{n}", n + 1
            r = {**r, "name": f"{r['name']} (imported)"}
        clean = {k: v for k, v in r.items() if k not in ("origin", "origin_updated_at", "status",
                                                          "editor_notes", "headnote")}
        clean["id"] = rid
        clean.setdefault("created_at", time.strftime("%Y-%m-%dT%H:%M:%S"))
        clean["updated_at"] = time.strftime("%Y-%m-%dT%H:%M:%S")
        recipes._write(clean)
        (replaced if exists and mode == "replace" else added).append(rid)

    for rid, r in pkg["recipes"].items():
        put_household(slugify(rid), r)

    book_id = None
    if pkg["book"]:
        b = pkg["book"]
        title = b.get("title") or "Imported book"
        if any(x["title"] == title for x in books.list()):
            title = f"{title} (imported)"
        nb = books.create(title, subtitle=b.get("subtitle", ""),
                          author=b.get("author", ""), intro=b.get("intro", ""), chapters=[],
                          style=b.get("style"))
        book_id = nb["id"]
        bdir = books.dir / book_id / "recipes"
        bdir.mkdir(parents=True, exist_ok=True)
        for rid, r in pkg["book_recipes"].items():
            rid = slugify(rid)
            (bdir / f"{rid}.json").write_text(json.dumps({**r, "id": rid}, indent=2, ensure_ascii=False),
                                             encoding="utf-8")
            if add_book_recipes_to_household:
                put_household(rid, r)
        books.update(book_id, {"chapters": b.get("chapters", [])})
    return {"added": added, "replaced": replaced, "skipped": skipped, "book": book_id,
            "photos": len(pkg["photos"])}


# -------------------------------------------------------------- markdown
def _md_img(ph: dict, indent: str = "") -> list[str]:
    cap = ph["caption"].replace("]", ")").replace("[", "(")
    out = [f"{indent}![{cap}](photos/{photos_mod.file_name(ph)})"]
    if ph["caption"]:
        out.append(f"{indent}*{ph['caption']}*")
    return out


def _md_recipe(s: dict, level: int = 2) -> str:
    h = "#" * level
    out = [f"{h} {s['name']}", ""]
    dish = [p for p in s.get("photos", []) if p["step"] is None]
    if dish:
        out += _md_img(dish[0]) + [""]
    if s["headnote"]:
        out += [f"*{s['headnote'].strip()}*", ""]
    out += [f"**Makes** {s['makes']}" + (f" · {s['times']}" if s.get("times") else ""), "", f"{h}# Ingredients", ""]
    prev = None
    for i in s["ingredients"]:
        if i.get("section") != prev:
            out += (["", f"**{i['section']}**", ""] if i.get("section") else [""])
            prev = i.get("section")
        out.append(f"- {i['amount']} {i['name']}".replace("-  ", "- "))
    out += ["", f"{h}# Method", ""]
    titles = s.get("step_titles") or [None] * len(s["steps"])
    for n, st in enumerate(s["steps"], 1):
        if titles[n - 1] and (n == 1 or titles[n - 2] != titles[n - 1]):
            out += ([""] if n > 1 else []) + [f"**{titles[n - 1]}**", ""]
        out.append(f"{n}. {st}")
        for ph in (p for p in s.get("photos", []) if p["step"] == n - 1):
            out += [""] + _md_img(ph, "   ") + [""]
    if s["notes"].strip():
        out += ["", f"> {s['notes'].strip()}".replace("\n", "\n> ")]
    if len(dish) > 1:
        out += ["", f"{h}# Photos", ""]
        for ph in dish[1:]:
            out += _md_img(ph) + [""]
    if s["source"]:
        out += ["", f"*Source: {s['source']}*"]
    out.append("")
    return "\n".join(out)


def markdown_bundle(md: str, recipe_list, recipes: RecipeStore, name: str) -> tuple[bytes, str, str]:
    """The Markdown alone, or a zip of it with its photos/ folder when it has photos.
    Returns (bytes, filename, media type)."""
    names = _photo_files(recipe_list)
    if not names:
        return md.encode("utf-8"), f"{name}.md", "text/markdown; charset=utf-8"
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(f"{name}/{name}.md", md)
        _write_photos(z, _photo_dir(recipes), names, f"{name}/photos/")
    return buf.getvalue(), f"{name}-markdown.zip", "application/zip"


def write_markdown(md: str, recipe_list, recipes: RecipeStore, path: Path) -> dict:
    """Write Markdown to a file, with a photos/ folder beside it when it has photos."""
    path.write_text(md, encoding="utf-8")
    names = _photo_files(recipe_list)
    if names:
        dest = path.parent / "photos"
        dest.mkdir(exist_ok=True)
        import shutil
        for n in names:
            src = _photo_dir(recipes) / n
            if src.exists():
                shutil.copy2(src, dest / n)
    return {"written": str(path), "characters": len(md), "photos": len(names)}


def book_markdown(books: BookStore, book_id: str) -> str:
    b = books.get(book_id)
    out = [f"# {b['title']}"]
    if b.get("subtitle"):
        out.append(f"### {b['subtitle']}")
    if b.get("author"):
        out.append(f"\n*{b['author']}*")
    if b.get("intro", "").strip():
        out += ["", b["intro"].strip()]
    chapters = books.recipes_in_order(book_id)
    out += ["", "## Contents", ""]
    for ch, rs in chapters:
        out.append(f"- **{ch['title']}**")
        out += [f"  - {r['name']}" for r in rs]
    for ch, rs in chapters:
        out += ["", "---", "", f"# {ch['title']}", ""]
        if ch.get("intro", "").strip():
            out += [ch["intro"].strip(), ""]
        for r in rs:
            out.append(_md_recipe(styled_recipe(r, b["style"]), 2))
    return "\n".join(out).strip() + "\n"


def recipes_markdown(recipes: RecipeStore, ids: list[str], *, title: str = "My recipes",
                     units: str = "as-written") -> str:
    style = {**DEFAULT_STYLE, "units": units, "temperature": "c+f"}
    out = [f"# {title}", ""]
    for rid in ids:
        out.append(_md_recipe(styled_recipe(recipes.get(rid), style), 2))
    return "\n".join(out).strip() + "\n"


# ------------------------------------------------------------- print HTML
def print_html(title: str, sections: list[tuple[dict, list[dict]]], *, subtitle: str = "",
               author: str = "", intro: str = "", style: dict | None = None,
               page: str = "A5", cover: bool | None = None, contents: bool | None = None) -> str:
    """A print-ready book. Open it in a browser and choose Save as PDF.

    cover / contents: print the title page and the contents page. None means
    "only when there is more than one recipe", so one recipe prints on its own."""
    e = html.escape
    many = sum(len(rs) for _, rs in sections) > 1
    cover = many if cover is None else cover
    contents = many if contents is None else contents
    st = {**DEFAULT_STYLE, **(style or {})}
    toc, body = [], []
    for ci, (ch, rs) in enumerate(sections):
        if len(sections) > 1 or ch.get("title") not in (None, "", "Recipes"):
            body.append(f'<section class="chapter"><h1>{e(ch["title"])}</h1>'
                        f'{"<p class=lead>" + e(ch.get("intro", "")) + "</p>" if ch.get("intro") else ""}</section>')
            toc.append(f'<li class="ch">{e(ch["title"])}</li>')
        for r in rs:
            s = styled_recipe(r, st)
            toc.append(f'<li><a href="#r-{e(s["id"] or "")}">{e(s["name"])}</a></li>')
            ings, prev = "", None
            for i in s["ingredients"]:
                if i.get("section") != prev:
                    ings += f'<li class="sec">{e(i["section"])}</li>' if i.get("section") else '<li class="sec gap"></li>'
                    prev = i.get("section")
                ings += f'<li><b>{e(i["amount"])}</b> {e(i["name"])}</li>'
            titles = s["step_titles"]
            def fig(ph, cls):
                cap = f"<figcaption>{e(ph['caption'])}</figcaption>" if ph["caption"] else ""
                return (f'<figure class="{cls}"><img src="/photos/{photos_mod.file_name(ph)}" '
                        f'alt="{e(ph["caption"])}">{cap}</figure>')
            dish = [p for p in s["photos"] if p["step"] is None]
            steps = "".join(
                (f'<li class="sec" value="{i + 1}">{e(titles[i])}</li>'
                 if titles[i] and (i == 0 or titles[i - 1] != titles[i]) else "")
                + f'<li value="{i + 1}">{e(x)}{"".join(fig(p, "stepfig") for p in s["photos"] if p["step"] == i)}</li>'
                for i, x in enumerate(s["steps"]))
            body.append(f'''<article class="recipe" id="r-{e(s["id"] or "")}">
  {fig(dish[0], "hero") if dish else ""}
  <h2>{e(s["name"])}</h2>
  {f'<p class="head">{e(s["headnote"])}</p>' if s["headnote"] else ""}
  <p class="makes">Makes {e(s["makes"])}{f' · {e(s["times"])}' if s.get("times") else ""}</p>
  <div class="cols"><ul class="ings">{ings}</ul><ol class="steps">{steps}</ol></div>
  {f'<p class="notes">{e(s["notes"])}</p>' if s["notes"].strip() else ""}
  {f'<div class="more">{"".join(fig(p, "small") for p in dish[1:])}</div>' if len(dish) > 1 else ""}
  {f'<p class="src">{e(s["source"])}</p>' if s["source"] else ""}
</article>''')
    size = {"A5": "A5", "A4": "A4", "letter": "letter", "6x9": "6in 9in"}.get(page, "A5")
    return f"""<!doctype html><html><head><meta charset="utf-8"><title>{e(title)}</title>
<style>
@font-face {{ font-family: Fraunces; src: url(/static/fonts/fraunces.woff2); font-weight: 100 900; }}
@font-face {{ font-family: Fraunces; src: url(/static/fonts/fraunces-italic.woff2); font-style: italic; font-weight: 100 900; }}
@font-face {{ font-family: Inter; src: url(/static/fonts/inter.woff2); font-weight: 100 900; }}
@page {{ size: {size}; margin: 16mm 14mm 18mm; @bottom-center {{ content: counter(page); font: 9pt Inter; color: #8a7a66; }} }}
* {{ box-sizing: border-box; }}
body {{ font: 10.5pt/1.5 Inter, sans-serif; color: #2A211B; margin: 0; }}
h1, h2 {{ font-family: Fraunces, Georgia, serif; font-weight: 600; letter-spacing: -.01em; }}
.cover {{ height: 92vh; display: flex; flex-direction: column; justify-content: center; text-align: center; break-after: page; }}
.cover h1 {{ font-size: 34pt; margin: 0 0 8px; font-variation-settings: "SOFT" 50, "WONK" 1; }}
.cover .sub {{ font: italic 14pt Fraunces, serif; color: #6b5b48; }}
.cover .by {{ margin-top: 30px; letter-spacing: .12em; text-transform: uppercase; font-size: 9pt; color: #8a7a66; }}
.intro {{ break-after: page; font: 11.5pt/1.65 Fraunces, serif; white-space: pre-wrap; }}
.toc {{ break-after: page; }} .toc h1 {{ font-size: 20pt; }}
.toc ul {{ list-style: none; padding: 0; columns: 1; }} .toc li {{ padding: 2px 0; }}
.toc li.ch {{ font: 600 12pt Fraunces, serif; margin-top: 10px; }} .toc a {{ color: inherit; text-decoration: none; }}
.chapter {{ break-before: page; break-after: page; height: 80vh; display: flex; flex-direction: column; justify-content: center; }}
.chapter h1 {{ font-size: 28pt; margin: 0; }} .lead {{ font: italic 12pt Fraunces, serif; color: #6b5b48; }}
.recipe, .chapter {{ break-before: page; }} main > :first-child {{ break-before: auto !important; }}
.recipe h2 {{ font-size: 21pt; margin: 0 0 6px; line-height: 1.1; }}
.head {{ font: italic 11pt/1.55 Fraunces, serif; color: #4a3d33; margin: 0 0 6px; }}
.makes {{ font-size: 9pt; letter-spacing: .1em; text-transform: uppercase; color: #C9700C; margin: 0 0 12px; }}
.recipe h2, .head, .makes, .hero {{ break-after: avoid; }}
.cols {{ display: flow-root; }}
.ings {{ float: left; width: 38%; list-style: none; padding: 0; margin: 0; font-size: 9.8pt; }}
.ings li {{ padding: 3px 0; border-bottom: .5pt solid #e7dcc8; break-inside: avoid; }}
.ings b {{ font-weight: 650; }}
.steps {{ margin: 0 0 0 calc(38% + 7mm); padding-left: 16px; }} .steps li {{ margin: 0 0 7px; break-inside: avoid; }}
li.sec {{ list-style: none; margin: 10px 0 4px -16px !important; font: 600 9.5pt Fraunces, serif; color: #8a4b08;
          letter-spacing: .02em; break-after: avoid; }}
.ings li.sec {{ margin-left: 0 !important; }} .ings li.sec:first-child {{ margin-top: 0 !important; }}
li.sec.gap {{ margin: 4px 0 !important; }} li.sec.gap:first-child {{ display: none; }}
.steps li::marker {{ font: 600 11pt Fraunces, serif; color: #C9700C; }}
.notes {{ margin-top: 10px; padding: 8px 10px; background: #FBF4E7; border-left: 2.5pt solid #E08A1E; font-size: 9.5pt; white-space: pre-wrap; }}
figure {{ margin: 0; break-inside: avoid; }}
figure img {{ display: block; width: 100%; object-fit: cover; border-radius: 2mm; }}
figcaption {{ font: italic 8.5pt/1.4 Fraunces, serif; color: #6b5b48; margin-top: 3px; }}
.hero {{ margin: 0 0 6mm; }} .hero img {{ max-height: 72mm; }}
.stepfig {{ margin: 5px 0 2px; max-width: 55%; }} .stepfig img {{ max-height: 42mm; }}
.more {{ display: grid; grid-template-columns: 1fr 1fr; gap: 4mm; margin-top: 8px; }} .more img {{ height: 36mm; }}
.src {{ font-size: 8.5pt; color: #8a7a66; font-style: italic; break-before: avoid; }}
.notes {{ break-before: avoid; }}
.bar {{ position: sticky; top: 0; background: #2A211B; color: #FAF5EA; padding: 10px 16px; display: flex; gap: 12px; align-items: center;
  font: 14px Inter, sans-serif; }}
.bar button {{ font: 600 14px Inter; padding: 8px 14px; border-radius: 9px; border: 0; background: #F0A040; color: #2B1605; cursor: pointer; }}
.bar span {{ opacity: .75; flex: 1; }}
@media screen {{ body {{ background: #EDE5D6; }} main {{ max-width: 148mm; margin: 20px auto; background: #fff; padding: 16mm 14mm;
  box-shadow: 0 10px 30px rgba(0,0,0,.12); }} .recipe, .chapter, .toc, .intro {{ margin-bottom: 18mm; }}
  .cover, .chapter {{ height: auto; padding: 30mm 0; }} }}
@media print {{ .bar {{ display: none; }} }}
</style></head><body>
<div class="bar"><span>Print preview · choose <b>Save as PDF</b> as the printer to get a PDF</span>
<button onclick="print()">Print or save as PDF</button></div>
<main>
{f"""<section class="cover"><h1>{e(title)}</h1>{f'<div class="sub">{e(subtitle)}</div>' if subtitle else ""}
{f'<div class="by">{e(author)}</div>' if author else ""}</section>""" if cover else ""}
{f'<section class="intro">{e(intro)}</section>' if cover and intro.strip() else ""}
{f'<section class="toc"><h1>Contents</h1><ul>{"".join(toc)}</ul></section>' if contents else ""}
{"".join(body)}
</main></body></html>"""


FONTS = Path(__file__).resolve().parent / "web" / "static" / "fonts"


def embed_fonts(page: str) -> str:
    """Make a print page standalone: put the fonts inside it (for files saved to disk)."""
    import base64
    for f in ("fraunces.woff2", "fraunces-italic.woff2", "inter.woff2"):
        p = FONTS / f
        if p.exists():
            uri = "data:font/woff2;base64," + base64.b64encode(p.read_bytes()).decode()
            page = page.replace(f"/static/fonts/{f}", uri)
    return page


def embed_photos(page: str, folder: Path) -> str:
    """Put the photos inside a print page saved to disk, so it works on its own."""
    import base64

    def one(m):
        p = folder / m.group(1)
        if not p.exists():
            return m.group(0)
        kind = "png" if p.suffix == ".png" else "webp" if p.suffix == ".webp" else "jpeg"
        return f'src="data:image/{kind};base64,{base64.b64encode(p.read_bytes()).decode()}"'
    return re.sub(r'src="/photos/([0-9a-f]{16}\.(?:jpg|png|webp))"', one, page)


def book_print_html(books: BookStore, book_id: str, page: str = "A5", *,
                    cover: bool | None = True, contents: bool | None = True) -> str:
    b = books.get(book_id)
    return print_html(b["title"], books.recipes_in_order(book_id), subtitle=b.get("subtitle", ""),
                      author=b.get("author", ""), intro=b.get("intro", ""), style=b["style"], page=page,
                      cover=cover, contents=contents)
