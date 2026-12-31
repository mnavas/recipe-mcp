"""Books: cookbooks you are writing, built from your household recipes.

A book lives in ``<data_dir>/books/<book_id>/``:

    book.json             title, subtitle, author, intro, chapters, house style
    recipes/<rid>.json    the book's own *edition* of each recipe

Adding a recipe to a book copies it, so editing it for a publisher (house
style, headnotes, tested amounts) never changes the household recipe it came
from. ``origin`` remembers where it came from so the edition can be refreshed.

Book editions carry a few extra fields on top of a normal recipe:

    origin, origin_updated_at   the household recipe it was copied from
    headnote                    the short introduction printed above the recipe
    status                      draft | edited | ready
    editor_notes                private notes, never exported
"""

from __future__ import annotations

import json
import re
import shutil
import time
from pathlib import Path

from . import times
from .storage import RecipeStore, apply_patch_sections, slugify

STATUSES = ("draft", "edited", "ready")
UNIT_STYLES = {
    "as-written": "As written",
    "metric": "Grams and millilitres",
    "us": "US cups and spoons",
    "metric+us": "Grams, with cups in brackets — 500 g (4 cups)",
    "us+metric": "Cups, with grams in brackets — 4 cups (500 g)",
}
DEFAULT_STYLE = {
    "units": "metric+us",
    "temperature": "c+f",          # c | f | c+f
    "guidelines": "",
}


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S")


def _write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp.replace(path)


class BookStore:
    def __init__(self, data_dir: str | Path, recipes: RecipeStore):
        self.dir = Path(data_dir) / "books"
        self.dir.mkdir(parents=True, exist_ok=True)
        self.recipes = recipes

    # -- paths
    def _book_dir(self, book_id: str) -> Path:
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", book_id or ""):
            raise ValueError(f"No book with id {book_id!r}. Use list_books to see ids.")
        return self.dir / book_id

    def _book_path(self, book_id: str) -> Path:
        return self._book_dir(book_id) / "book.json"

    def _recipe_path(self, book_id: str, rid: str) -> Path:
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", rid or ""):
            raise ValueError(f"No recipe {rid!r} in this book")
        return self._book_dir(book_id) / "recipes" / f"{rid}.json"

    # -- books
    def list(self) -> list[dict]:
        out = []
        for p in sorted(self.dir.glob("*/book.json")):
            try:
                b = json.loads(p.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            ids = [r for ch in b.get("chapters", []) for r in ch.get("recipes", [])]
            statuses = {s: 0 for s in STATUSES}
            for rid in ids:
                try:
                    statuses[self.get_recipe(b["id"], rid).get("status", "draft")] += 1
                except (ValueError, KeyError):
                    pass
            out.append({"id": b["id"], "title": b.get("title", b["id"]), "subtitle": b.get("subtitle", ""),
                        "author": b.get("author", ""), "n_recipes": len(ids),
                        "n_chapters": len(b.get("chapters", [])), "status": statuses,
                        "updated_at": b.get("updated_at", "")})
        return out

    def get(self, book_id: str) -> dict:
        p = self._book_path(book_id)
        if not p.exists():
            raise ValueError(f"No book with id {book_id!r}. Use list_books to see ids.")
        b = json.loads(p.read_text(encoding="utf-8"))
        b["style"] = {**DEFAULT_STYLE, **b.get("style", {})}
        return b

    def create(self, title: str, *, subtitle: str = "", author: str = "", intro: str = "",
               chapters: list[str] | None = None, style: dict | None = None) -> dict:
        title = title.strip()
        if not title:
            raise ValueError("Give the book a title")
        bid, n = slugify(title), 2
        while self._book_path(bid).exists():
            bid, n = f"{slugify(title)}-{n}", n + 1
        book = {"id": bid, "title": title, "subtitle": subtitle, "author": author, "intro": intro,
                "chapters": [{"title": c, "intro": "", "recipes": []} for c in (chapters or ["Recipes"])],
                "style": {**DEFAULT_STYLE, **(style or {})},
                "created_at": _now(), "updated_at": _now()}
        _write_json(self._book_path(bid), book)
        return book

    def update(self, book_id: str, patch: dict) -> dict:
        """Change title/subtitle/author/intro/style, or the chapters (titles, order, recipes)."""
        b = self.get(book_id)
        for k in ("title", "subtitle", "author", "intro"):
            if k in patch:
                b[k] = str(patch[k])
        if "style" in patch:
            st = {**b["style"], **(patch["style"] or {})}
            if st["units"] not in UNIT_STYLES:
                raise ValueError(f"units must be one of {', '.join(UNIT_STYLES)}")
            b["style"] = st
        if "chapters" in patch:
            known = {p.stem for p in (self._book_dir(book_id) / "recipes").glob("*.json")}
            chapters, seen = [], set()
            for ch in patch["chapters"]:
                rids = [r for r in ch.get("recipes", []) if r in known and r not in seen]
                seen.update(rids)
                chapters.append({"title": str(ch.get("title", "")).strip() or "Untitled chapter",
                                 "intro": str(ch.get("intro", "")), "recipes": rids})
            missing = [r for r in sorted(known) if r not in seen]
            if missing:                       # never lose a recipe by reordering
                if not chapters:
                    chapters.append({"title": "Recipes", "intro": "", "recipes": []})
                chapters[-1]["recipes"].extend(missing)
            b["chapters"] = chapters
        b["updated_at"] = _now()
        _write_json(self._book_path(book_id), b)
        return b

    def delete(self, book_id: str) -> bool:
        d = self._book_dir(book_id)
        if d.exists():
            shutil.rmtree(d)
            return True
        return False

    # -- editions
    def add_recipe(self, book_id: str, recipe_id: str, chapter: int | str | None = None) -> dict:
        """Copy a household recipe into the book (its own edition)."""
        b = self.get(book_id)
        src = self.recipes.get(recipe_id)
        rid = recipe_id
        if self._recipe_path(book_id, rid).exists():
            raise ValueError(f"“{src['name']}” is already in this book")
        ed = {**src, "id": rid, "origin": recipe_id, "origin_updated_at": src.get("updated_at"),
              "headnote": "", "status": "draft", "editor_notes": "", "updated_at": _now()}
        _write_json(self._recipe_path(book_id, rid), ed)
        idx = self._chapter_index(b, chapter)
        b["chapters"][idx]["recipes"].append(rid)
        b["updated_at"] = _now()
        _write_json(self._book_path(book_id), b)
        return ed

    def _chapter_index(self, b: dict, chapter) -> int:
        if not b["chapters"]:
            b["chapters"].append({"title": "Recipes", "intro": "", "recipes": []})
        if chapter is None or chapter == "":
            return len(b["chapters"]) - 1
        if isinstance(chapter, int) or str(chapter).isdigit():
            i = int(chapter)
            if not 0 <= i < len(b["chapters"]):
                raise ValueError(f"chapter {i} doesn't exist (0..{len(b['chapters']) - 1})")
            return i
        for i, ch in enumerate(b["chapters"]):
            if ch["title"].strip().lower() == str(chapter).strip().lower():
                return i
        b["chapters"].append({"title": str(chapter).strip(), "intro": "", "recipes": []})
        return len(b["chapters"]) - 1

    def remove_recipe(self, book_id: str, rid: str) -> bool:
        b = self.get(book_id)
        p = self._recipe_path(book_id, rid)
        existed = p.exists()
        if existed:
            p.unlink()
        for ch in b["chapters"]:
            ch["recipes"] = [r for r in ch["recipes"] if r != rid]
        b["updated_at"] = _now()
        _write_json(self._book_path(book_id), b)
        return existed

    def get_recipe(self, book_id: str, rid: str) -> dict:
        p = self._recipe_path(book_id, rid)
        if not p.exists():
            raise ValueError(f"No recipe {rid!r} in book {book_id!r}. Use get_book to see its recipes.")
        return json.loads(p.read_text(encoding="utf-8"))

    def update_recipe(self, book_id: str, rid: str, patch: dict) -> dict:
        """Edit the book's edition: any recipe field, plus headnote/status/editor_notes."""
        r = self.get_recipe(book_id, rid)
        patch = dict(patch)
        patch.pop("id", None)
        patch.pop("origin", None)
        patch = apply_patch_sections(r, patch)
        times.clean(r, patch)
        if "status" in patch and patch["status"] not in STATUSES:
            raise ValueError(f"status must be one of {', '.join(STATUSES)}")
        r.update(patch)
        if not r.get("icon"):
            r.pop("icon", None)
        if not r.get("step_sections"):
            r.pop("step_sections", None)
        if r.get("photos"):
            from . import photos
            r["photos"] = photos.clean(r["photos"], len(r.get("steps") or []))
        r["updated_at"] = _now()
        _write_json(self._recipe_path(book_id, rid), r)
        return r

    def refresh_from_origin(self, book_id: str, rid: str) -> dict:
        """Take the household recipe's current ingredients/steps/notes into the edition."""
        r = self.get_recipe(book_id, rid)
        src = self.recipes.get(r.get("origin") or rid)
        for k in ("name", "servings", "yield_unit", "ingredients", "steps", "notes", "tags", "source"):
            if k in src:
                r[k] = src[k]
        if src.get("step_sections"):
            r["step_sections"] = src["step_sections"]
        else:
            r.pop("step_sections", None)
        for f in times.FIELDS + tuple(times.MAX_OF.values()):
            if src.get(f):
                r[f] = src[f]
            else:
                r.pop(f, None)
        r["origin_updated_at"] = src.get("updated_at")
        r["status"] = "draft"
        r["updated_at"] = _now()
        _write_json(self._recipe_path(book_id, rid), r)
        return r

    def origin_changed(self, book_id: str, rid: str) -> bool:
        r = self.get_recipe(book_id, rid)
        try:
            src = self.recipes.get(r.get("origin") or rid)
        except ValueError:
            return False
        return bool(src.get("updated_at") and src.get("updated_at") != r.get("origin_updated_at"))

    def recipes_in_order(self, book_id: str) -> list[tuple[dict, list[dict]]]:
        b = self.get(book_id)
        out = []
        for ch in b["chapters"]:
            rs = []
            for rid in ch["recipes"]:
                try:
                    rs.append(self.get_recipe(book_id, rid))
                except ValueError:
                    pass
            out.append((ch, rs))
        return out
