"""MCP server exposing recipe conversion, scaling and the Ollama assistant.

Run with:  python -m recipe_mcp         (stdio transport)
"""

from __future__ import annotations

from typing import Any

from mcp.server.mcpserver import MCPServer

from pathlib import Path

from . import (altitude, assistant, books, conditions, config, display, photos, cooking, ingredients,
               items, pans, publish, salt, scaling, sections, storage, temperature, times, units, yeast)

mcp = MCPServer("recipe-mcp")

# Load config and apply any override tables once at import time.
_CFG = config.load_config()
if _CFG.densities_override:
    try:
        ingredients.load_overrides(_CFG.densities_override)
    except OSError:
        pass
if _CFG.item_weights_override:
    try:
        items.load_overrides(_CFG.item_weights_override)
    except OSError:
        pass

# Recipe store + cooking sessions, persisted under the data dir.
_RECIPES = storage.RecipeStore(_CFG.resolved_data_dir())
_COOKING = cooking.CookingStore(_CFG.resolved_data_dir(), _RECIPES)
_BOOKS = books.BookStore(_CFG.resolved_data_dir(), _RECIPES)
_PHOTOS = photos.PhotoStore(_CFG.resolved_data_dir())

# Module alias so the `altitude` tool parameter doesn't shadow the module.
_ALT = altitude


# --------------------------------------------------------------------------- #
# Units
# --------------------------------------------------------------------------- #
@mcp.tool()
def convert_weight(value: float, from_unit: str, to_unit: str) -> dict:
    """Convert a mass between weight units (mg, g, kg, oz, lb, stone)."""
    result = units.convert_weight(value, from_unit, to_unit)
    return {"value": value, "from": from_unit, "to": to_unit, "result": result}


@mcp.tool()
def convert_volume(value: float, from_unit: str, to_unit: str) -> dict:
    """Convert a volume between volume units (ml, l, cup, tbsp, tsp, fl oz, ...).

    Spoon/cup units are US by default; use *_metric or *_imperial for variants.
    """
    result = units.convert_volume(value, from_unit, to_unit)
    return {"value": value, "from": from_unit, "to": to_unit, "result": result}


@mcp.tool()
def list_units() -> dict:
    """List all supported weight and volume unit names."""
    return units.list_units()


# --------------------------------------------------------------------------- #
# Ingredients: weight <-> volume via density
# --------------------------------------------------------------------------- #
@mcp.tool()
def list_ingredients() -> list[dict]:
    """List known ingredients with their bulk density (g/ml) and notes."""
    return ingredients.list_ingredients()


@mcp.tool()
def ingredient_density(ingredient: str) -> dict:
    """Bulk density (g/ml) of a cooking ingredient, e.g. 'table salt'."""
    d = ingredients.get_density(ingredient)
    return {"ingredient": ingredient, "density_g_per_ml": d}


@mcp.tool()
def weight_to_volume(ingredient: str, value: float, weight_unit: str = "g",
                     volume_unit: str = "ml") -> dict:
    """Volume occupied by a given weight of an ingredient (e.g. 10 g salt -> ml)."""
    result = ingredients.weight_to_volume(ingredient, value, weight_unit, volume_unit)
    return {"ingredient": ingredient, "input": f"{value} {weight_unit}",
            "result": result, "unit": volume_unit}


@mcp.tool()
def volume_to_weight(ingredient: str, value: float, volume_unit: str = "ml",
                     weight_unit: str = "g") -> dict:
    """Weight of a given volume of an ingredient (e.g. 1 tbsp salt -> g)."""
    result = ingredients.volume_to_weight(ingredient, value, volume_unit, weight_unit)
    return {"ingredient": ingredient, "input": f"{value} {volume_unit}",
            "result": result, "unit": weight_unit}


# --------------------------------------------------------------------------- #
# Altitude & leavening
# --------------------------------------------------------------------------- #
def _altitude_or_default(altitude, unit):
    if altitude is None:
        return _CFG.altitude_m, "m"
    return altitude, unit


@mcp.tool()
def water_boiling_point(altitude: float | None = None, unit: str = "m") -> dict:
    """Boiling point of water at an altitude (defaults to the configured home altitude).

    Explains why boiled/simmered foods take longer and when a pressure cooker helps.
    """
    alt, u = _altitude_or_default(altitude, unit)
    return _ALT.boiling_point(alt, u)


@mcp.tool()
def altitude_baking_adjustments(altitude: float | None = None, unit: str = "m",
                                oven_temp: float | None = None, oven_unit: str = "C",
                                baking_powder_tsp: float | None = None,
                                baking_soda_tsp: float | None = None,
                                sugar_cups: float | None = None,
                                liquid_cups: float | None = None,
                                has_yeast: bool = False) -> dict:
    """High-altitude baking adjustments (oven temp, leavening, sugar, liquid).

    Altitude defaults to the configured home altitude. Pass whichever recipe
    amounts you have and each is adjusted, with explanatory notes.
    """
    alt, u = _altitude_or_default(altitude, unit)
    return _ALT.baking_adjustments(
        alt, u, oven_temp=oven_temp, oven_unit=oven_unit,
        baking_powder_tsp=baking_powder_tsp, baking_soda_tsp=baking_soda_tsp,
        sugar_cups=sugar_cups, liquid_cups=liquid_cups, has_yeast=has_yeast)


@mcp.tool()
def convert_yeast(amount: float, from_type: str, to_type: str, unit: str = "g") -> dict:
    """Convert between yeast types: fresh, active dry, instant (default grams)."""
    result = yeast.convert_yeast(amount, from_type, to_type, unit)
    return {"amount": amount, "from": from_type, "to": to_type,
            "result": round(result, 3), "unit": unit}


@mcp.tool()
def pressure_cooker_time(conventional_minutes: float, altitude: float | None = None,
                         unit: str = "m") -> dict:
    """Estimate pressure-cooker time from a conventional simmer/boil time.

    Altitude (defaults to the configured home altitude) slightly increases it.
    """
    alt, u = _altitude_or_default(altitude, unit)
    return conditions.pressure_cooker_time(conventional_minutes, _ALT.to_metres(alt, u))


# --------------------------------------------------------------------------- #
# Substitutions & conditions
# --------------------------------------------------------------------------- #
@mcp.tool()
def convert_salt(amount: float, from_type: str, to_type: str, unit: str = "tsp") -> dict:
    """Swap one salt type for another keeping saltiness equal (e.g. table → kosher).

    Types: table, fine sea, kosher (Diamond), kosher morton, coarse sea, flaky/maldon.
    """
    return salt.convert_salt(amount, from_type, to_type, unit)


@mcp.tool()
def convert_gelatin(amount: float, from_type: str, to_type: str) -> dict:
    """Convert gelatin between sheets and powder. from/to: 'sheet' or 'powder'.

    `amount` is a sheet count for sheets, or grams for powder (1 sheet ≈ 2 g).
    """
    return conditions.convert_gelatin(amount, from_type, to_type)


@mcp.tool()
def humidity_tip(humidity_percent: float | None = None) -> dict:
    """Dough/batter advice for the day's relative humidity."""
    return conditions.humidity_tip(humidity_percent)


@mcp.tool()
def oven_calibration(set_temp: float, actual_temp: float, target_temp: float,
                     unit: str = "C") -> dict:
    """Given your oven's measured error, the dial setting to hit a target temp."""
    return conditions.oven_calibration(set_temp, actual_temp, target_temp, unit)


# --------------------------------------------------------------------------- #
# Pan scaling
# --------------------------------------------------------------------------- #
@mcp.tool()
def scale_for_pan(from_pan: str, to_pan: str) -> dict:
    """Scale factor to move a recipe between pan sizes by surface area.

    Pan specs in cm: 'round:23', 'square:20', 'rect:23x33'.
    """
    return pans.scale_for_pan(from_pan, to_pan)


@mcp.tool()
def scaling_caveats(factor: float) -> dict:
    """What doesn't scale linearly when multiplying a recipe (leavening, salt, time)."""
    return scaling.scaling_caveats(factor)


# --------------------------------------------------------------------------- #
# Temperature & oven
# --------------------------------------------------------------------------- #
@mcp.tool()
def convert_temperature(value: float, from_unit: str, to_unit: str) -> dict:
    """Convert a temperature between C, F and K."""
    result = temperature.convert_temperature(value, from_unit, to_unit)
    return {"value": value, "from": from_unit, "to": to_unit, "result": round(result, 2)}


@mcp.tool()
def oven_temperature(value: float, unit: str = "C") -> dict:
    """Full oven breakdown for a (conventional) temperature.

    Returns Celsius, Fahrenheit, the nearest UK gas mark, the fan-oven
    equivalent, and a description (moderate, hot, ...).
    """
    return temperature.oven(value, unit)


@mcp.tool()
def gas_mark_to_temperature(mark: str, unit: str = "C") -> dict:
    """Oven temperature for a UK gas mark (accepts 4, '1/4', '1/2')."""
    c = temperature.gas_mark_to_celsius(mark)
    return {"gas_mark": mark, "result": round(temperature.from_celsius(c, unit), 1),
            "unit": unit.upper().lstrip("°")}


@mcp.tool()
def fan_oven(value: float, unit: str = "C", to: str = "fan") -> dict:
    """Convert between conventional and fan-oven temperatures.

    `to="fan"` lowers by ~20 C (set a fan oven cooler); `to="conventional"`
    raises by ~20 C.
    """
    result = temperature.fan_adjust(value, unit, to)
    return {"value": value, "unit": unit.upper().lstrip("°"), "to": to,
            "result": round(result, 1)}


# --------------------------------------------------------------------------- #
# Countable items: count <-> weight
# --------------------------------------------------------------------------- #
@mcp.tool()
def list_item_weights() -> list[dict]:
    """List countable ingredients and the weight (g) of one piece."""
    return items.list_items()


@mcp.tool()
def item_weight(item: str) -> dict:
    """Weight of one piece of a countable ingredient (e.g. 1 egg ≈ 50 g)."""
    return {"item": item, "grams_each": items.grams_each(item)}


@mcp.tool()
def count_to_weight(item: str, count: float, weight_unit: str = "g") -> dict:
    """Weight of a number of pieces (e.g. 2 eggs -> grams)."""
    result = items.count_to_weight(item, count, weight_unit)
    return {"item": item, "count": count, "result": result, "unit": weight_unit}


@mcp.tool()
def weight_to_count(item: str, value: float, weight_unit: str = "g") -> dict:
    """How many pieces a weight corresponds to (e.g. 250 g potato -> ~1.5)."""
    result = items.weight_to_count(item, value, weight_unit)
    return {"item": item, "input": f"{value} {weight_unit}", "pieces": result}


# --------------------------------------------------------------------------- #
# Scaling / percentages / ratios
# --------------------------------------------------------------------------- #
@mcp.tool()
def scale_recipe(ingredients_list: list[dict[str, Any]],
                 factor: float | None = None,
                 from_yield: float | None = None,
                 to_yield: float | None = None) -> dict:
    """Rescale a recipe. Each item: {name, amount, unit}.

    Provide `factor`, or both `from_yield` and `to_yield` (e.g. 8 -> 12 servings).
    """
    return scaling.scale_recipe(ingredients_list, factor=factor,
                                from_yield=from_yield, to_yield=to_yield)


@mcp.tool()
def recipe_to_percentages(ingredients_list: list[dict[str, Any]]) -> dict:
    """Express each ingredient as a percentage of total weight.

    Each item: {name, amount, unit}. Volume units are converted to weight
    using the ingredient density table, so names must be known ingredients.
    """
    return scaling.to_percentages(ingredients_list)


@mcp.tool()
def bakers_percentages(ingredients_list: list[dict[str, Any]],
                       flour_keyword: str = "flour") -> dict:
    """Compute baker's percentages (total flour = 100%). Each item: {name, amount, unit}."""
    return scaling.bakers_percentages(ingredients_list, flour_keyword)


@mcp.tool()
def apply_bakers_percentages(formula: dict[str, float], flour_grams: float) -> dict:
    """Turn a baker's % formula (name -> percent, flour=100) into weights for a flour weight."""
    return scaling.apply_bakers_percentages(formula, flour_grams)


@mcp.tool()
def solve_ratio(parts: dict[str, float], total: float | None = None,
                known_name: str | None = None, known_amount: float | None = None,
                unit: str = "g") -> dict:
    """Scale a ratio (e.g. {'flour':3,'water':2,'salt':1}) to amounts.

    Provide `total`, or a known component (`known_name` + `known_amount`).
    """
    return scaling.solve_ratio(parts, total=total, known_name=known_name,
                               known_amount=known_amount, unit=unit)


# --------------------------------------------------------------------------- #
# Recipe storage
# --------------------------------------------------------------------------- #
@mcp.tool()
def save_recipe(name: str, ingredients_list: list[dict[str, Any]],
                steps: list[Any] | None = None, servings: float = 1,
                yield_unit: str = "serving", notes: str = "",
                tags: list[str] | None = None, source: str = "",
                recipe_id: str | None = None,
                step_sections: list[dict[str, Any]] | None = None,
                prep_minutes: Any = None, total_minutes: Any = None) -> dict:
    """Save a recipe (or overwrite one with the same id).

    Each ingredient: {name, amount, unit}. `servings` is the base yield used
    later for scaling. Returns the stored recipe including its `id`.

    Sections, for recipes made of parts (dough + filling, sauce + meat): give an
    ingredient a "section" ("Dough"), or put a heading row {"section": "Filling"}
    in the list and it applies to the lines after it. Steps can be written
    {"text": "...", "section": "Filling"} or with heading rows the same way; they
    are stored as plain text plus step_sections [{title, start (0-based)}].
    Ingredient and step sections are independent.

    Times are optional estimates: `prep_minutes` is hands-on work, `total_minutes`
    is start to table, waiting included ("ready in"). Minutes, or text like
    "1 h 30" / "45 min".
    """
    return _RECIPES.save(name, ingredients_list, steps=steps, step_sections=step_sections,
                         servings=servings,
                         yield_unit=yield_unit, notes=notes, tags=tags,
                         source=source, recipe_id=recipe_id,
                         prep_minutes=prep_minutes, total_minutes=total_minutes)


@mcp.tool()
def get_recipe(recipe_id: str) -> dict:
    """Retrieve a stored recipe by id (ingredients, steps, notes)."""
    return _RECIPES.get(recipe_id)


@mcp.tool()
def list_recipes() -> list[dict]:
    """List stored recipes (id, name, servings, tags, counts)."""
    return _RECIPES.list()


@mcp.tool()
def search_recipes(query: str) -> list[dict]:
    """Find stored recipes by name, tag, ingredient, note or source."""
    return _RECIPES.search(query)


@mcp.tool()
def delete_recipe(recipe_id: str) -> dict:
    """Delete a stored recipe."""
    return {"deleted": _RECIPES.delete(recipe_id), "recipe_id": recipe_id}


@mcp.tool()
def update_recipe(recipe_id: str, patch: dict[str, Any]) -> dict:
    """Patch fields of a stored recipe (name, ingredients, steps, notes, tags,
    prep_minutes, total_minutes...). A time set to null or 0 removes it.

    Sections work as in save_recipe. Plain steps keep the current step_sections;
    send step_sections (or sections inline in steps) to change them, [] to remove."""
    return _RECIPES.update(recipe_id, patch)


@mcp.tool()
def set_ingredient_measure(recipe_id: str, ingredient: str, measure: str,
                           book_id: str | None = None, section: str | None = None) -> dict:
    """Choose how one ingredient is shown: "weight" (weighed: g / oz), "volume" (ml,
    spoons, cups) or "auto" (liquids and spoonfuls by volume, the rest by weight in
    metric, dry goods by the cup in US). The stored amount doesn't change; the Cookbook,
    cook mode and printed books follow the choice. book_id: the book's edition.
    section: which one, when the ingredient is in two sections (salt in Dough and Filling)."""
    r = _BOOKS.get_recipe(book_id, recipe_id) if book_id else _RECIPES.get(recipe_id)
    line = sections.find_ingredient(r["ingredients"], ingredient, section)
    if measure in ("weight", "volume"):
        line["measure"] = measure
    elif measure in ("auto", "", None):
        line.pop("measure", None)
    else:
        raise ValueError("measure must be weight, volume or auto")
    patch = {"ingredients": r["ingredients"]}
    saved = _BOOKS.update_recipe(book_id, recipe_id, patch) if book_id else _RECIPES.update(recipe_id, patch)
    return {"ingredient": line["name"], "measure": measure,
            "shown": {m: " ".join(x for x in (display.convert_line(line, m)["text_amount"],
                                              display.convert_line(line, m)["text_unit"]) if x)
                      for m in ("metric", "us")},
            "updated_at": saved["updated_at"]}


@mcp.tool()
def set_recipe_ingredient_unit(recipe_id: str, ingredient: str, new_unit: str,
                               section: str | None = None) -> dict:
    """Change the stored unit of one ingredient, converting its amount.

    Handles weight↔weight, volume↔volume, and weight↔volume (via density).
    section: which one, when the ingredient is in two sections.
    """
    return _RECIPES.set_ingredient_unit(recipe_id, ingredient, new_unit, section=section)


@mcp.tool()
def scale_stored_recipe(recipe_id: str, servings: float | None = None,
                        target_weight_g: float | None = None,
                        factor: float | None = None,
                        save_as: str | None = None) -> dict:
    """Scale a stored recipe to a target servings, total weight, or factor.

    Returns the scaled ingredients. If `save_as` is given, stores the result as
    a new recipe with that name.
    """
    recipe = _RECIPES.get(recipe_id)
    f, target = cooking._resolve_factor(recipe, servings, target_weight_g, factor)
    scaled = scaling.scale_recipe(recipe["ingredients"], factor=f)
    result = {"recipe_id": recipe_id, "name": recipe["name"], "scale": {"factor": round(f, 6), **target},
              "ingredients": scaled["ingredients"], "steps": recipe.get("steps", []),
              **({"step_sections": recipe["step_sections"]} if recipe.get("step_sections") else {})}
    if save_as:
        saved = _RECIPES.save(save_as, scaled["ingredients"], steps=recipe.get("steps"),
                              step_sections=recipe.get("step_sections"),
                              servings=target.get("servings", recipe.get("servings", 1)),
                              yield_unit=recipe.get("yield_unit", "serving"),
                              notes=f"Scaled from {recipe['name']} (×{round(f, 3)})",
                              tags=recipe.get("tags"), source=recipe.get("source", ""),
                              **times.of(recipe))
        result["saved_recipe_id"] = saved["id"]
    return result


# --------------------------------------------------------------------------- #
# Cooking sessions (cook-along)
# --------------------------------------------------------------------------- #
@mcp.tool()
def start_cooking(recipe_id: str, servings: float | None = None,
                  target_weight_g: float | None = None,
                  factor: float | None = None) -> dict:
    """Begin cooking a stored recipe, scaled to your batch.

    Scales ingredients to `servings`, `target_weight_g`, or `factor` (default 1×),
    initialises step tracking, and returns the first step plus scaled ingredients.
    """
    return _COOKING.start(recipe_id, servings=servings,
                          target_weight_g=target_weight_g, factor=factor)


@mcp.tool()
def cooking_status(session_id: str) -> dict:
    """Current state of a cook: scaled ingredients, what's done, and what's next."""
    return _COOKING.status(session_id)


@mcp.tool()
def complete_step(session_id: str, step_index: int | None = None) -> dict:
    """Mark a step done (defaults to the current step) and return what's next."""
    return _COOKING.complete_step(session_id, step_index)


@mcp.tool()
def uncomplete_step(session_id: str, step_index: int) -> dict:
    """Re-open a previously completed step (0-based index)."""
    return _COOKING.uncomplete_step(session_id, step_index)


@mcp.tool()
def rescale_cooking(session_id: str, servings: float | None = None,
                    target_weight_g: float | None = None,
                    factor: float | None = None) -> dict:
    """Re-scale an in-progress cook (e.g. decide to make more) keeping step progress."""
    return _COOKING.rescale(session_id, servings=servings,
                            target_weight_g=target_weight_g, factor=factor)


@mcp.tool()
def log_cooking(session_id: str, note: str) -> dict:
    """Add a timestamped note to a cook (e.g. 'dough felt dry, added 10 g water')."""
    return _COOKING.log(session_id, note)


@mcp.tool()
def finish_cooking(session_id: str) -> dict:
    """Mark a cooking session finished."""
    return _COOKING.finish(session_id)


@mcp.tool()
def list_cooking_sessions(include_finished: bool = False) -> list[dict]:
    """List cooking sessions and their progress."""
    return _COOKING.list(include_finished)


# --------------------------------------------------------------------------- #
# Ollama cooking assistant
# --------------------------------------------------------------------------- #
@mcp.tool()
def cooking_assistant(question: str, context: str | None = None,
                      model: str | None = None,
                      temperature: float | None = None) -> dict:
    """Ask the local Ollama cooking assistant a question.

    Optionally override the model or temperature for this one call.
    """
    answer = assistant.ask(_CFG, question, context=context, model=model,
                           temperature=temperature)
    return {"model": model or _CFG.model, "answer": answer}


@mcp.tool()
def assistant_models() -> dict:
    """List models installed in the local Ollama instance."""
    return {"host": _CFG.ollama_host, "models": assistant.list_models(_CFG)}


@mcp.tool()
def assistant_health() -> dict:
    """Check that Ollama is reachable and the configured model is installed."""
    return assistant.health(_CFG)


@mcp.tool()
def get_config() -> dict:
    """Show the current server configuration (model, host, temperature, ...)."""
    from dataclasses import asdict
    return asdict(_CFG)


@mcp.tool()
def set_config(model: str | None = None, ollama_host: str | None = None,
               temperature: float | None = None,
               system_prompt: str | None = None, persist: bool = False) -> dict:
    """Update assistant settings for this session (optionally persist to config.json)."""
    if model is not None:
        _CFG.model = model
    if ollama_host is not None:
        _CFG.ollama_host = ollama_host
    if temperature is not None:
        _CFG.temperature = temperature
    if system_prompt is not None:
        _CFG.system_prompt = system_prompt
    saved = config.save_config(_CFG) if persist else None
    from dataclasses import asdict
    return {"config": asdict(_CFG), "saved_to": saved}


# --------------------------------------------------------------------------- #
# Books (cookbooks being written) and sharing
# --------------------------------------------------------------------------- #
@mcp.tool()
def list_books() -> list[dict]:
    """List the cookbooks being written, with how many recipes are draft/edited/ready."""
    return _BOOKS.list()


@mcp.tool()
def get_book(book_id: str) -> dict:
    """A book: title, author, intro, house style and its chapters with recipe ids/names/status.

    Book recipes are the book's own *editions*: edit them with update_book_recipe,
    never with update_recipe (that changes the household recipe instead).
    """
    b = _BOOKS.get(book_id)
    for ch in b["chapters"]:
        rows = []
        for rid in ch["recipes"]:
            try:
                r = _BOOKS.get_recipe(book_id, rid)
                rows.append({"id": rid, "name": r["name"], "status": r.get("status", "draft"),
                             "household_changed_since": _BOOKS.origin_changed(book_id, rid)})
            except ValueError:
                pass
        ch["recipes"] = rows
    b["units_styles"] = books.UNIT_STYLES
    return b


@mcp.tool()
def create_book(title: str, subtitle: str = "", author: str = "", intro: str = "",
                chapters: list[str] | None = None, units: str = "metric+us",
                temperature: str = "c+f", guidelines: str = "") -> dict:
    """Start a cookbook. units: as-written | metric | us | metric+us | us+metric.
    temperature: c | f | c+f. guidelines: the publisher's house-style notes."""
    return _BOOKS.create(title, subtitle=subtitle, author=author, intro=intro, chapters=chapters,
                         style={"units": units, "temperature": temperature, "guidelines": guidelines})


@mcp.tool()
def update_book(book_id: str, title: str | None = None, subtitle: str | None = None,
                author: str | None = None, intro: str | None = None,
                style: dict[str, Any] | None = None,
                chapters: list[dict[str, Any]] | None = None) -> dict:
    """Change a book's details, house style ({units, temperature, guidelines}) or chapters.

    chapters is the full list in order: [{title, intro, recipes: [recipe ids]}]. Recipes
    left out are kept at the end of the last chapter, never dropped.
    """
    patch = {k: v for k, v in {"title": title, "subtitle": subtitle, "author": author,
                               "intro": intro, "style": style, "chapters": chapters}.items()
             if v is not None}
    return _BOOKS.update(book_id, patch)


@mcp.tool()
def add_recipe_to_book(book_id: str, recipe_id: str, chapter: str | None = None) -> dict:
    """Copy a household recipe into a book as the book's own edition.
    chapter: a chapter title (made if new) or index; default the last chapter."""
    return _BOOKS.add_recipe(book_id, recipe_id, chapter)


@mcp.tool()
def remove_recipe_from_book(book_id: str, recipe_id: str) -> dict:
    """Take a recipe out of a book (the household recipe stays)."""
    return {"removed": _BOOKS.remove_recipe(book_id, recipe_id)}


@mcp.tool()
def get_book_recipe(book_id: str, recipe_id: str) -> dict:
    """The book's edition of a recipe, including headnote, status and editor_notes."""
    return _BOOKS.get_recipe(book_id, recipe_id)


@mcp.tool()
def update_book_recipe(book_id: str, recipe_id: str, patch: dict[str, Any]) -> dict:
    """Edit the book's edition of a recipe (not the household one).

    patch may set any recipe field (name, servings, yield_unit, ingredients, steps,
    notes, tags, source) plus headnote, status (draft | edited | ready) and
    editor_notes (private, never printed).
    """
    return _BOOKS.update_recipe(book_id, recipe_id, patch)


@mcp.tool()
def refresh_book_recipe(book_id: str, recipe_id: str) -> dict:
    """Replace the edition's ingredients/steps/notes with the household recipe's current
    ones (headnote kept, status back to draft)."""
    return _BOOKS.refresh_from_origin(book_id, recipe_id)


@mcp.tool()
def export_book_markdown(book_id: str, path: str | None = None) -> dict:
    """The book as Markdown in its house style. Writes it to `path` if given."""
    md = publish.book_markdown(_BOOKS, book_id)
    if path:
        used = [r for _, rs in _BOOKS.recipes_in_order(book_id) for r in rs]
        return publish.write_markdown(md, used, _RECIPES, Path(path).expanduser())
    return {"markdown": md}


@mcp.tool()
def export_cookbook_package(path: str, book_id: str | None = None,
                            recipe_ids: list[str] | None = None, tag: str | None = None,
                            title: str = "") -> dict:
    """Write a shareable .cookbook.zip: a book, chosen recipes, recipes with a tag, or all."""
    ids = recipe_ids
    if tag and not book_id:
        ids = [r["id"] for r in _RECIPES.list() if tag.lower() in [t.lower() for t in r["tags"]]]
    data, name = publish.export_package(_RECIPES, _BOOKS, recipe_ids=ids, book_id=book_id, title=title)
    out = Path(path).expanduser()
    if out.is_dir():
        out = out / name
    out.write_bytes(data)
    return {"written": str(out), "bytes": len(data)}


@mcp.tool()
def import_cookbook_package(path: str, on_conflict: str = "copy", preview_only: bool = False) -> dict:
    """Import a .cookbook.zip (or recipe .json). on_conflict for recipes you already
    have: skip | replace | copy (keep both). preview_only shows what would happen."""
    data = Path(path).expanduser().read_bytes()
    if preview_only:
        return publish.preview_package(_RECIPES, _BOOKS, data)
    if on_conflict not in ("skip", "replace", "copy"):
        raise ValueError("on_conflict must be skip, replace or copy")
    return publish.import_package(_RECIPES, _BOOKS, data, on_conflict=on_conflict)


# -- photos -----------------------------------------------------------------------

def _photo_target(recipe_id: str, book_id: str | None):
    if book_id:
        return _BOOKS.get_recipe(book_id, recipe_id), lambda r: _BOOKS.update_recipe(book_id, recipe_id, {"photos": r["photos"]})
    return _RECIPES.get(recipe_id), lambda r: _RECIPES.update(recipe_id, {"photos": r["photos"]})


def _step_arg(step: int | None):
    """1-based step from the caller → stored 0-based; 0 or None means the dish."""
    return None if not step else int(step) - 1


@mcp.tool()
def list_recipe_photos(recipe_id: str, book_id: str | None = None) -> dict:
    """The photos of a recipe (or of a book's edition): what each shows and its caption."""
    r, _ = _photo_target(recipe_id, book_id)
    return {"recipe": r["name"], "photos": photos.describe(r)}


@mcp.tool()
def add_recipe_photo(recipe_id: str, image_path: str, caption: str = "", step: int | None = None,
                     book_id: str | None = None) -> dict:
    """Add a photo from a file on this computer to a recipe.

    step: the step it shows, counting from 1; leave out (or 0) for a photo of the dish.
    caption: optional text shown with it. book_id: add to the book's edition instead.
    """
    r, save = _photo_target(recipe_id, book_id)
    entry = _PHOTOS.add_file(image_path)
    new = photos.attach(r, entry, caption=caption, step=_step_arg(step))
    save(r)
    return {"added": new, "photos": photos.describe(r)}


@mcp.tool()
def update_recipe_photo(recipe_id: str, photo_id: str, caption: str | None = None,
                        step: int | None = None, position: int | None = None,
                        book_id: str | None = None) -> dict:
    """Change a photo's caption, the step it goes with (counting from 1; 0 = the dish),
    or its position among the photos (counting from 1)."""
    r, save = _photo_target(recipe_id, book_id)
    ph = photos.edit(r, photo_id, caption=caption,
                     step="keep" if step is None else _step_arg(step),
                     position=None if position is None else int(position) - 1)
    save(r)
    return {"photo": ph, "photos": photos.describe(r)}


@mcp.tool()
def remove_recipe_photo(recipe_id: str, photo_id: str, book_id: str | None = None) -> dict:
    """Take a photo off a recipe (the image file stays, so this can be undone)."""
    r, save = _photo_target(recipe_id, book_id)
    if not photos.detach(r, photo_id):
        raise ValueError(f"No photo {photo_id!r} in this recipe")
    save(r)
    return {"removed": photo_id, "photos": photos.describe(r)}


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
