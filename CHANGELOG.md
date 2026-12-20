# Changelog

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
