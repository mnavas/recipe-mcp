"""A small human-facing command line for recipe-mcp.

The MCP server (``python -m recipe_mcp``) is meant to be driven by an AI client.
This CLI lets you use the same conversions directly from a terminal:

    python -m recipe_mcp.cli convert 2 cup ml
    python -m recipe_mcp.cli convert 1 lb g
    python -m recipe_mcp.cli vtow "table salt" 1 tbsp g
    python -m recipe_mcp.cli wtov "all-purpose flour" 125 g cup
    python -m recipe_mcp.cli ingredients
    python -m recipe_mcp.cli ask "why weigh flour instead of cups?"
"""

from __future__ import annotations

import argparse
import sys

from . import ingredients, sections, times, units


def _convert(args) -> int:
    f, t = args.from_unit, args.to_unit
    if units.is_weight_unit(f) and units.is_weight_unit(t):
        out = units.convert_weight(args.value, f, t)
    elif units.is_volume_unit(f) and units.is_volume_unit(t):
        out = units.convert_volume(args.value, f, t)
    else:
        print(
            f"error: {f!r} and {t!r} are not the same kind of unit.\n"
            "Use `vtow`/`wtov` to convert between weight and volume for an ingredient.",
            file=sys.stderr,
        )
        return 2
    print(f"{args.value} {f} = {out:.4g} {t}")
    return 0


def _vtow(args) -> int:
    g = ingredients.volume_to_weight(args.ingredient, args.value, args.volume_unit, args.weight_unit)
    print(f"{args.value} {args.volume_unit} {args.ingredient} = {g:.4g} {args.weight_unit}")
    return 0


def _wtov(args) -> int:
    v = ingredients.weight_to_volume(args.ingredient, args.value, args.weight_unit, args.volume_unit)
    print(f"{args.value} {args.weight_unit} {args.ingredient} = {v:.4g} {args.volume_unit}")
    return 0


def _ingredients(_args) -> int:
    for row in ingredients.list_ingredients():
        note = f"  — {row['note']}" if row["note"] else ""
        print(f"{row['name']:<22} {row['density_g_per_ml']:>6} g/ml{note}")
    return 0


def _oven(args) -> int:
    from . import temperature
    o = temperature.oven(args.value, args.unit)
    g = o["gas_mark"]
    print(f"{o['input']}  =  {o['celsius']}C / {o['fahrenheit']}F  "
          f"· gas mark {g['gas_mark']}  · fan {o['fan_celsius']}C  ({o['description']})")
    return 0


def _boil(args) -> int:
    from . import altitude, config
    alt = args.altitude if args.altitude is not None else config.load_config().altitude_m
    b = altitude.boiling_point(alt, args.unit)
    print(f"At {b['altitude_m']} m ({b['altitude_ft']} ft), water boils at "
          f"{b['boiling_point_c']}C / {b['boiling_point_f']}F")
    print(f"  {b['note']}")
    return 0


def _store():
    from . import config, storage
    return storage.RecipeStore(config.load_config().resolved_data_dir())


def _recipes(_args) -> int:
    rows = _store().list()
    if not rows:
        print("No recipes stored yet. Import one with `import <file.json>` "
              "or save via an MCP client.")
        return 0
    for r in rows:
        print(f"{r['id']:<28} {r['name']:<28} "
              f"{r['servings']:g} {r['yield_unit']}  "
              f"· {r['n_ingredients']} ingredients, {r['n_steps']} steps")
    return 0


def _show(args) -> int:
    r = _store().get(args.recipe_id)
    print(f"# {r['name']}  ({r['servings']:g} {r['yield_unit']})")
    if r.get("tags"):
        print("tags:", ", ".join(r["tags"]))
    if times.summary(r):
        print(times.summary(r))
    print("\nIngredients:")
    for g in sections.ingredient_groups(r["ingredients"]):
        if g["title"]:
            print(f"  {g['title']}:")
        for it in g["items"]:
            i = it["line"]
            print(f"  {'  ' if g['title'] else ''}- {i['amount']:g} {i['unit']} {i['name']}")
    if r.get("steps"):
        print("\nSteps:")
        for g in sections.step_groups(r["steps"], r.get("step_sections")):
            if g["title"]:
                print(f"  {g['title']}:")
            for it in g["items"]:
                print(f"  {'  ' if g['title'] else ''}{it['index'] + 1}. {it['text']}")
    if r.get("notes"):
        print("\nNotes:", r["notes"])
    return 0


def _import(args) -> int:
    import json
    store = _store()
    for path in args.files:
        data = json.loads(open(path, encoding="utf-8").read())
        r = store.save(
            data["name"], data["ingredients"], steps=data.get("steps"),
            step_sections=data.get("step_sections"), servings=data.get("servings", 1), yield_unit=data.get("yield_unit", "serving"),
            notes=data.get("notes", ""), tags=data.get("tags"), source=data.get("source", ""),
            recipe_id=data.get("id"), **times.of(data))
        print(f"saved recipe '{r['id']}'")
    return 0


def _ask(args) -> int:
    from . import assistant, config
    cfg = config.load_config()
    question = " ".join(args.question)
    try:
        if args.plain:
            print(assistant.ask(cfg, question))
            return 0
        from . import agent
        out = agent.run(cfg, question)
        if out.get("tools_supported") is False:
            print(f"[note] model '{cfg.model}' can't call tools, so this is a plain "
                  f"chat answer — numbers may be wrong. Use the exact commands "
                  f"(wtov/convert/oven) for conversions, or a tool-capable model "
                  f"(e.g. llama3.1, qwen2.5).", file=sys.stderr)
        print(out["answer"])
        for c in out["tool_calls"]:
            res = c["result"].get("result", c["result"]) if isinstance(c["result"], dict) else c["result"]
            print(f"  · used {c['tool']}({_fmt_args(c['args'])}) -> {res}", file=sys.stderr)
    except Exception as exc:  # noqa: BLE001
        print(f"assistant error: {exc}\n(is Ollama running? `ollama serve`)", file=sys.stderr)
        return 1
    return 0


def _books_store():
    from . import books
    return books.BookStore(_data_dir(), _store())


def _data_dir():
    from . import config
    return config.load_config().resolved_data_dir()


def _books(args) -> int:
    bs = _books_store()
    rows = bs.list()
    if not rows:
        print("No books yet. Start one in the Cookbook app or with the create_book MCP tool.")
    for b in rows:
        st = b["status"]
        print(f"{b['id']:28} {b['title']}  ({b['n_recipes']} recipes: {st['ready']} ready, "
              f"{st['edited']} edited, {st['draft']} draft)")
    return 0


def _export(args) -> int:
    from pathlib import Path
    from . import publish
    store, bs = _store(), _books_store()
    ids = None
    if args.tag:
        ids = [r["id"] for r in store.list() if args.tag.lower() in [t.lower() for t in r["tags"]]]
    elif args.recipes:
        ids = args.recipes
    fmt = args.format
    out = Path(args.output).expanduser() if args.output else None
    if fmt == "package":
        data, name = publish.export_package(store, bs, recipe_ids=ids, book_id=args.book, title=args.title or "")
        out = (out / name if out and out.is_dir() else out) or Path(name)
        out.write_bytes(data)
    elif fmt == "md":
        text = (publish.book_markdown(bs, args.book) if args.book else
                publish.recipes_markdown(store, ids or [r["id"] for r in store.list()],
                                         title=args.title or "My recipes", units=args.units))
        out = out or Path(f"{args.book or 'recipes'}.md")
        used = ([r for _, rs in bs.recipes_in_order(args.book) for r in rs] if args.book else
                [store.get(i) for i in (ids or [r["id"] for r in store.list()])])
        res = publish.write_markdown(text, used, store, out)
        if res["photos"]:
            print(f"wrote {res['photos']} photo(s) to {out.parent / 'photos'}")
    else:  # html (print it to PDF from a browser)
        if args.book:
            text = publish.book_print_html(bs, args.book, page=args.page,
                                           cover=args.cover is not False, contents=args.contents is not False)
        else:
            recs = [store.get(i) for i in (ids or [r["id"] for r in store.list()])]
            text = publish.print_html(args.title or "My recipes", [({"title": ""}, recs)],
                                      style={"units": args.units}, page=args.page,
                                      cover=args.cover, contents=args.contents)
        out = out or Path(f"{args.book or 'recipes'}.html")
        out.write_text(publish.embed_photos(publish.embed_fonts(text), store.dir.parent / "photos"),
                       encoding="utf-8")
    print(f"wrote {out}")
    return 0


def _photos(args) -> int:
    """List, add, change or remove a recipe's photos."""
    from . import photos
    store, bs = _store(), _books_store()
    if args.book:
        r = bs.get_recipe(args.book, args.recipe)
        save = lambda x: bs.update_recipe(args.book, args.recipe, {"photos": x["photos"]})  # noqa: E731
    else:
        r = store.get(args.recipe)
        save = lambda x: store.update(args.recipe, {"photos": x["photos"]})  # noqa: E731
    step = None if not args.step else args.step - 1
    if args.add:
        entry = photos.PhotoStore(store.dir.parent).add_file(args.add)
        photos.attach(r, entry, caption=args.caption or "", step=step)
        save(r)
        print(f"added photo {entry['id']} ({entry['w']}×{entry['h']})")
    elif args.remove:
        if not photos.detach(r, args.remove):
            print(f"no photo {args.remove} in {r['name']}")
            return 1
        save(r)
        print(f"removed photo {args.remove}")
    elif args.set:
        photos.edit(r, args.set, caption=args.caption,
                    step="keep" if args.step is None else step)
        save(r)
        print(f"updated photo {args.set}")
    rows = photos.describe(r)
    if not rows:
        print(f"{r['name']}: no photos yet")
    for n, p in enumerate(rows, 1):
        print(f"{n}. {p['id']}  {p['shows']:<10} {p['size']:>11}  {p['caption']}")
    return 0


def _measure(args) -> int:
    from . import server
    res = server.set_ingredient_measure(args.recipe, args.ingredient, args.measure, args.book,
                                        section=args.section)
    print(f"{res['ingredient']}: {args.measure} · metric {res['shown']['metric']} · US {res['shown']['us']}")
    return 0


def _time(args) -> int:
    patch = {}
    if args.prep is not None:
        patch["prep_minutes"] = args.prep
    if args.total is not None:
        patch["total_minutes"] = args.total
    if not patch:
        print("Give --prep and/or --total (e.g. --prep \"20 min\" --total \"1 h 30\"; \"\" clears)", file=sys.stderr)
        return 2
    r = (_books_store().update_recipe(args.book, args.recipe, patch) if args.book
         else _store().update(args.recipe, patch))
    print(f"{r['name']}: {times.summary(r) or 'no time estimate'}")
    return 0


def _import_package(args) -> int:
    from pathlib import Path
    from . import publish
    store, bs = _store(), _books_store()
    data = Path(args.file).expanduser().read_bytes()
    pv = publish.preview_package(store, bs, data)
    clash = [r["name"] for r in pv["recipes"] if r["exists"]]
    print(f"{pv['title']}: {len(pv['recipes'])} recipe(s)" + (f", book “{pv['book']['title']}”" if pv["book"] else ""))
    if clash:
        print(f"  already in your cookbook: {', '.join(clash)} -> {args.on_conflict}")
    if args.dry_run:
        return 0
    res = publish.import_package(store, bs, data, on_conflict=args.on_conflict)
    print(f"added {len(res['added'])}, replaced {len(res['replaced'])}, skipped {len(res['skipped'])}"
          + (f", book '{res['book']}'" if res["book"] else ""))
    return 0


def _fmt_args(args: dict) -> str:
    return ", ".join(f"{k}={v!r}" for k, v in args.items())


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="recipe_mcp.cli", description="recipe-mcp command line")
    sub = p.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("convert", help="convert within weight or within volume")
    c.add_argument("value", type=float)
    c.add_argument("from_unit")
    c.add_argument("to_unit")
    c.set_defaults(func=_convert)

    v = sub.add_parser("vtow", help="volume -> weight for an ingredient")
    v.add_argument("ingredient")
    v.add_argument("value", type=float)
    v.add_argument("volume_unit")
    v.add_argument("weight_unit", nargs="?", default="g")
    v.set_defaults(func=_vtow)

    w = sub.add_parser("wtov", help="weight -> volume for an ingredient")
    w.add_argument("ingredient")
    w.add_argument("value", type=float)
    w.add_argument("weight_unit")
    w.add_argument("volume_unit", nargs="?", default="ml")
    w.set_defaults(func=_wtov)

    sub.add_parser("ingredients", help="list known ingredients and densities").set_defaults(func=_ingredients)

    ov = sub.add_parser("oven", help="oven breakdown: C/F/gas mark/fan")
    ov.add_argument("value", type=float)
    ov.add_argument("unit", nargs="?", default="C")
    ov.set_defaults(func=_oven)

    bo = sub.add_parser("boil", help="water boiling point at altitude")
    bo.add_argument("altitude", nargs="?", type=float, default=None)
    bo.add_argument("unit", nargs="?", default="m")
    bo.set_defaults(func=_boil)

    sub.add_parser("recipes", help="list stored recipes").set_defaults(func=_recipes)

    sh = sub.add_parser("show", help="show a stored recipe")
    sh.add_argument("recipe_id")
    sh.set_defaults(func=_show)

    im = sub.add_parser("import", help="import recipe(s) from JSON file(s)")
    im.add_argument("files", nargs="+")
    im.set_defaults(func=_import)

    sub.add_parser("books", help="list the cookbooks you're writing").set_defaults(func=_books)

    ex = sub.add_parser("export", help="export recipes or a book: package, Markdown or print HTML")
    ex.add_argument("--book", help="a book id (see `books`)")
    ex.add_argument("--tag", help="only recipes with this tag")
    ex.add_argument("--recipes", nargs="+", help="these recipe ids")
    ex.add_argument("--format", choices=["package", "md", "html"], default="package")
    ex.add_argument("--units", default="as-written",
                    help="for recipes (books use their house style): as-written, metric, us, metric+us, us+metric")
    ex.add_argument("--page", default="A5", help="html page size: A5, A4, letter, 6x9")
    ex.add_argument("--title", help="title for a recipe export")
    ex.add_argument("--cover", action=argparse.BooleanOptionalAction, default=None,
                    help="html: print the title page (default: only for more than one recipe; books always)")
    ex.add_argument("--contents", action=argparse.BooleanOptionalAction, default=None,
                    help="html: print the contents page (same default as --cover)")
    ex.add_argument("-o", "--output", help="file or folder to write")
    ex.set_defaults(func=_export)

    me = sub.add_parser("measure", help="show one ingredient weighed, by volume, or auto")
    me.add_argument("recipe", help="recipe id")
    me.add_argument("ingredient", help="ingredient name as in the recipe")
    me.add_argument("measure", choices=["weight", "volume", "auto"])
    me.add_argument("--book", help="the book's edition of the recipe")
    me.add_argument("--section", help="which section, when the ingredient is in two (e.g. Dough)")
    me.set_defaults(func=_measure)

    ti = sub.add_parser("time", help="set a recipe's estimated prep and ready-in times")
    ti.add_argument("recipe", help="recipe id")
    ti.add_argument("--prep", help="hands-on time, e.g. \"20 min\" (\"\" removes it)")
    ti.add_argument("--total", help="start to table, waiting included, e.g. \"14 h\" (\"\" removes it)")
    ti.add_argument("--book", help="the book's edition of the recipe")
    ti.set_defaults(func=_time)

    ph = sub.add_parser("photos", help="list, add, caption or remove a recipe's photos")
    ph.add_argument("recipe", help="recipe id")
    ph.add_argument("--add", metavar="IMAGE", help="add this image file")
    ph.add_argument("--set", metavar="PHOTO_ID", help="change this photo's caption or step")
    ph.add_argument("--remove", metavar="PHOTO_ID", help="take this photo off the recipe")
    ph.add_argument("--caption", help="text shown with the photo")
    ph.add_argument("--step", type=int, help="the step it shows, from 1 (0 = the dish)")
    ph.add_argument("--book", help="work on this book's edition of the recipe")
    ph.set_defaults(func=_photos)

    ip = sub.add_parser("import-package", help="import a .cookbook.zip (or recipe .json)")
    ip.add_argument("file")
    ip.add_argument("--on-conflict", choices=["copy", "skip", "replace"], default="copy",
                    help="recipes you already have: keep both (copy), skip, or replace")
    ip.add_argument("--dry-run", action="store_true", help="only show what would happen")
    ip.set_defaults(func=_import_package)

    sub.add_parser("cookbook", help="open the Cookbook app (python -m recipe_mcp.web for options)") \
        .set_defaults(func=lambda a: __import__("recipe_mcp.web.__main__", fromlist=["main"]).main(["open"]))

    a = sub.add_parser("ask", help="ask the local assistant (it can call the tools)")
    a.add_argument("question", nargs="+")
    a.add_argument("--plain", action="store_true",
                   help="plain chat, no tool access (old behaviour)")
    a.set_defaults(func=_ask)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
