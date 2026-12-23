# recipe-mcp — worked examples

Each tool is shown as a call with representative arguments and the shape of the
result. In an MCP client you invoke these by name; the examples below mirror the
Python signatures in [`recipe_mcp/server.py`](../recipe_mcp/server.py).

An **ingredient line** (used by the scaling tools) is always:

```json
{ "name": "flour", "amount": 500, "unit": "g" }
```

---

## Units

### `convert_weight(value, from_unit, to_unit)`
```python
convert_weight(2, "kg", "oz")
# → {"value": 2, "from": "kg", "to": "oz", "result": 70.548...}
```
Units: `mg g kg oz lb stone` (plus aliases like `gram`, `pound`). Case- and
space-insensitive.

### `convert_volume(value, from_unit, to_unit)`
```python
convert_volume(1, "cup", "ml")      # → 236.588
convert_volume(3, "tsp", "tbsp")    # → 1.0
```
Spoon/cup units are **US by default**. Use suffixes for variants:
`cup_metric` (250 ml), `tbsp_metric` (15 ml), `cup_imperial` (284.13 ml),
`floz_imperial`, `pint_imperial`.

### `list_units()`
Returns `{"weight": [...], "volume": [...]}` with every accepted name.

---

## Ingredient weight ⇄ volume

These use the bulk-density table in [`data/densities.json`](../data/densities.json)
(densities in **g/ml**).

### `ingredient_density(ingredient)`
```python
ingredient_density("table salt")
# → {"ingredient": "table salt", "density_g_per_ml": 1.22}
```

### `volume_to_weight(ingredient, value, volume_unit, weight_unit)`
```python
volume_to_weight("table salt", 1, "tbsp", "g")   # → ~18.0 g
volume_to_weight("all-purpose flour", 1, "cup", "g")  # → ~125 g
```

### `weight_to_volume(ingredient, value, weight_unit, volume_unit)`
```python
weight_to_volume("table salt", 1, "g", "ml")     # → ~0.82 ml
weight_to_volume("granulated sugar", 200, "g", "cup")  # → ~1.0 cup
```

### `list_ingredients()`
Returns every known ingredient with its density and a note (e.g. *"1 cup ~ 125 g"*).

---

## Temperature & oven

### `convert_temperature(value, from_unit, to_unit)`
```python
convert_temperature(180, "C", "F")   # → 356.0
convert_temperature(350, "F", "C")   # → 176.67
```
Units: `C` / `F` / `K` (also `°C`, `celsius`, `fahrenheit`, `kelvin`).

### `oven_temperature(value, unit="C")`
One call for everything an oven step needs:
```python
oven_temperature(200, "C")
# → {"celsius": 200, "fahrenheit": 392,
#    "gas_mark": {"gas_mark": "6", "celsius": 200, "fahrenheit": 400},
#    "fan_celsius": 180, "fan_fahrenheit": 356, "description": "moderately hot"}
```

### `gas_mark_to_temperature(mark, unit="C")` / `fan_oven(value, unit, to)`
```python
gas_mark_to_temperature("1/4")              # → 110 C
gas_mark_to_temperature(7, "F")             # → 425 F
fan_oven(180, "C", "fan")                   # → 160 C  (set a fan oven lower)
fan_oven(160, "C", "conventional")          # → 180 C
```

---

## Altitude & leavening

Defaults to the configured home altitude (`altitude_m` / `RECIPE_MCP_ALTITUDE_M`).

### `water_boiling_point(altitude=None, unit="m")`
```python
water_boiling_point(2850)        # ~Quito
# → {"boiling_point_c": 90.0, "boiling_point_f": 194.0,
#    "note": "boils well below 100 C — ... a pressure cooker restores ~100 C+ ..."}
```

### `altitude_baking_adjustments(altitude=None, ...)`
Pass whichever recipe amounts you have; each is adjusted with an explanation.
```python
altitude_baking_adjustments(2850, oven_temp=180, oven_unit="C",
                            baking_powder_tsp=2, sugar_cups=1.5,
                            liquid_cups=1, has_yeast=True)
# → band "6,500+ ft"; oven 180 -> 194 C; baking powder 2 -> 1.5 tsp;
#   sugar 1.5 -> 1.22 cup; liquid 1 -> 1.22 cup; + notes (check early, cut yeast ~25%)
```

### `convert_yeast(amount, from_type, to_type, unit="g")`
```python
convert_yeast(30, "fresh", "instant")       # → ~9.9 g
convert_yeast(7, "instant", "active dry")   # → ~8.5 g
```
Types: `fresh`, `active dry`, `instant` (by weight; fresh:dry:instant ≈ 1 : 0.4 : 0.33).

---

## Conditions & substitutions

### `convert_salt(amount, from_type, to_type, unit="tsp")`
```python
convert_salt(1, "table", "kosher diamond")   # → ~2.1 tsp (same saltiness)
convert_salt(1, "table", "kosher morton")    # → ~1.27 tsp
```
Types: table, fine sea, kosher (Diamond), kosher morton, coarse sea, flaky/maldon.
Equal weight = equal saltiness; the volume changes because crystals differ.

### `convert_gelatin(amount, from_type, to_type)`
```python
convert_gelatin(4, "sheet", "powder")   # → 8 g = ~2.58 tsp powder
convert_gelatin(8, "powder", "sheet")   # → 4 sheets  (amount in grams for powder)
```

### `scale_for_pan(from_pan, to_pan)`  ·  `scaling_caveats(factor)`
```python
scale_for_pan("round:20", "round:24")   # → area_factor 1.44 (multiply ingredients)
scale_for_pan("round:20", "rect:23x33") # → ~2.42x
scaling_caveats(2)   # notes: leavening/salt/time don't scale linearly
```

### `humidity_tip(humidity_percent)`  ·  `oven_calibration(...)`  ·  `pressure_cooker_time(...)`
```python
humidity_tip(80)                                   # → "humid": hold back liquid...
oven_calibration(set_temp=180, actual_temp=195, target_temp=180)
# → runs 15° hot; set the dial to 165 to get 180 inside
pressure_cooker_time(90, altitude=2850)            # 90 min conventional → ~41 min
```

---

## Countable items: count ↔ weight

A separate table gives the weight of **one piece** of countable ingredients, so
counts can be turned into grams (and recipes with eggs/cloves can be scaled by
weight). See [`data/item_weights.json`](../data/item_weights.json).

### `item_weight(item)` / `list_item_weights()`
```python
item_weight("egg")      # → {"item": "egg", "grams_each": 50}
```

### `count_to_weight(item, count, weight_unit)` / `weight_to_count(...)`
```python
count_to_weight("egg", 2)          # → 100 g
count_to_weight("garlic", 3)       # → 15 g  ("garlic clove" ≈ 5 g)
weight_to_count("potato", 340)     # → ~2 potatoes
```
Names are matched tolerantly: *"fresh basil"* → `basil`, *"red bell pepper"* →
`bell pepper`. These weights also feed `recipe_to_percentages`,
`bakers_percentages` and weight-based scaling, so a recipe listing "2 eggs"
still has a total weight. Units like `pinch`/`dash` count as ~0 g.

---

> **Accuracy note:** densities are *bulk / scooped* values tuned to common
> cooking charts, not laboratory material density. Granular ingredients vary with
> packing — treat them as close approximations. Add your own with a
> [densities override](CONFIGURATION.md#custom-ingredient-densities).

---

## Scaling, percentages & ratios

### `scale_recipe(ingredients_list, factor | from_yield + to_yield)`
```python
scale_recipe(
    [{"name": "flour", "amount": 300, "unit": "g"},
     {"name": "sugar", "amount": 150, "unit": "g"}],
    from_yield=8, to_yield=12)
# → {"factor": 1.5,
#    "ingredients": [{"name":"flour","amount":450.0,"unit":"g"},
#                    {"name":"sugar","amount":225.0,"unit":"g"}]}
```
`scale_recipe(lines, factor=0.5)` halves a batch. Units are preserved; amounts
are simply multiplied, so this works for any unit.

### `recipe_to_percentages(ingredients_list)`
Each ingredient as a share of total weight. Volume units are converted to grams
via density, so names must be known ingredients.
```python
recipe_to_percentages([
    {"name": "flour", "amount": 100, "unit": "g"},
    {"name": "water", "amount": 100, "unit": "g"}])
# → total_grams 200; flour 50%, water 50%
```

### `bakers_percentages(ingredients_list, flour_keyword="flour")`
Flour is 100%; every other ingredient is a percentage of total flour weight.
```python
bakers_percentages([
    {"name": "bread flour", "amount": 1000, "unit": "g"},
    {"name": "water",       "amount": 700,  "unit": "g"},
    {"name": "salt",        "amount": 20,   "unit": "g"},
    {"name": "yeast",       "amount": 7,    "unit": "g"}])
# → flour_grams 1000; water 70%, salt 2%, yeast 0.7%
```
Any ingredient whose name contains the `flour_keyword` counts toward flour
(so blends of two flours sum correctly). Change the keyword for non-flour bases.

### `apply_bakers_percentages(formula, flour_grams)`
The inverse: turn a formula into real weights for a chosen flour weight.
```python
apply_bakers_percentages(
    {"flour": 100, "water": 65, "salt": 2}, flour_grams=500)
# → water 325 g, salt 10 g, total 835 g
```

### `solve_ratio(parts, total | known_name + known_amount, unit="g")`
```python
solve_ratio({"flour": 3, "water": 2, "salt": 1}, total=600)
# → flour 300, water 200, salt 100

solve_ratio({"flour": 3, "water": 2}, known_name="flour", known_amount=450)
# → water 300  (flour fixed at 450)
```

---

## Local cooking assistant (Ollama)

### `assistant_health()`
```python
assistant_health()
# → {"reachable": true, "host": "http://localhost:11434",
#    "model": "llama3.2:latest", "model_available": true,
#    "installed_models": ["llama3.2:latest"]}
```

### `assistant_models()`
Lists the models installed in your local Ollama instance.

### `cooking_assistant(question, context?, model?, temperature?)`
```python
cooking_assistant("Why weigh flour instead of using cups?")
# → {"model": "llama3.2:latest", "answer": "Cup measures vary with how the
#    flour is packed; weighing in grams gives consistent results."}
```
Pass `context` to give the model recipe text to reason over, or override
`model`/`temperature` for a single call.

### `get_config()` / `set_config(...)`
```python
set_config(model="llama3.1", temperature=0.3, persist=True)
# updates this session and writes config.json
```

See [CONFIGURATION.md](CONFIGURATION.md) for all settings.

---

## Recipe storage

Recipes are stored as JSON under the [data directory](CONFIGURATION.md#data-directory).

### `save_recipe(name, ingredients_list, steps?, servings?, ...)`
```python
save_recipe(
    "Sourdough Loaf",
    [{"name": "bread flour", "amount": 500, "unit": "g"},
     {"name": "water",       "amount": 350, "unit": "g"},
     {"name": "salt",        "amount": 10,  "unit": "g"}],
    steps=["Autolyse", "Mix", "Bulk ferment", "Shape", "Bake"],
    servings=1, yield_unit="loaf", tags=["bread"])
# → stored recipe incl. "id": "sourdough-loaf"
```

### Recipes in parts: sections
Many recipes have their own ingredients and method for each part: dough and
filling, sauce and meat, cake and frosting. Give an ingredient a `section`, or put
a heading row in the list; it applies to the lines after it. Steps work the same
way. Ingredient sections and step sections don't have to match.
```python
save_recipe(
    "Empanadas",
    [{"section": "Dough"},
     {"name": "all-purpose flour", "amount": 500, "unit": "g"},
     {"name": "table salt",        "amount": 1,   "unit": "tsp"},
     {"section": "Filling"},
     {"name": "queso fresco",      "amount": 250, "unit": "g"},
     {"name": "table salt",        "amount": 0.5, "unit": "tsp"}],
    steps=[{"text": "Mix the dough", "section": "Dough"}, "Rest 30 min",
           {"text": "Crumble the cheese", "section": "Filling"},
           {"text": "Fill, seal and fry", "section": "Shape and fry"}],
    servings=12, yield_unit="empanada")
# stored as:
#   ingredients: [{"name": "all-purpose flour", ..., "section": "Dough"}, ...]
#   steps: ["Mix the dough", "Rest 30 min", "Crumble the cheese", "Fill, seal and fry"]
#   step_sections: [{"title": "Dough", "start": 0}, {"title": "Filling", "start": 2},
#                   {"title": "Shape and fry", "start": 3}]
```
Scaling, cook-along, printed books and Markdown keep the sections. Baker's % is
worked out only for the sections with flour. When the same ingredient is in two
sections, say which: `set_recipe_ingredient_unit("empanadas", "table salt", "g", section="Filling")`.
Editing plain steps keeps the step sections; send `step_sections` (or headings
inline) to change them, or `step_sections: []` to remove them.

### How long it takes: `prep_minutes`, `total_minutes`
Both optional estimates, in minutes. `prep_minutes` is hands-on work;
`total_minutes` is start to table, waiting included ("ready in"). Text works too.
```python
save_recipe("No-Knead Bread", [...], steps=[...], prep_minutes="15 min", total_minutes="18 h")
# stored as: "prep_minutes": 15, "total_minutes": 1080
update_recipe("no-knead-bread", {"total_minutes": "1 day"})   # 1440
update_recipe("no-knead-bread", {"prep_minutes": None})       # removes it
```
`list_recipes()` includes them, and `recipe_view` / printed books show
"Prep 15 min · Ready in 18 h". A recipe without them stays without them.

### `list_recipes()` / `search_recipes(query)` / `get_recipe(id)`
```python
search_recipes("bread")        # by name, tag, ingredient, note or source
get_recipe("sourdough-loaf")   # full recipe
```

### `update_recipe(recipe_id, patch)` / `delete_recipe(recipe_id)`
```python
update_recipe("pancakes", {"servings": 8, "notes": "doubled batch"})
update_recipe("pancakes", {"steps": ["Mix dry", "Mix wet", "Combine", "Cook"]})
delete_recipe("old-recipe")    # → {"deleted": true, "recipe_id": "old-recipe"}
```

### `set_recipe_ingredient_unit(recipe_id, ingredient, new_unit, section?)`
Change how an ingredient is stored, converting the amount (incl. weight↔volume):
```python
set_recipe_ingredient_unit("pancakes", "all-purpose flour", "g")
# 1 cup flour  ->  ~125 g, saved back to the recipe
```

### `scale_stored_recipe(recipe_id, servings? | target_weight_g? | factor?, save_as?)`
```python
scale_stored_recipe("sourdough-loaf", target_weight_g=1720)   # ~2x a 860 g dough
scale_stored_recipe("pancakes", servings=12, save_as="Pancakes (party)")
```

---

## Cooking sessions (cook-along)

A live, scaled walk-through of a recipe with step tracking.

### `start_cooking(recipe_id, servings? | target_weight_g? | factor?)`
```python
start_cooking("sourdough-loaf", target_weight_g=1720)
# → session_id, scaled ingredients, "current_step", "next_steps", progress "0/7"
```

### `cooking_status(session_id)` / `complete_step(session_id, step_index?)`
```python
complete_step(sid)            # marks the current step done, returns the next one
complete_step(sid, 3)         # mark a specific step (0-based) done
uncomplete_step(sid, 3)       # re-open it
```

### `rescale_cooking(session_id, ...)` / `log_cooking(session_id, note)`
```python
rescale_cooking(sid, factor=2)                 # decided to make a double batch
log_cooking(sid, "dough slack — added 15 g flour")
```

### `finish_cooking(session_id)` / `list_cooking_sessions(include_finished?)`
```python
list_cooking_sessions()       # active cooks and their progress
finish_cooking(sid)
```

---

## Measures and photos

Every tool here takes an optional `book_id` to change the book's copy instead of
your own recipe.

### `set_ingredient_measure(recipe_id, ingredient, measure)`
```python
set_ingredient_measure("sourdough-loaf", "bread flour", "volume")
# flour now shows in cups (US) or ml (metric); the stored 500 g doesn't change
set_ingredient_measure("sourdough-loaf", "bread flour", "auto")
# back to the default: liquids and spoonfuls by volume, the rest weighed
```

### `add_recipe_photo(recipe_id, image_path, caption?, step?)`
```python
add_recipe_photo("sourdough-loaf", "~/Pictures/loaf.jpg", caption="Out of the oven")
# a photo of the dish; the first one is the cover
add_recipe_photo("sourdough-loaf", "~/Pictures/shaped.jpg", step=5)
# goes with step 5 (counting from 1) and shows beside it, also in cook mode
```

### `list_recipe_photos` / `update_recipe_photo` / `remove_recipe_photo`
```python
list_recipe_photos("sourdough-loaf")             # id, caption, step for each
update_recipe_photo("sourdough-loaf", pid, step=0, position=1)
# move it to the dish and make it the cover
remove_recipe_photo("sourdough-loaf", pid)
```

---

## Writing a cookbook

A book keeps its **own copy** of each recipe, so editing for a publisher never
changes the family original.

### `create_book(title, ..., chapters?, units?, temperature?, guidelines?)`
```python
create_book("Bread at Altitude", author="A. Baker",
            chapters=["Starters", "Loaves"],
            units="metric+us", temperature="c+f",
            guidelines="Weights first. Oven in °C with °F in brackets.")
# → {"id": "bread-at-altitude", ...}
```
`units`: `as-written | metric | us | metric+us | us+metric`. `temperature`: `c | f | c+f`.

### `add_recipe_to_book` / `update_book_recipe` / `refresh_book_recipe`
```python
add_recipe_to_book("bread-at-altitude", "sourdough-loaf", chapter="Loaves")
update_book_recipe("bread-at-altitude", "sourdough-loaf",
    {"headnote": "The loaf I bake every Sunday.", "status": "edited",
     "editor_notes": "Check bake time at 2,850 m"})   # editor notes are never printed
refresh_book_recipe("bread-at-altitude", "sourdough-loaf")
# copy in the household recipe again after you changed it
```
`status`: `draft → edited → ready`.

### `export_book_markdown(book_id, path?)`
```python
export_book_markdown("bread-at-altitude", path="~/book.md")
# the manuscript in the house style; photos are written to photos/ beside it
```
For a PDF, use the Cookbook (*Export → PDF*) or
`recipe-mcp-cli export --book bread-at-altitude --format html --page a5 -o book.html`
and print it.

---

## Sharing

### `export_cookbook_package(path, book_id? | recipe_ids? | tag?, title?)`
```python
export_cookbook_package("~/bread.cookbook.zip", tag="bread")
export_cookbook_package("~/", book_id="bread-at-altitude")   # a folder: named for you
# → {"written": "...", "bytes": 1832211}  (recipes, photos and the book)
```

### `import_cookbook_package(path, on_conflict="copy", preview_only=False)`
```python
import_cookbook_package("~/friends.cookbook.zip", preview_only=True)
# what's inside, and which recipes you already have
import_cookbook_package("~/friends.cookbook.zip", on_conflict="skip")
```
`on_conflict`: `skip | replace | copy` (keep both).

