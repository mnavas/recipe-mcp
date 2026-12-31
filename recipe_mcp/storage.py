"""Recipe storage: save, retrieve, search, edit and unit-convert recipes.

Recipes are stored as one JSON file per recipe under ``<data_dir>/recipes/``.
A recipe is a plain dict:

    {
      "id": "sourdough-loaf",
      "name": "Sourdough Loaf",
      "servings": 1,            # base yield (number of servings/loaves/...)
      "yield_unit": "loaf",     # optional label for the yield
      "ingredients": [{"name","amount","unit", "section"?}, ...],
      "steps": ["Mix...", "Rest...", ...],
      "step_sections": [{"title": "Dough", "start": 0}, ...],   # optional, see sections.py
      "notes": "", "tags": [], "source": "",
      "created_at": "...", "updated_at": "..."
    }
"""

from __future__ import annotations

import json
import re
import time
from pathlib import Path

from . import ingredients as ingredients_mod
from . import sections, times, units


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S")


def slugify(name: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", name.strip().lower()).strip("-")
    return s or "recipe"


def _validate_ingredients(items) -> list[dict]:
    items = sections.normalize_ingredients(items)
    if not isinstance(items, list) or not items:
        raise ValueError("ingredients must be a non-empty list of {name, amount, unit}")
    out = []
    for i, it in enumerate(items):
        if not isinstance(it, dict) or "name" not in it or "amount" not in it:
            raise ValueError(f"ingredient #{i + 1} needs at least name and amount")
        try:
            amount = float(it["amount"])
        except (TypeError, ValueError):
            raise ValueError(f"ingredient {it.get('name')!r} has a non-numeric amount")
        line = {"name": str(it["name"]), "amount": amount, "unit": str(it.get("unit", "g"))}
        m = it.get("measure")
        if m in ("weight", "volume"):          # how the cook wants it shown: weighed or by volume
            line["measure"] = m
        elif m not in (None, "", "auto"):
            raise ValueError(f"ingredient {it['name']!r}: measure must be weight, volume or auto")
        sec = sections.title(it.get("section"))
        if sec:                                # "Dough", "Filling"… (see sections.py)
            line["section"] = sec
        out.append(line)
    return out


class RecipeStore:
    def __init__(self, data_dir: str | Path):
        self.dir = Path(data_dir) / "recipes"
        self.dir.mkdir(parents=True, exist_ok=True)

    def _path(self, recipe_id: str) -> Path:
        return self.dir / f"{recipe_id}.json"

    # -- write ------------------------------------------------------------- #
    def save(self, name: str, ingredients: list[dict], *, steps: list | None = None,
             step_sections: list[dict] | None = None, servings: float = 1, yield_unit: str = "serving", notes: str = "",
             tags: list[str] | None = None, source: str = "",
             recipe_id: str | None = None, prep_minutes=None, total_minutes=None,
             prep_max_minutes=None, total_max_minutes=None) -> dict:
        """Create a new recipe or overwrite an existing one (by id)."""
        rid = recipe_id or slugify(name)
        existing = self.get(rid) if self._path(rid).exists() else None
        texts, secs = sections.normalize_steps(steps, step_sections)
        recipe = {
            "id": rid,
            "name": name,
            "servings": float(servings),
            "yield_unit": yield_unit,
            "ingredients": _validate_ingredients(ingredients),
            "steps": texts,
            **({"step_sections": secs} if secs else {}),
            "notes": notes,
            "tags": list(tags or []),
            "source": source,
            **times.clean({"prep_minutes": prep_minutes, "total_minutes": total_minutes,
                           "prep_max_minutes": prep_max_minutes, "total_max_minutes": total_max_minutes}),
            **({"icon": existing["icon"]} if existing and existing.get("icon") else {}),
            "created_at": existing["created_at"] if existing else _now(),
            "updated_at": _now(),
        }
        self._write(recipe)
        return recipe

    def update(self, recipe_id: str, patch: dict) -> dict:
        """Merge a partial update into a stored recipe."""
        recipe = self.get(recipe_id)
        patch = apply_patch_sections(recipe, patch)
        times.clean(recipe, patch)
        recipe.update(patch)
        if not recipe.get("step_sections"):
            recipe.pop("step_sections", None)
        if recipe.get("photos"):
            from . import photos
            recipe["photos"] = photos.clean(recipe["photos"], len(recipe.get("steps") or []))
        recipe["id"] = recipe_id
        recipe["updated_at"] = _now()
        self._write(recipe)
        return recipe

    def set_ingredient_unit(self, recipe_id: str, ingredient: str, new_unit: str,
                            section: str | None = None) -> dict:
        """Convert one ingredient's stored amount to a different unit and save.

        Works within weight, within volume, or across the two using the
        ingredient density table. `section` picks the line when the same
        ingredient is in two sections (salt in the dough and in the filling).
        """
        recipe = self.get(recipe_id)
        line = sections.find_ingredient(recipe["ingredients"], ingredient, section)
        line["amount"] = round(
            _convert_amount(line["name"], line["amount"], line["unit"], new_unit), 4)
        line["unit"] = new_unit
        recipe["updated_at"] = _now()
        self._write(recipe)
        return recipe

    def delete(self, recipe_id: str) -> bool:
        p = self._path(recipe_id)
        if p.exists():
            p.unlink()
            return True
        return False

    def _write(self, recipe: dict) -> None:
        tmp = self._path(recipe["id"]).with_suffix(".json.tmp")
        tmp.write_text(json.dumps(recipe, indent=2, ensure_ascii=False), encoding="utf-8")
        tmp.replace(self._path(recipe["id"]))

    # -- read -------------------------------------------------------------- #
    def get(self, recipe_id: str) -> dict:
        p = self._path(recipe_id)
        if not p.exists():
            raise ValueError(f"No recipe with id {recipe_id!r}. Use list_recipes to see ids.")
        return json.loads(p.read_text(encoding="utf-8"))

    def list(self) -> list[dict]:
        out = []
        for p in sorted(self.dir.glob("*.json")):
            try:
                r = json.loads(p.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                continue
            out.append({
                "id": r.get("id", p.stem),
                "name": r.get("name", p.stem),
                "servings": r.get("servings", 1),
                "yield_unit": r.get("yield_unit", "serving"),
                "tags": r.get("tags", []),
                "n_ingredients": len(r.get("ingredients", [])),
                "n_steps": len(r.get("steps", [])),
                **times.of(r),
            })
        return out

    def search(self, query: str) -> list[dict]:
        q = query.strip().lower()
        hits = []
        for summary in self.list():
            full = self.get(summary["id"])
            hay = " ".join([
                full.get("name", ""), " ".join(full.get("tags", [])),
                " ".join(i["name"] for i in full.get("ingredients", [])),
                full.get("notes", ""), full.get("source", ""),
            ]).lower()
            if q in hay:
                hits.append(summary)
        return hits


def apply_patch_sections(recipe: dict, patch: dict) -> dict:
    """Validate ingredients/steps in a patch and work out the step sections.

    Plain steps without step_sections keep the recipe's current step sections
    (fixing a typo shouldn't lose them); send step_sections (or sections inline)
    to change them, or step_sections: [] to remove them."""
    patch = dict(patch)
    if "ingredients" in patch:
        patch["ingredients"] = _validate_ingredients(patch["ingredients"])
    if "steps" in patch:
        texts, secs = sections.normalize_steps(
            patch["steps"], patch.get("step_sections", recipe.get("step_sections")))
        patch["steps"], patch["step_sections"] = texts, secs
    elif "step_sections" in patch:
        patch["step_sections"] = sections.clean_step_sections(
            patch["step_sections"], len(recipe.get("steps") or []))
    return patch


def _convert_amount(ingredient: str, amount: float, from_unit: str, to_unit: str) -> float:
    """Convert an amount between any weight/volume units for a named ingredient."""
    fw, tw = units.is_weight_unit(from_unit), units.is_weight_unit(to_unit)
    fv, tv = units.is_volume_unit(from_unit), units.is_volume_unit(to_unit)
    if fw and tw:
        return units.convert_weight(amount, from_unit, to_unit)
    if fv and tv:
        return units.convert_volume(amount, from_unit, to_unit)
    if fv and tw:  # volume -> weight
        return ingredients_mod.volume_to_weight(ingredient, amount, from_unit, to_unit)
    if fw and tv:  # weight -> volume
        return ingredients_mod.weight_to_volume(ingredient, amount, from_unit, to_unit)
    raise ValueError(f"Cannot convert {from_unit!r} to {to_unit!r}")
