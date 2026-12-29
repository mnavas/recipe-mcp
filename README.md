# recipe-mcp

A local [MCP](https://modelcontextprotocol.io) server for the kitchen, and a
**Cookbook** web app on top of it.

![The Cookbook: a recipe scaled and shown in cups, with Ask Claude beside it](docs/screenshots/cookbook-recipe.jpg)

The server gives any MCP client (Claude Desktop, Claude Code, etc.) tools to:

- **Convert units** — weight (mg/g/kg/oz/lb/stone) and volume (ml/l/cup/tbsp/tsp/fl oz, US + metric + imperial).
- **Convert weight ↔ volume per ingredient** — using a bulk-density table, so "how many grams is 1 tbsp of table salt?" or "how much volume is 1 g of salt?" are answerable when your scale isn't precise to the gram.
- **Convert counts ↔ weight** — a piece-weight table (1 egg ≈ 50 g, 1 garlic clove ≈ 5 g) so "2 eggs" has a weight, and recipes with countable items can still be scaled by total weight.
- **Temperature & oven** — °C/°F/°K conversion, UK gas marks, fan-oven adjustment, and a one-stop oven breakdown (e.g. 180 °C → 356 °F, gas 4, fan 160 °C, "moderate").
- **Altitude** — water's boiling point at your elevation (why things boil cooler and take longer), high-altitude baking adjustments (leavening, sugar, liquid, oven temp), and yeast-type conversion (fresh ↔ active dry ↔ instant).
- **Conditions & substitutions** — salt-type swaps (table ↔ kosher ↔ flaky, equal saltiness), gelatin sheets ↔ powder, pan-size scaling by area, scaling caveats (what doesn't scale linearly), humidity tips, pressure-cooker timing, and oven-calibration offset.
- **Scale recipes** — by a factor or by changing the yield (e.g. 8 → 12 servings).
- **Percentages & ratios** — ingredient-as-%-of-total, **baker's percentages** (flour = 100%), and solving ratios like 3:2:1.
- **Store & retrieve recipes** — save recipes, search them, adjust servings/target weight, and even change an ingredient's stored unit.
- **Cook along** — start a cooking session from a recipe, scaled to your batch; the assistant tracks what's done and what's next, step by step.
- **Write a cookbook** — gather recipes into a book with chapters. Each book keeps its own edited copy of every recipe (headnote, status draft → edited → ready, editor notes) and a house style (units, temperatures, guidelines), so your family recipes stay as they are.
- **Share and publish** — export recipes or a book as a `.cookbook.zip` package anyone with recipe-mcp can import, as Markdown for an editor, or as a print-ready PDF.
- **Ask a local cooking assistant** — backed by [Ollama](https://ollama.com) running on your machine (default model `llama3.2:latest`).

Everything runs locally. The assistant never leaves your computer.

## Install

```bash
cd recipe-mcp
python3 -m venv .venv && . .venv/bin/activate
pip install -e .          # or: pip install -r requirements.txt
```

Make sure Ollama is running and has a model:

```bash
ollama serve &            # usually already running as a service
ollama pull llama3.2       # or any model you like
```

## The Cookbook (web app)

**Windows 10 or 11**

1. [Download the ZIP](https://github.com/mnavas/recipe-mcp/archive/refs/heads/main.zip), right-click it, choose **Extract All**, and put the folder where it can stay.
2. Double-click **install.bat**. If Windows says it protected your PC, click **More info**, then **Run anyway**.
3. Open **Cookbook** from the Start menu.

**Mac**

In Terminal:

```bash
curl -fsSL https://github.com/mnavas/recipe-mcp/archive/main.tar.gz | tar xz && bash recipe-mcp-main/install.command
```

Then press ⌘ Space, type **Cookbook** and press Return.

**Linux**

```bash
git clone https://github.com/mnavas/recipe-mcp.git
cd recipe-mcp
./install-desktop.sh
```

On Windows and Mac the installer brings its own Python and keeps everything inside
this folder (`.tools` and `.venv`). To update, do the same steps again. To take the icon away,
run `install.bat --remove` or `bash install.command --remove`; then delete the folder.
The Cookbook keeps running in the background; open **Stop Cookbook** to stop it.

On Mac and Linux you can also use the command:

```bash
./cookbook                # opens http://localhost:8765
./cookbook serve          # run in this terminal; prints a link for your phone too
./cookbook stop
```

The first run sets up `.venv` if it's missing. If your collection is empty, it
also adds the seventeen example recipes and a demo book, *Bread at Altitude*.

**Your own recipes stay out of git.** They live in `~/.local/share/recipe-mcp`
(or wherever `RECIPE_MCP_DATA_DIR` points), not in this folder. When you're ready
to start your own, use *Settings → Examples → Remove examples*. That takes out the
examples you haven't changed and the demo book, with Undo. Examples you edited
count as yours and stay. A new version's new examples arrive at the next start,
once, unless you removed the examples. When a new version of the app improves an example,
your copy is updated at the next start only if you never changed it. Photos you
added stay.

### Updating to a new version

```bash
cd recipe-mcp
./cookbook stop          # if it's running
git pull
./cookbook               # installs anything new the version needs, then opens it
```

Your recipes, books, photos and cooking sessions aren't touched: they're in
`~/.local/share/recipe-mcp`, outside this folder, and the update never changes a
recipe you wrote or an example you edited. On that first start:

- examples you never changed get the improved versions (and their times),
- examples added since you set up arrive once, unless you removed the examples
  (and one you delete later doesn't come back),
- recipes you deleted stay deleted.

Restart your MCP client (Claude Desktop, Claude Code) too, so it picks up the new
tools. For an extra safety copy first:
`cp -r ~/.local/share/recipe-mcp ~/recipe-mcp-backup`.

- **Browse and edit.** Search, a readable recipe page, inline editing
  with autosave. Paste a whole ingredient list and it's split into rows.
  Deleting can be undone. Tags group your recipes: the home page shows every
  group as a tile, and the sidebar folds the long tail behind "+N more".
- **Recipes in parts.** Dough and filling, sauce and meat: *Add section* in the
  editor gives each part its own heading, for ingredients and for steps.
  Scaling, cook mode, printed books and Claude keep them; baker's % covers
  only the dough.
- **Fix it in place.** Forgot an ingredient or a step? The + between two rows
  puts one right there.
- **How long it takes.** Optional *Prep* and *Ready in* times ("20 min", "1 h 30")
  on the recipe page, the cards, and printed books.
- **Scale and convert live.** ½× 2× 3×, by servings or by total weight. Switch
  between *As written*, *Metric* and *US*. Each ingredient is shown the way it's
  usually measured (water in ml or cups, flour weighed), and you can tap an amount
  to weigh it or measure it by volume instead. That choice is saved with the
  recipe. Also baker's % for breads, and altitude notes for your home altitude.
- **Cook mode.** Big type, one step at a time, tick off ingredients. Timers
  come from the step text ("rest 30 min" → ⏱ 30:00) and keep running while
  you move around. Works on a phone or tablet over your Wi-Fi: open the 📱
  button for a QR code.
- **Ask Claude.** A side panel runs [Claude Code](https://claude.com/claude-code)
  with only this server's tools. It knows which recipe or book you're on:
  "make this for 6", "convert to cups and save it", "write a headnote".
  Changes appear on the page as they happen, and each one has **Undo**.
  Requires `claude` on your PATH and a signed-in account. Everything else works
  without it.
- **Photos.** Add photos of the dish or of a step, each with a caption or none.
  The first photo of the dish becomes the cover. Step photos appear in cook mode,
  and all photos go into the PDF, the Markdown and shared packages. On a phone,
  take them straight from the camera.
- **Print just what you want.** *Print or save as PDF…* in a recipe's ⋯ menu
  prints that one recipe on its own: no title page, no contents. From the
  export dialog, choose any recipes with a search and tick boxes, and turn the
  title page and the contents on or off. Each recipe starts on a new page.
- **Import.** Paste text or a link and Claude turns it into a recipe you check
  before saving. Or drop in a `.cookbook.zip` from someone else: you see what's
  inside, and for each recipe that clashes you choose skip, replace or keep both.
- **Books, for writing a cookbook.** Chapters, drag to reorder, a status for
  each recipe, a banner when the family original has changed since you copied
  it, and a house style that "As printed" shows you. Export the book as PDF
  (A5 · 6×9 in · A4 · Letter, with cover and contents), Markdown, or a package.

![A book being written: chapters, status per recipe, house style and export](docs/screenshots/cookbook-book.jpg)

The phone link carries a private key, so other devices on your network can't
open the Cookbook without it. *Settings → New phone link* replaces the key.
`--local` keeps it on this computer only.

**You don't need the web app.** Everything it does goes through the same
core as the MCP server and CLI, so all of it works without a browser:

```bash
recipe-mcp-cli books                                      # list books
recipe-mcp-cli export --book bread-at-altitude --format md -o book.md
recipe-mcp-cli export --book bread-at-altitude --format html --page a5 -o book.html
recipe-mcp-cli export --recipes empanadas-de-viento --format html -o empanadas.html  # one recipe, nothing else
recipe-mcp-cli export --tag bread --format html --no-cover -o bread.html  # contents, no title page
recipe-mcp-cli export --tag bread -o bread.cookbook.zip   # share recipes
recipe-mcp-cli import-package friends.cookbook.zip --dry-run
recipe-mcp-cli measure sourdough-loaf "bread flour" volume      # flour in cups, not grams
recipe-mcp-cli time no-knead-bread --prep "15 min" --total "18 h" # estimated times ("" clears)
recipe-mcp-cli photos sourdough-loaf --add crumb.jpg --caption "An open crumb"
recipe-mcp-cli photos sourdough-loaf --add shaped.jpg --step 5   # goes with step 5
```

## How to use it

**the MCP server is a backend for an AI assistant** (the Cookbook above is the app).
`python -m recipe_mcp` starts the server and then just waits silently — that's
correct: it speaks the MCP protocol over stdin/stdout and does nothing until an
**MCP client** (Claude Desktop, Claude Code, …) connects and calls its tools.
You then talk to that client in plain language and it calls the tools for you.

There are three ways to use it, from quickest to most integrated.

### 1. Straight from the terminal (no client needed)

A small CLI exposes the same conversions directly — handy for a quick check:

```bash
recipe-mcp-cli convert 2 cup ml            # 2.0 cup = 473.2 ml
recipe-mcp-cli convert 1 lb g              # 1.0 lb = 453.6 g
recipe-mcp-cli vtow "table salt" 1 tbsp g  # 1 tbsp salt = 18.04 g
recipe-mcp-cli wtov "all-purpose flour" 125 g cup
recipe-mcp-cli ingredients                 # list the density table
recipe-mcp-cli oven 180 C                  # 180C = 356F · gas 4 · fan 160C
recipe-mcp-cli boil 2850 m                 # water boils at 90C at 2850 m
recipe-mcp-cli ask "why weigh flour instead of cups?"   # needs Ollama
```

(Equivalent to `python -m recipe_mcp.cli …` if the script isn't on your PATH.)

### 2. Claude Code

Register the server once, then just ask in chat:

```bash
claude mcp add recipe -- /ABSOLUTE/PATH/recipe-mcp/.venv/bin/python -m recipe_mcp
```

Then: *"Using the recipe tools, convert 2 cups of flour to grams"* or
*"Give me the baker's percentages for 1000 g flour, 700 g water, 20 g salt."*
Check it's connected with `claude mcp list`.

### 3. Claude Desktop

Edit the config file (**Settings → Developer → Edit Config**, or the path below)
and add the server. Use the **absolute path** to the venv's Python:

- macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`
- Linux: `~/.config/Claude/claude_desktop_config.json`

```json
{
  "mcpServers": {
    "recipe": {
      "command": "/ABSOLUTE/PATH/recipe-mcp/.venv/bin/python",
      "args": ["-m", "recipe_mcp"],
      "env": { "RECIPE_MCP_MODEL": "llama3.2:latest" }
    }
  }
}
```

Restart Claude Desktop; the recipe tools appear in the 🔌 tools menu.

### Inspect the tools in a browser (optional)

To click through every tool manually, run the official MCP Inspector against the
server (needs Node/npx; no `uv` required):

```bash
npx @modelcontextprotocol/inspector .venv/bin/python -m recipe_mcp
```

> The bundled `mcp install` / `mcp dev` helpers are **not** used here because they
> require `uv`; the commands above work with a plain venv.

### Example prompts (once connected)

- "How many grams is 1 tablespoon of table salt?"
- "Scale this recipe from 8 to 12 servings: 300 g flour, 150 g sugar, 2 eggs."
- "Turn this into baker's percentages." / "Apply these percentages to 500 g flour."
- "What's a 3:2:1 shortbread ratio for 600 g total?"

## Tools

| Tool | What it does |
|------|--------------|
| `convert_weight` / `convert_volume` | Unit conversion within a dimension |
| `list_units` | All supported unit names |
| `list_ingredients` / `ingredient_density` | Browse the density table (g/ml) |
| `weight_to_volume` / `volume_to_weight` | Per-ingredient weight ↔ volume |
| `list_item_weights` / `item_weight` | Browse / get the weight of one piece (1 egg ≈ 50 g) |
| `count_to_weight` / `weight_to_count` | Convert counts ↔ grams (2 eggs → 100 g) |
| `convert_temperature` | °C ↔ °F ↔ °K |
| `oven_temperature` | Full oven breakdown: C, F, gas mark, fan, description |
| `gas_mark_to_temperature` | UK gas mark → °C/°F |
| `fan_oven` | Conventional ↔ fan-oven temperature |
| `water_boiling_point` | Boiling point at an altitude (+ cooking note) |
| `altitude_baking_adjustments` | High-altitude recipe fixes (leavening, sugar, liquid, oven) |
| `convert_yeast` | Fresh ↔ active dry ↔ instant yeast |
| `convert_salt` | Table ↔ kosher ↔ flaky, equal saltiness |
| `convert_gelatin` | Sheets ↔ powder |
| `scale_for_pan` | Move a recipe between pan sizes (by area) |
| `scaling_caveats` | What doesn't scale linearly (leavening, salt, time) |
| `humidity_tip` | Dough advice for the day's humidity |
| `pressure_cooker_time` | Conventional → pressure-cooker time (altitude-aware) |
| `oven_calibration` | Dial setting for your oven's real temperature |
| `scale_recipe` | Rescale by `factor` or `from_yield`/`to_yield` |
| `recipe_to_percentages` | Each ingredient as % of total weight |
| `bakers_percentages` | Flour = 100%, others relative to flour |
| `apply_bakers_percentages` | Turn a formula into weights for a flour weight |
| `solve_ratio` | Scale a ratio (e.g. 3:2:1) to real amounts |
| `save_recipe` / `get_recipe` | Store / retrieve a recipe |
| `list_recipes` / `search_recipes` | Browse / find stored recipes |
| `update_recipe` / `delete_recipe` | Edit / remove a recipe |
| `set_recipe_ingredient_unit` | Change an ingredient's stored unit (converts the amount) |
| `scale_stored_recipe` | Scale a stored recipe by servings/weight/factor (optionally save) |
| `start_cooking` | Begin a cook-along, scaled to your batch |
| `cooking_status` | Scaled ingredients, steps done, and what's next |
| `complete_step` / `uncomplete_step` | Advance / re-open step progress |
| `rescale_cooking` | Re-scale an in-progress cook, keeping progress |
| `log_cooking` | Add a timestamped note to a cook |
| `finish_cooking` / `list_cooking_sessions` | End / list sessions |
| `cooking_assistant` | Ask the local Ollama assistant |
| `assistant_models` / `assistant_health` | List models / check Ollama |
| `get_config` / `set_config` | View or change model, host, temperature, prompt |
| `list_books` / `get_book` | Browse the cookbooks you're writing |
| `create_book` / `update_book` | Start a book; set title, author, intro, chapters, house style |
| `add_recipe_to_book` / `remove_recipe_from_book` | Copy a recipe into a chapter (the household recipe is untouched) |
| `get_book_recipe` / `update_book_recipe` | Read / edit the book's own edition: headnote, status, editor notes |
| `refresh_book_recipe` | Re-copy the household recipe into the book after it changed |
| `export_book_markdown` | The manuscript as Markdown, in the house style |
| `set_ingredient_measure` | Show one ingredient weighed, by volume, or automatically |
| `list_recipe_photos` / `add_recipe_photo` | A recipe's photos / add one from a file (the dish, or a step) |
| `update_recipe_photo` / `remove_recipe_photo` | Caption, step or position / take one off |
| `export_cookbook_package` / `import_cookbook_package` | Share recipes or a book as a `.cookbook.zip` (import can preview first) |

An ingredient line used by the scaling/recipe tools is `{"name", "amount", "unit"}`.

### Recipes & cook-along

Save a recipe once, then scale it or cook from it:

```bash
# import the bundled starter recipes, then browse them from the terminal
recipe-mcp-cli import examples/*.json
recipe-mcp-cli recipes
recipe-mcp-cli show pizza-dough
```

The `examples/` folder ships seventeen researched recipes: no-knead bread,
sourdough, pizza dough, white rice, fresh pasta, pancakes, tomato sauce
(marinara), vinaigrette, béchamel, chocolate chip cookies, scrambled eggs,
boiled eggs, mashed potatoes, roast chicken, basic muffins, an all-purpose
stir-fry sauce, and Ecuadorian empanadas de viento, written in sections
(dough, filling, shape and fry). They're written the way cooks write them: liquids in ml or
spoons, salt and leavening in spoons, dry goods weighed, and rice by the cup.
The no-knead bread and chocolate chip cookies follow their originals (Jim
Lahey's 2006 NYT recipe and the Toll House recipe), in cups and spoons.

Through an MCP client you'd say things like *"save this recipe"*, *"scale the
sourdough loaf to 1.5 kg of dough"*, *"start cooking it"*, *"what's the next
step?"*, *"mark that done"*, or *"store the flour in grams instead of cups"* —
each maps to one of the tools above. Recipes and in-progress cooks are stored as
JSON under the [data directory](docs/CONFIGURATION.md) so they persist across
restarts.

### The local assistant can use the tools

`recipe-mcp-cli ask "..."` runs an **agentic loop**: the local model is given the
deterministic tools (conversions, densities, piece weights, recipe lookups) and
*calls them*, so answers are grounded in real numbers rather than guessed.

This needs a model that supports tool-calling. The default, **`llama3.2`**, does
(as do `llama3.1`, `qwen2.5`, `mistral`):

```bash
ollama pull llama3.2
recipe-mcp-cli ask "how many ml is 1 g of table salt?"
# → calls ingredient_volume_to_weight and answers 0.82 ml
```

Some models **don't** support tools — notably **`gemma3n`**. With one of those,
`ask` prints a note and falls back to a plain chat answer (don't trust its
numbers; use `wtov`/`convert`/`oven` or the math tools).

Use `ask --plain` to force a plain chat with no tools. (Inside a real MCP client
like Claude Desktop, the client's own model drives all 68 tools — this agentic
`ask` is the equivalent for the local CLI.)

## Configuration

Settings resolve in this order (first wins): **env vars → `config.json` → defaults**.
Copy `config.example.json` to `config.json` to persist, or use env vars:

| Field | Env var | Default |
|-------|---------|---------|
| `model` | `RECIPE_MCP_MODEL` | `llama3.2:latest` |
| `ollama_host` | `RECIPE_MCP_OLLAMA_HOST` | `http://localhost:11434` |
| `temperature` | `RECIPE_MCP_TEMPERATURE` | `0.4` |
| `system_prompt` | `RECIPE_MCP_SYSTEM_PROMPT` | cooking-assistant persona |
| `densities_override` | `RECIPE_MCP_DENSITIES` | *(none)* |
| `item_weights_override` | `RECIPE_MCP_ITEM_WEIGHTS` | *(none)* |
| `altitude_m` | `RECIPE_MCP_ALTITUDE_M` | `0` (home altitude in metres) |
| `data_dir` | `RECIPE_MCP_DATA_DIR` | `~/.local/share/recipe-mcp` |

`set_config(..., persist=True)` writes `config.json` for you. Recipes, books,
photos and cooking sessions all live under `<data_dir>` (see
[CONFIGURATION.md](docs/CONFIGURATION.md#data-directory)).

## Ingredient densities

Densities in `data/densities.json` are **bulk (scooped) densities in g/ml**, tuned
to common cooking charts — not laboratory material density. Granular ingredients
vary with packing, so treat them as close approximations. Extend or override them
with your own JSON file via `densities_override` (accepts `{"ingredients": {...}}`
or a flat `{name: density}` map).

## Documentation

- [docs/EXAMPLES.md](docs/EXAMPLES.md) — every tool with worked example calls and outputs, including books, photos and sharing.
- [docs/CONFIGURATION.md](docs/CONFIGURATION.md) — all settings, config file, custom densities.
- [docs/index.html](docs/index.html) — project landing page (also serves via GitHub Pages).

## Tests

```bash
pip install pytest
python -m pytest -q
```

## Layout

```
recipe_mcp/
  server.py       MCP server — wires tools to the modules
  units.py        weight & volume conversion
  ingredients.py  density table + weight/volume conversion
  items.py        piece-weight table + count/weight conversion
  temperature.py  C/F/K, gas marks, fan oven, oven breakdown
  altitude.py     boiling point + high-altitude baking adjustments
  yeast.py        fresh / active dry / instant yeast conversion
  salt.py         salt-type swaps by volume (equal saltiness)
  pans.py         pan-size scaling by surface area
  conditions.py   humidity, pressure cooker, gelatin, oven calibration
  scaling.py      scaling, percentages, baker's %, ratios
  assistant.py    Ollama cooking assistant
  storage.py      recipe store (save/get/search/edit/convert units)
  sections.py     sections inside a recipe (dough / filling…): input forms, grouping
  cooking.py      cook-along sessions (scale + step tracking)
  books.py        cookbooks: chapters, per-book recipe editions, house style
  photos.py       photo files (upright, resized, by content) and photos in a recipe
  publish.py      house-style formatting, Markdown / print HTML, .cookbook.zip packages
  display.py      recipe views: unit modes, amounts as cooks write them, timers
  config.py       settings (env / config.json / defaults)
  cli.py          terminal commands
  web/            the Cookbook web app (Starlette; static/ holds the page, fonts, icon)
    claude.py     runs Claude Code for Ask Claude and Import
data/densities.json      ingredient bulk densities (g/ml)
data/item_weights.json   piece weights for countable items (g each)
examples/         seventeen example recipes to import
docs/             landing page + EXAMPLES.md + CONFIGURATION.md
tests/
```

## License

MIT — see [LICENSE](LICENSE).
