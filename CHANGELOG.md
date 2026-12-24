# Changelog

## 0.5.2 — 2026-12-24 · Print just what you want

### New
- **Print one recipe.** *Print or save as PDF…* in a recipe's ⋯ menu prints
  only that recipe: no title page and no contents.
- **Choose what to print.** The export dialog now has *Choose…*: search and
  tick the recipes you want. *Title page* and *Contents* are tick boxes; they
  start on for several recipes and off for one. The page size you pick is
  remembered. From the command line: `export --format html --no-cover
  --no-contents` (or `--cover` / `--contents`).

### Fixed
- **A recipe's title no longer sits alone on a page.** In Firefox, when a
  recipe didn't fit in what was left of its first page, the whole recipe moved
  to the next page and left the title and the *Makes* line behind. Now the
  recipe flows onto the next page under its title, so the same cookbook prints
  on fewer pages. Each recipe still starts on a new page.

## 0.5.1 — 2026-12-24 · Copy the ingredients

### New
- **Copy** next to *Ingredients* on a recipe page puts the list on the clipboard
  as plain text, ready to paste into a message to someone, or to yourself for
  the shop. It copies what you see: scaled, in the units you picked, with the
  section headings. It also works on a phone opened over the home network.

## 0.5.0 — 2026-12-23 · Recipes in parts, times, and room for many groups

### New
- **Insert a row anywhere.** Forgot an ingredient? Point between two rows and
  click *+ Ingredient here*; on a phone, tap the small + between the rows. The
  same works for steps, and the new row lands in the section it's in.
  *(User feedback.)*
- **How long it takes, optionally.** A recipe can carry *Prep* (hands-on) and
  *Ready in* (start to table, waiting included). Write them as people do, like
  "20 min", "1 h 30", "1:30" or "2 days"; the editor shows how it read them. They show on
  the recipe page, the recipe cards and list, printed books and Markdown. Import
  reads them from the recipe, or estimates them. All 17 examples come with
  estimates, and untouched examples in an existing cookbook get them too, as do
  the pages of the *Bread at Altitude* demo book if it's still as it came.
  *(User feedback.)*
- **MCP and CLI times:** `save_recipe` and `update_recipe` take `prep_minutes` and
  `total_minutes` (minutes or text; null or 0 removes one); `recipe-mcp-cli time
  <id> --prep "20 min" --total "14 h"`; `show` prints them.
- **Sections inside a recipe.** A recipe made of parts (dough and filling, sauce
  and meat, cake and frosting) can give each part its own ingredients and its own
  steps under a heading. In the editor, *Add section* puts a heading row in the
  ingredients or the method; drag it like any row. Ingredient sections and step
  sections are independent. *(Thanks for the first feedback.)*
- The recipe page, cook mode ("Dough · Step 1"), printed books, Markdown, the
  CLI's `show` and Claude all show the headings. Steps keep one numbering, so
  photos and "step 5" still mean the same step.
- **Baker's % covers only the sections with flour**: the filling's cheese is no
  longer "50% of the flour".
- **Import keeps the parts.** A pasted recipe or link with "For the dough" and
  "For the filling" comes in with those sections.
- **MCP and CLI:** `save_recipe` and `update_recipe` take sections (a `section` on
  an ingredient, heading rows, steps as `{text, section}`, or `step_sections`).
  When the same ingredient is in two sections, `set_ingredient_measure`,
  `set_recipe_ingredient_unit` and `recipe-mcp-cli measure --section` say which.
  Recipes without sections are unchanged.
- **A new example: Empanadas de Viento** (Ecuador), in three sections.
- **New examples reach cookbooks that already exist.** On start, a cookbook that
  still has examples gets the ones added since it was set up, each only once: one
  you delete doesn't come back. A cookbook whose examples were removed (Settings →
  Remove examples), or that never had them, gets none.
- **Room for many recipe groups.** The tags in the sidebar now wrap onto lines
  instead of one sliding row: the biggest groups first, the rest behind
  "+N more", and the group you picked always shows. The home page has a new
  *Browse by group* section with a tile for every group.

### Fixed
- **Updating is one `git pull`.** `./cookbook` now installs whatever a new version
  needs. Someone coming from 0.2.0 never got Pillow, so adding a photo failed. The
  README has a new *Updating to a new version* section.
- After an update, a browser could keep running the old Cookbook page from its
  cache, so new features (like section headings) didn't show until a hard
  reload. The page now asks for each update's own script and styles.
- With the Ask Claude panel open, the recipe page squeezed the method into a
  narrow column. Ingredients and method now stack when the recipe area is narrow.
- The landing page scrolled sideways on phones (the install code blocks were
  wider than the screen).

## 0.4.1 — 2026-12-20 · Example recipes written like recipes

### Changed
- **The 16 example recipes are rewritten in the units cooks use**: liquids in ml or
  spoons (4 tbsp soy sauce, not 60 g), salt and leaveners in spoons, dry goods
  weighed. *No-knead bread* is back to Jim Lahey's original (NYT, 2006) and the
  *chocolate chip cookies* to the original Toll House recipe, both in cups and spoons.
- **Your cookbook gets them on the next start**, if you haven't edited the old ones.
  Any photos you added stay. The demo book is rebuilt too, if you haven't changed it.
  Examples you edited are yours and stay as they are.
- In Metric, spoonfuls stay spoonfuls, and converted amounts are rounded the way
  cooks round them (385 ml, not 384.5). In US, ⅜ cup shows as 6 tbsp.
- Ingredient names with a description ("butter, softened", "semi-sweet chocolate
  chips") still find their density for weights and baker's %.
- Amounts written in eighths ("1 ⅝ cups") show exactly; "1 cup", not "1 cups".

## 0.4.0 — 2026-12-20 · Weigh it or measure it

### Changed
- **Units are chosen per ingredient.** The switch on a recipe now picks the system
  (*As written · Metric · US*). Within it, each ingredient is weighed or measured
  by volume, whichever suits it: liquids in ml or cups, spoonfuls stay spoonfuls,
  flour and sugar on the scale in metric and by the cup in US, and meat or cheese
  in oz/lb. Water is no longer shown in grams.
- **Tap an amount to choose** *Weigh it*, *Measure it* or *Automatic* for that
  ingredient. The picker shows the amount each way. The choice is saved in the
  recipe (with Undo), and cook mode, printed books and Claude follow it too.
- Pounds read as cooks write them: "1 lb 2 oz" instead of a rounded "1 lb".

### Added
- MCP tool `set_ingredient_measure` (68 tools) and CLI `measure <recipe> <ingredient>
  weight|volume|auto`. Ingredients accept an optional `measure` field.

## 0.3.0 — 2026-12-20 · Photos

### Added
- **Photos of the dish and of each step.** Add them on the recipe page with
  *Add photos*, the 📷 button beside a step, drag and drop, or paste. On a phone
  you can take the photo straight from the camera. Each photo can have a caption,
  or none.
- The first photo of the dish becomes the recipe's **cover**: at the top of the page,
  in the recipe list and on the book page. Click any photo to see it large, write
  its caption, move it to a step, make it the cover or remove it (with Undo).
- **Cook mode** shows each step's photos under the step.
- In the editor, photos **move with their step** when you reorder steps. Deleting a
  step moves its photos to the dish.
- **Exports carry the photos**: in the PDF (cover above the recipe, step photos
  under their step, with captions), in `.cookbook.zip` packages, and with Markdown
  (a zip with a `photos/` folder, or a `photos/` folder next to the file from the CLI).
- A book's edition keeps its own set of photos, like its other fields.
- MCP tools `list_recipe_photos`, `add_recipe_photo`, `update_recipe_photo`,
  `remove_recipe_photo` (67 tools in all), and the CLI command `photos`.
- Photos are made upright from the camera's orientation, kept at most 2400 px on
  the long side, and stored once in `<data dir>/photos/`. They stay out of git with
  the rest of your cookbook.

### Fixed
- A temperature written twice ("190C/375F") printed twice in the house style.

## 0.2.0 — 2026-12-20 · The Cookbook

### Added
- **Cookbook web app** (`./cookbook`, or *Cookbook* in the app grid after `./install-desktop.sh`).
  Browse, search and edit recipes with autosave and Undo. Scale live by factor,
  servings or total weight, switch grams ↔ cups, see baker's % and altitude notes.
- **Cook mode**: one step at a time, ingredient ticks, timers read from the step
  text, keeps the screen on where the browser allows it.
- **Ask Claude** side panel: runs Claude Code with only the recipe tools. It knows
  the recipe or book you're on, changes appear live, and each one can be undone.
- **Import**: paste text or a link, and Claude turns it into a recipe you check
  before saving.
- **Phone and tablet** over Wi-Fi: a QR code with a private link. Other devices
  can't open it without the key.
- **Books, for writing a cookbook**: chapters, each recipe as the book's own copy
  (headnote, status draft → edited → ready, editor notes), a notice when the
  original changed, and a house style for units, temperatures and guidelines.
- **Export**: PDF (A5, 6×9 in, A4, Letter, with cover and contents), Markdown, and
  `.cookbook.zip` packages. Importing a package shows what's inside first, and
  you choose what happens to each duplicate.
- **Demo content**: an empty cookbook starts with the 16 example recipes and a demo
  book, *Bread at Altitude*. *Settings → Remove examples* clears the ones you
  haven't changed, with Undo. Your own recipes are kept outside the project folder.
- 12 MCP tools for books and packages (63 in all), and CLI commands `books`,
  `export`, `import-package` and `cookbook`.

## 0.1.0

- First release: the MCP server with unit, density, temperature, altitude,
  scaling and baker's-percentage tools, the recipe store, cook-along sessions,
  the Ollama assistant, and the CLI.
