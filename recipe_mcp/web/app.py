"""The Cookbook web app: a local, phone-friendly UI over the recipe store.

    python -m recipe_mcp.web            # start, print the links
    python -m recipe_mcp.web open       # start in the background if needed, open the browser
    python -m recipe_mcp.web stop

Recipes are the same JSON files the MCP server reads and writes, so Claude (in
the chat panel or any MCP client) and this page always see the same cookbook.
"""

from __future__ import annotations

import asyncio
import hashlib
import ipaddress
import json
import re
import secrets
import shutil
import time
from pathlib import Path

from starlette.applications import Starlette
from starlette.middleware import Middleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import (FileResponse, HTMLResponse, JSONResponse, RedirectResponse,
                                 Response, StreamingResponse)
from starlette.routing import Mount, Route
from starlette.staticfiles import StaticFiles

from .. import config as config_mod
from .. import photos as photos_mod
from .. import sections as sections_mod
from .. import times as times_mod
from .. import publish
from .. import books as books_mod
from ..books import STATUSES, UNIT_STYLES, BookStore
from ..cooking import CookingStore
from ..storage import RecipeStore, slugify
from . import claude
from .. import display as view

HERE = Path(__file__).resolve().parent
STATIC = HERE / "static"
EXAMPLES = HERE.parents[1] / "examples"
DEMO_BOOKS = EXAMPLES / "books"
# Fingerprints of earlier versions of the examples: a cookbook still holding one of
# them, untouched, gets the current version. When you change an example, add the
# old version's fingerprint here (see _fingerprint).
RETIRED = HERE / "retired_examples.json"
_FP_FIELDS = ("name", "ingredients", "steps", "servings", "notes")


def _fingerprint(r: dict) -> str:
    return hashlib.sha256(json.dumps({k: r.get(k) for k in _FP_FIELDS}, sort_keys=True,
                                     ensure_ascii=False).encode()).hexdigest()[:20]
VERSION = "0.5.2"


# ------------------------------------------------------------------ state
class Kitchen:
    """Everything the app keeps: stores, web settings, undo snapshots, chats."""

    def __init__(self, data_dir: str | None = None):
        self.cfg = config_mod.load_config()
        self.data_dir = Path(data_dir or self.cfg.resolved_data_dir())
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.recipes = RecipeStore(self.data_dir)
        self.cooking = CookingStore(self.data_dir, self.recipes)
        self.books = BookStore(self.data_dir, self.recipes)
        self.photos = photos_mod.PhotoStore(self.data_dir)
        self.uploads: dict[str, bytes] = {}
        self.trash = self.data_dir / "trash"
        self.trash.mkdir(exist_ok=True)
        self.settings_path = self.data_dir / "cookbook.json"
        self.settings = {"key": secrets.token_urlsafe(9), "model": "sonnet",
                         "units": "as-written", "theme": "auto", "seeded": False}
        if self.settings_path.exists():
            try:
                self.settings.update(json.loads(self.settings_path.read_text(encoding="utf-8")))
            except (OSError, json.JSONDecodeError):
                pass
        self.save_settings()
        self.undo: dict[str, dict] = {}          # token -> {before: {id: text|None}}
        self.runs: dict[str, claude.Run] = {}
        self.port = 8765
        self.lan_ip: str | None = None
        self.seed_if_new()
        self.add_new_examples()
        self.upgrade_examples()
        self.seed_demo_books()

    def save_settings(self):
        tmp = self.settings_path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.settings, indent=2))
        tmp.replace(self.settings_path)

    @property
    def altitude_m(self) -> float:
        return float(config_mod.load_config().altitude_m or 0)

    # -- recipes
    def seed_if_new(self) -> int:
        """First start with an empty cookbook: add the starter recipes once."""
        if self.settings.get("seeded"):
            return 0
        n = 0
        if not any(self.recipes.dir.glob("*.json")):
            n = self.add_starters()
        self.settings["seeded"] = True
        self.save_settings()
        return n

    # the examples every cookbook was offered before new ones started arriving (0.5.0)
    FIRST_EXAMPLES = ("basic-muffins", "bechamel", "boiled-eggs", "chocolate-chip-cookies", "fresh-pasta",
                      "mashed-potatoes", "no-knead-bread", "pancakes", "pizza-dough", "roast-chicken",
                      "scrambled-eggs", "sourdough-loaf", "stir-fry-sauce", "tomato-sauce", "vinaigrette",
                      "white-rice")

    def add_new_examples(self) -> list[str]:
        """Examples shipped after this cookbook was set up arrive once, on start.

        Only for a cookbook that still has some examples: one that never had them, or
        whose cook removed them, gets none. Each example is offered once, so one the
        cook deletes doesn't come back."""
        files = self._example_files()
        offered = set(self.settings.get("examples_offered") or self.FIRST_EXAMPLES)
        new = [rid for rid in files if rid not in offered]
        if not new and "examples_offered" in self.settings:
            return []
        has_examples = (not self.settings.get("examples_removed")
                        and any((self.recipes.dir / f"{rid}.json").exists() for rid in offered))
        added = []
        for rid in new:
            if has_examples and not (self.recipes.dir / f"{rid}.json").exists():
                self._write_example(rid, files[rid])
                added.append(rid)
        self.settings["examples_offered"] = sorted(offered | set(files))
        self.save_settings()
        return added

    def _write_example(self, rid: str, r: dict):
        r = dict(r)
        r.setdefault("created_at", time.strftime("%Y-%m-%dT%H:%M:%S"))
        r["updated_at"] = r["created_at"]
        r["id"] = rid
        self.write(r)

    def seed_demo_books(self):
        """The demo book arrived after 0.2.0's first seeding: add it once, to a cookbook
        that still has the example recipes and no books of its own."""
        if self.settings.get("demo_books_seeded"):
            return
        if not self.books.list() and self.example_ids():
            self.add_demo_books()
        self.settings["demo_books_seeded"] = True
        self.save_settings()

    # -- examples (shipped with the app; the user's own recipes are never in the repo)
    @staticmethod
    def _example_files() -> dict[str, dict]:
        out = {}
        for f in sorted(EXAMPLES.glob("*.json")):
            try:
                r = json.loads(f.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            out[r.get("id") or slugify(r["name"])] = r
        return out

    def example_ids(self) -> list[str]:
        """Example recipes still in the cookbook exactly as shipped (changed ones are yours)."""
        keep = ("name", "ingredients", "steps", "servings", "notes")
        ids = []
        for rid, ex in self._example_files().items():
            p = self.recipes.dir / f"{rid}.json"
            try:
                r = json.loads(p.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            if all(r.get(k) == ex.get(k) for k in keep):
                ids.append(rid)
        return ids

    def upgrade_examples(self) -> int:
        """Replace untouched copies of older example versions with the current ones."""
        try:
            retired = json.loads(RETIRED.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return 0
        now = time.strftime("%Y-%m-%dT%H:%M:%S")
        n = 0
        for rid, ex in self._example_files().items():
            p = self.recipes.dir / f"{rid}.json"
            try:
                r = json.loads(p.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            if _fingerprint(r) not in retired.get(rid, []):
                continue
            new = {**ex, "id": rid, "created_at": r.get("created_at", now), "updated_at": now}
            if r.get("photos"):                       # photos the cook added stay
                new["photos"] = photos_mod.clean(r["photos"], len(new.get("steps") or []))
            self.write(new)
            n += 1
        # untouched examples from before times existed get the shipped estimates
        files = self._example_files()
        for rid in self.example_ids():
            ex, p = files[rid], self.recipes.dir / f"{rid}.json"
            r = json.loads(p.read_text(encoding="utf-8"))
            if times_mod.of(ex) and not times_mod.of(r):
                self.write({**r, **times_mod.of(ex)})
        # …and so do the pages of a demo book still as it came (its editions are copies)
        for bid in self.demo_book_ids():
            for ch in self.books.get(bid).get("chapters", []):
                for rid in ch.get("recipes", []):
                    ex = files.get(rid)
                    p = self.books._recipe_path(bid, rid)
                    try:
                        ed = json.loads(p.read_text(encoding="utf-8"))
                    except (OSError, json.JSONDecodeError):
                        continue
                    if ex and times_mod.of(ex) and not times_mod.of(ed):
                        books_mod._write_json(p, {**ed, **times_mod.of(ex)})
        if n:
            demo = self.demo_book_ids()               # the demo book still as it came
            for bid in demo:
                self.books.delete(bid)
            if demo:
                self.add_demo_books()
        return n

    def demo_book_ids(self) -> list[str]:
        """Demo books still as they were added."""
        seeded = self.settings.get("demo_books", {})
        out = []
        for bid, stamp in seeded.items():
            try:
                if self.books.get(bid).get("updated_at") == stamp:
                    out.append(bid)
            except (KeyError, ValueError, OSError):
                continue
        return out

    def add_demo_books(self) -> int:
        n = 0
        seeded = dict(self.settings.get("demo_books", {}))
        for f in sorted(DEMO_BOOKS.glob("*.json")):
            try:
                d = json.loads(f.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            if any(b["title"] == d["title"] for b in self.books.list()):
                continue
            b = self.books.create(d["title"], subtitle=d.get("subtitle", ""), author=d.get("author", ""),
                                  intro=d.get("intro", ""), style=d.get("style"),
                                  chapters=[c["title"] for c in d["chapters"]])
            for ci, ch in enumerate(d["chapters"]):
                for item in ch["recipes"]:
                    if not (self.recipes.dir / f"{item['id']}.json").exists():
                        continue
                    self.books.add_recipe(b["id"], item["id"], ci)
                    patch = {k: item[k] for k in ("headnote", "status", "editor_notes") if k in item}
                    if patch:
                        self.books.update_recipe(b["id"], item["id"], patch)
            seeded[b["id"]] = self.books.get(b["id"])["updated_at"]
            n += 1
        self.settings["demo_books"] = seeded
        self.save_settings()
        return n

    def remove_examples(self) -> dict:
        """Take out the untouched examples and demo book; returns counts and an undo token."""
        rids, bids = self.example_ids(), self.demo_book_ids()
        before: dict[str, str | None] = {}
        for rid in rids:
            p = self.recipes.dir / f"{rid}.json"
            before[str(p.relative_to(self.data_dir))] = p.read_text(encoding="utf-8")
        for bid in bids:
            for p in self.books._book_dir(bid).rglob("*.json"):
                before[str(p.relative_to(self.data_dir))] = p.read_text(encoding="utf-8")
        for rid in rids:
            (self.recipes.dir / f"{rid}.json").unlink(missing_ok=True)
        for bid in bids:
            self.books.delete(bid)
        self.settings["examples_removed"] = True     # no new examples later either
        self.save_settings()
        return {"recipes": len(rids), "books": len(bids), "undo": self.remember_undo(before),
                "kept": sum(1 for rid in self._example_files() if (self.recipes.dir / f"{rid}.json").exists())}

    def add_starters(self) -> int:
        n = 0
        for f in sorted(EXAMPLES.glob("*.json")):
            try:
                r = json.loads(f.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            rid = r.get("id") or slugify(r["name"])
            if (self.recipes.dir / f"{rid}.json").exists():
                continue
            self._write_example(rid, r)
            n += 1
        return n

    def snapshot(self) -> dict[str, str]:
        """Every recipe and book file, by path inside the data folder."""
        out = {}
        for p in list(self.recipes.dir.glob("*.json")) + list(self.books.dir.rglob("*.json")):
            out[str(p.relative_to(self.data_dir))] = p.read_text(encoding="utf-8")
        return out

    def write(self, recipe: dict):
        p = self.recipes.dir / f"{recipe['id']}.json"
        tmp = p.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(recipe, indent=2, ensure_ascii=False), encoding="utf-8")
        tmp.replace(p)

    def unique_id(self, name: str) -> str:
        base = slugify(name)
        rid, n = base, 2
        while (self.recipes.dir / f"{rid}.json").exists():
            rid, n = f"{base}-{n}", n + 1
        return rid

    def summaries(self) -> list[dict]:
        out = []
        for p in self.recipes.dir.glob("*.json"):
            try:
                r = json.loads(p.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            out.append({"id": r.get("id", p.stem), "name": r.get("name", p.stem),
                        "servings": r.get("servings", 1), "yield_unit": r.get("yield_unit", "serving"),
                        "tags": r.get("tags", []), "n_ingredients": len(r.get("ingredients", [])),
                        "n_steps": len(r.get("steps", [])), "updated_at": r.get("updated_at", ""),
                        "cover": _cover(r), "icon": r.get("icon") or None, **times_mod.of(r),
                        "search": " ".join([r.get("name", ""), " ".join(r.get("tags", [])),
                                            " ".join(i.get("name", "") for i in r.get("ingredients", [])),
                                            r.get("notes", "")]).lower()})
        out.sort(key=lambda r: r["name"].lower())
        return out

    def active_sessions(self) -> list[dict]:
        out = []
        for s in self.cooking.list():
            try:
                full = self.cooking._load(s["id"])
            except ValueError:
                continue
            s["recipe_id"] = full.get("recipe_id")
            s["updated_at"] = full.get("updated_at")
            out.append(s)
        out.sort(key=lambda s: s.get("updated_at") or "", reverse=True)
        return out

    def names(self) -> dict[str, str]:
        return {r["id"]: r["name"] for r in self.summaries()}

    def signature(self) -> str:
        h = hashlib.md5()
        for d in (self.recipes.dir, self.cooking.dir, self.books.dir):
            for p in sorted(d.rglob("*.json")):
                st = p.stat()
                h.update(f"{d.name}/{p.name}:{st.st_mtime_ns}:{st.st_size};".encode())
        return h.hexdigest()

    def restore(self, before: dict[str, str | None]) -> list[str]:
        """Put files back the way a snapshot had them (keys: paths in the data folder)."""
        touched = []
        for rel, text in before.items():
            p = (self.data_dir / rel).resolve()
            if self.data_dir.resolve() not in p.parents:
                continue
            rid = rel
            if text is None:
                if p.exists():
                    p.unlink()
            else:
                p.parent.mkdir(parents=True, exist_ok=True)
                tmp = p.with_suffix(".json.tmp")
                tmp.write_text(text, encoding="utf-8")
                tmp.replace(p)
            touched.append(rid)
        return touched

    def remember_undo(self, before: dict[str, str | None]) -> str:
        token = secrets.token_hex(6)
        self.undo[token] = {"before": before, "at": time.time()}
        if len(self.undo) > 40:
            for k in sorted(self.undo, key=lambda k: self.undo[k]["at"])[:-40]:
                del self.undo[k]
        return token


K: Kitchen | None = None


def kitchen() -> Kitchen:
    global K
    if K is None:
        K = Kitchen()
    return K


# ------------------------------------------------------------------ helpers
def err(msg: str, code: int = 400) -> JSONResponse:
    return JSONResponse({"error": msg}, status_code=code)


def _num(v, default=None):
    if v in (None, ""):
        return default
    try:
        return float(str(v).replace(",", "."))
    except ValueError:
        return default


def clean_recipe(body: dict, existing: dict | None = None) -> dict:
    """Validate an edited recipe from the page. Blank rows are dropped."""
    r = dict(existing or {})
    name = str(body.get("name", r.get("name", ""))).strip()
    if not name:
        raise ValueError("Give the recipe a name")
    r["name"] = name
    serv = _num(body.get("servings"), r.get("servings", 1))
    r["servings"] = serv if serv and serv > 0 else 1
    r["yield_unit"] = str(body.get("yield_unit", r.get("yield_unit", "serving")) or "serving").strip()
    ings = []
    # heading rows ({"section": "Filling"}) become each line's section (see sections.py)
    for i, it in enumerate(sections_mod.normalize_ingredients(
            list(body.get("ingredients", r.get("ingredients", [])) or []))):
        nm = str(it.get("name", "")).strip()
        if not nm:
            continue
        amt = _num(it.get("amount"), None)
        unit = str(it.get("unit", "") or "").strip()
        if amt is None:
            if str(it.get("amount", "")).strip():
                raise ValueError(f"“{it.get('amount')}” isn't a number (ingredient {nm})")
            amt, unit = (0.0, unit or "to taste")
        line = {"name": nm, "amount": amt, "unit": unit or "count"}
        if it.get("measure") in view.MEASURES:
            line["measure"] = it["measure"]
        if sections_mod.title(it.get("section")):
            line["section"] = sections_mod.title(it.get("section"))
        ings.append(line)
    r["ingredients"] = ings
    if "steps" in body:
        # the editor sends headings inline; without any, the recipe has no step sections
        raw = [x for x in body.get("steps") or []
               if (isinstance(x, dict) and (sections_mod.title(x.get("section")) or str(x.get("text", x.get("t", ""))).strip()))
               or (not isinstance(x, dict) and str(x).strip())]
        texts, secs = sections_mod.normalize_steps(raw, body.get("step_sections", []))
    else:
        texts, secs = r.get("steps", []), r.get("step_sections", [])
    r["steps"] = [t.strip() for t in texts]
    if secs:
        r["step_sections"] = sections_mod.clean_step_sections(secs, len(r["steps"]))
    else:
        r.pop("step_sections", None)
    r["notes"] = str(body.get("notes", r.get("notes", "")) or "")
    r["source"] = str(body.get("source", r.get("source", "")) or "")
    for f in times_mod.FIELDS:  # "1 h 30", "45 min", a range "20-30 min" or minutes; empty removes it
        if f in body:
            lo, hi = times_mod.time_range(body[f])
            if lo:
                r[f] = lo
            else:
                r.pop(f, None)
            if lo and hi:
                r[times_mod.MAX_OF[f]] = hi
            else:
                r.pop(times_mod.MAX_OF[f], None)
    tags = body.get("tags", r.get("tags", [])) or []
    seen, out = set(), []
    for t in tags:
        t = str(t).strip().lower()
        if t and t not in seen:
            seen.add(t)
            out.append(t)
    r["tags"] = out
    r["photos"] = photos_mod.clean(body.get("photos", r.get("photos")), len(r["steps"]))
    if "icon" in body:  # an emoji or "photo:<file>"; empty goes back to the dish photo or the letter
        icon = photos_mod.clean_icon(body["icon"])
        if icon:
            r["icon"] = icon
        else:
            r.pop("icon", None)
    return r


def _cover(r: dict) -> str | None:
    """File name of the recipe's cover: its first photo of the dish (else any photo)."""
    ph = r.get("photos") or []
    if not ph:
        return None
    first = next((p for p in ph if p.get("step") is None), ph[0])
    return photos_mod.file_name(first) if photos_mod.ID_RE.match(str(first.get("id", ""))) else None


def describe_path(rel: str, text: str | None) -> dict:
    """A changed file as the chat shows it: name, where it lives, link."""
    parts = rel.split("/")
    try:
        j = json.loads(text or "{}")
    except json.JSONDecodeError:
        j = {}
    if parts[0] == "recipes":
        rid = Path(rel).stem
        return {"id": rid, "name": j.get("name", rid), "where": "", "href": f"#/r/{rid}"}
    if parts[0] == "books" and parts[-1] == "book.json":
        return {"id": parts[1], "name": j.get("title", parts[1]), "where": "book", "href": f"#/b/{parts[1]}"}
    if parts[0] == "books" and len(parts) == 4:
        rid = Path(rel).stem
        return {"id": rid, "name": j.get("name", rid), "where": "in the book",
                "href": f"#/b/{parts[1]}/r/{rid}"}
    return {"id": rel, "name": rel, "where": "", "href": ""}


# ------------------------------------------------------------------ routes
async def index(request: Request):
    # each script/style address carries its file's own stamp, so a browser fetches the new
    # one after an update instead of running the copy it saved (that hid v0.5.0's headings)
    page = (STATIC / "index.html").read_text(encoding="utf-8")
    for name in ("app.css", "app.js", "i18n.js"):
        stamp = int((STATIC / name).stat().st_mtime)
        page = page.replace(f"/static/{name}?v=1", f"/static/{name}?v={VERSION}-{stamp}")
    return HTMLResponse(page, headers={"Cache-Control": "no-cache"})


async def state(request: Request):
    k = kitchen()
    active = k.active_sessions()
    tags: dict[str, int] = {}
    sums = k.summaries()
    for r in sums:
        for t in r["tags"]:
            tags[t] = tags.get(t, 0) + 1
    return JSONResponse({
        "version": VERSION,
        "recipes": sums,
        "books": k.books.list(),
        "unit_styles": UNIT_STYLES,
        "tags": sorted(tags.items(), key=lambda kv: (-kv[1], kv[0])),
        "cooking": active,
        "settings": {"model": k.settings["model"], "units": k.settings["units"],
                     "theme": k.settings.get("theme", "auto"), "altitude_m": k.altitude_m},
        "models": claude.MODELS,
        "claude": bool(claude.claude_path()),
        "data_dir": str(k.data_dir),
        "local": _is_local(request),
        "examples": len(list(EXAMPLES.glob("*.json"))),
        "examples_here": len(k.example_ids()) + len(k.demo_book_ids()),
    })


async def recipe_get(request: Request):
    k = kitchen()
    rid = request.path_params["rid"]
    try:
        r = k.recipes.get(rid)
    except ValueError:
        return err("That recipe isn't in your cookbook any more", 404)
    q = request.query_params
    try:
        v = view.recipe_view(r, factor=_num(q.get("x")), servings=_num(q.get("servings")),
                             weight=_num(q.get("weight")), mode=q.get("units") or "as-written",
                             altitude_m=k.altitude_m)
    except (ValueError, KeyError) as e:
        v = view.recipe_view(r, mode=q.get("units") or "as-written", altitude_m=k.altitude_m)
        v["scale_error"] = str(e)
    return JSONResponse(v)


async def recipe_create(request: Request):
    k = kitchen()
    body = await request.json()
    try:
        r = clean_recipe(body)
    except ValueError as e:
        return err(str(e))
    r["id"] = k.unique_id(r["name"])
    now = time.strftime("%Y-%m-%dT%H:%M:%S")
    r["created_at"] = r["updated_at"] = now
    k.write(r)
    return JSONResponse(r)


async def recipe_put(request: Request):
    k = kitchen()
    rid = request.path_params["rid"]
    try:
        existing = k.recipes.get(rid)
    except ValueError:
        return err("That recipe isn't in your cookbook any more", 404)
    body = await request.json()
    if body.get("base_updated_at") and body["base_updated_at"] != existing.get("updated_at") \
            and not body.get("force"):
        return JSONResponse({"error": "changed", "recipe": existing}, status_code=409)
    try:
        r = clean_recipe(body, existing)
    except ValueError as e:
        return err(str(e))
    r["id"] = rid
    r["updated_at"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    k.write(r)
    return JSONResponse(r)


# -- photos
async def photo_file(request: Request):
    k = kitchen()
    name = request.path_params["name"]
    stem = name.rpartition(".")[0] or name
    p = k.photos.path(stem, thumb=request.query_params.get("t") == "1")
    if not p:
        return err("No such photo", 404)
    return FileResponse(p, headers={"Cache-Control": "private, max-age=31536000, immutable"})


def _photo_target(k: Kitchen, request: Request):
    """(recipe dict, save(recipe), file path for undo) for a household recipe or a book's edition."""
    rid, bid = request.path_params["rid"], request.path_params.get("bid")
    if bid:
        r = k.books.get_recipe(bid, rid)
        return r, (lambda x: k.books.update_recipe(bid, rid, {"photos": x["photos"]})), k.books._recipe_path(bid, rid)
    r = k.recipes.get(rid)
    return r, (lambda x: k.recipes.update(rid, {"photos": x["photos"]})), k.recipes.dir / f"{rid}.json"


async def photo_add(request: Request):
    """Raw image body; ?caption=…&step=N (0-based; leave out for the dish)."""
    k = kitchen()
    try:
        r, save, path = _photo_target(k, request)
    except ValueError as e:
        return err(str(e), 404)
    data = await request.body()
    q = request.query_params
    try:
        entry = await asyncio.to_thread(k.photos.add, data)
        step = q.get("step")
        before = {str(path.relative_to(k.data_dir)): path.read_text(encoding="utf-8")}
        new = photos_mod.attach(r, entry, caption=q.get("caption", ""),
                                step=None if step in (None, "", "dish") else int(step))
    except (ValueError, RuntimeError) as e:
        return err(str(e))
    saved = save(r)
    return JSONResponse({"photo": new, "photos": saved["photos"], "updated_at": saved["updated_at"],
                         "undo": k.remember_undo(before)})


async def icon_add(request: Request):
    """Raw image body: stored with the photos; answers the icon value to save on the recipe."""
    k = kitchen()
    data = await request.body()
    try:
        entry = await asyncio.to_thread(k.photos.add, data)
    except (ValueError, RuntimeError) as e:
        return err(str(e))
    return JSONResponse({"icon": "photo:" + photos_mod.file_name(entry)})


async def photo_edit(request: Request):
    k = kitchen()
    try:
        r, save, path = _photo_target(k, request)
    except ValueError as e:
        return err(str(e), 404)
    try:
        body = await request.json() if request.method == "PUT" else {}
    except json.JSONDecodeError:
        body = {}
    before = {str(path.relative_to(k.data_dir)): path.read_text(encoding="utf-8")}
    try:
        if request.method == "DELETE":
            if not photos_mod.detach(r, request.path_params["pid"]):
                return err("That photo is already gone", 404)
        else:
            photos_mod.edit(r, request.path_params["pid"], caption=body.get("caption"),
                            step=body["step"] if "step" in body else "keep", position=body.get("position"))
    except (ValueError, TypeError) as e:
        return err(str(e))
    saved = save(r)
    return JSONResponse({"photos": saved["photos"], "updated_at": saved["updated_at"],
                         "undo": k.remember_undo(before)})


async def ingredient_measure(request: Request):
    """{index, measure: weight | volume | null}: how this recipe shows one ingredient."""
    k = kitchen()
    rid, bid = request.path_params["rid"], request.path_params.get("bid")
    try:
        r = k.books.get_recipe(bid, rid) if bid else k.recipes.get(rid)
    except ValueError as e:
        return err(str(e), 404)
    path = k.books._recipe_path(bid, rid) if bid else k.recipes.dir / f"{rid}.json"
    body = await request.json()
    try:
        i = int(body.get("index"))
        line = r["ingredients"][i]
    except (TypeError, ValueError, IndexError):
        return err("That ingredient isn't in the recipe any more")
    m = body.get("measure")
    before = {str(path.relative_to(k.data_dir)): path.read_text(encoding="utf-8")}
    if m in view.MEASURES:
        line["measure"] = m
    else:
        line.pop("measure", None)
    try:
        saved = (k.books.update_recipe(bid, rid, {"ingredients": r["ingredients"]}) if bid
                 else k.recipes.update(rid, {"ingredients": r["ingredients"]}))
    except ValueError as e:
        return err(str(e))
    return JSONResponse({"updated_at": saved["updated_at"], "undo": k.remember_undo(before)})


async def recipe_duplicate(request: Request):
    k = kitchen()
    try:
        r = k.recipes.get(request.path_params["rid"])
    except ValueError:
        return err("That recipe isn't in your cookbook any more", 404)
    body = await request.json() if await request.body() else {}
    r = dict(r)
    r["name"] = body.get("name") or f"{r['name']} (copy)"
    if body.get("factor"):
        f = float(body["factor"])
        for i in r["ingredients"]:
            i["amount"] = round(float(i["amount"]) * f, 2)
        r["servings"] = round(float(r.get("servings", 1)) * f, 2)
    r["id"] = k.unique_id(r["name"])
    r["created_at"] = r["updated_at"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    k.write(r)
    return JSONResponse(r)


async def recipe_delete(request: Request):
    k = kitchen()
    rid = request.path_params["rid"]
    p = k.recipes.dir / f"{rid}.json"
    if not p.exists():
        return err("Already gone", 404)
    token = k.remember_undo({f"recipes/{rid}.json": p.read_text(encoding="utf-8")})
    shutil.copy2(p, k.trash / f"{rid}-{time.strftime('%Y%m%d-%H%M%S')}.json")
    p.unlink()
    return JSONResponse({"undo": token})


async def undo(request: Request):
    k = kitchen()
    entry = k.undo.pop(request.path_params["token"], None)
    if not entry:
        return err("That can't be undone any more", 410)
    touched = k.restore(entry["before"])
    return JSONResponse({"restored": touched})


async def starters(request: Request):
    k = kitchen()
    n = k.add_starters()
    return JSONResponse({"added": n, "books": k.add_demo_books()})


async def examples_remove(request: Request):
    return JSONResponse(kitchen().remove_examples())


async def settings_post(request: Request):
    k = kitchen()
    body = await request.json()
    if "model" in body and body["model"] in claude.MODELS:
        k.settings["model"] = body["model"]
    if body.get("units") in view.UNIT_MODES:
        k.settings["units"] = body["units"]
    if body.get("theme") in ("auto", "light", "dark"):
        k.settings["theme"] = body["theme"]
    if body.get("new_key"):
        k.settings["key"] = secrets.token_urlsafe(9)
    k.save_settings()
    if "altitude_m" in body:
        alt = _num(body["altitude_m"], 0) or 0
        cfg = config_mod.load_config()
        cfg.altitude_m = max(0.0, alt)
        config_mod.save_config(cfg)
    return JSONResponse({"ok": True})


async def share(request: Request):
    k = kitchen()
    if not _is_local(request):
        return err("Open this on the computer that runs the Cookbook", 403)
    ip = k.lan_ip or lan_ip()
    return JSONResponse({"url": f"http://{ip}:{k.port}/?key={k.settings['key']}" if ip else None,
                         "local": f"http://localhost:{k.port}/"})


# -- cooking
def _cook_payload(k: Kitchen, sid: str, mode: str):
    s = k.cooking._load(sid)
    lines = [view.convert_line(l, mode) for l in s["ingredients"]]
    steps = [{"text": st["text"], "done": st["done"], "timers": view.timers(st["text"]),
              "section": st.get("section"),
              "heading": st.get("section") if st.get("section") and (i == 0 or s["steps"][i - 1].get("section") != st.get("section")) else None}
             for i, st in enumerate(s["steps"])]
    try:
        r = k.recipes.get(s["recipe_id"])
        same = [x for x in r.get("steps", [])] == [st["text"] for st in s["steps"]]
        pics = [p for p in photos_mod.clean(r.get("photos"), len(r.get("steps") or []))
                if same or p["step"] is None]
    except ValueError:
        pics = []
    for p in pics:
        if p["step"] is not None:
            steps[p["step"]].setdefault("photos", []).append(p)
    return {"id": s["id"], "recipe_id": s["recipe_id"], "recipe_name": s["recipe_name"],
            "status": s["status"], "scale": s["scale"], "ingredients": lines, "steps": steps,
            "servings": round(float(s.get("base_servings", 1)) * float(s["scale"]["factor"]), 2),
            "yield_unit": s.get("yield_unit", "serving"), "log": s.get("log", []),
            "started_at": s.get("started_at"), "checked": s.get("checked", []),
            "cover": next((p for p in pics if p["step"] is None), None)}


async def cook_start(request: Request):
    k = kitchen()
    body = await request.json()
    rid = body.get("recipe_id")
    # one active session per recipe: continue it instead of starting a second one
    for s in k.active_sessions():
        if s.get("recipe_id") == rid and not body.get("fresh"):
            sid = s["id"]
            k.cooking.rescale(sid, factor=float(body.get("factor") or 1))
            return JSONResponse(_cook_payload(k, sid, body.get("units", "as-written")))
    try:
        v = k.cooking.start(rid, factor=float(body.get("factor") or 1))
    except ValueError as e:
        return err(str(e), 404)
    return JSONResponse(_cook_payload(k, v["session_id"], body.get("units", "as-written")))


async def cook_get(request: Request):
    k = kitchen()
    try:
        return JSONResponse(_cook_payload(k, request.path_params["sid"],
                                          request.query_params.get("units", "as-written")))
    except (ValueError, FileNotFoundError):
        return err("That cooking session has ended", 404)


async def cook_update(request: Request):
    k = kitchen()
    sid = request.path_params["sid"]
    body = await request.json()
    try:
        if "step" in body:
            if body.get("done", True):
                k.cooking.complete_step(sid, int(body["step"]))
            else:
                k.cooking.uncomplete_step(sid, int(body["step"]))
        if "checked" in body:                       # ticked ingredients (page-only state)
            s = k.cooking._load(sid)
            s["checked"] = [int(i) for i in body["checked"]]
            k.cooking._write(s)
        if body.get("note"):
            k.cooking.log(sid, str(body["note"])[:2000])
        if body.get("finish"):
            k.cooking.finish(sid)
        if body.get("discard"):
            k.cooking.delete(sid)
            return JSONResponse({"ok": True})
    except (ValueError, FileNotFoundError) as e:
        return err(str(e), 404)
    return JSONResponse(_cook_payload(k, sid, body.get("units", "as-written")))



# -- books
def _book_payload(k: Kitchen, bid: str) -> dict:
    b = k.books.get(bid)
    for ch in b["chapters"]:
        rows = []
        for rid in ch["recipes"]:
            try:
                r = k.books.get_recipe(bid, rid)
            except ValueError:
                continue
            rows.append({"id": rid, "name": r["name"], "status": r.get("status", "draft"),
                         "headnote": bool(r.get("headnote")), "origin": r.get("origin"),
                         "origin_changed": k.books.origin_changed(bid, rid),
                         "n_ingredients": len(r.get("ingredients", [])), "n_steps": len(r.get("steps", [])),
                         "cover": _cover(r), "icon": r.get("icon") or None})
        ch["recipes"] = rows
    return b


async def books_create(request: Request):
    k = kitchen()
    body = await request.json()
    try:
        b = k.books.create(str(body.get("title", "")), subtitle=body.get("subtitle", ""),
                           author=body.get("author", ""), chapters=body.get("chapters") or ["Recipes"])
    except ValueError as e:
        return err(str(e))
    return JSONResponse(b)


async def book_get(request: Request):
    try:
        return JSONResponse(_book_payload(kitchen(), request.path_params["bid"]))
    except ValueError as e:
        return err(str(e), 404)


async def book_put(request: Request):
    k = kitchen()
    try:
        k.books.update(request.path_params["bid"], await request.json())
        return JSONResponse(_book_payload(k, request.path_params["bid"]))
    except ValueError as e:
        return err(str(e))


async def book_delete(request: Request):
    k = kitchen()
    bid = request.path_params["bid"]
    try:
        k.books.get(bid)
    except ValueError as e:
        return err(str(e), 404)
    before = {rel: text for rel, text in k.snapshot().items() if rel.startswith(f"books/{bid}/")}
    k.books.delete(bid)
    return JSONResponse({"undo": k.remember_undo(before)})


async def book_add(request: Request):
    k = kitchen()
    bid = request.path_params["bid"]
    body = await request.json()
    added, skipped = [], []
    for rid in body.get("recipe_ids", []):
        try:
            k.books.add_recipe(bid, rid, body.get("chapter"))
            added.append(rid)
        except ValueError:
            skipped.append(rid)
    return JSONResponse({"added": added, "skipped": skipped})


def _book_recipe_view(k: Kitchen, bid: str, rid: str, q) -> dict:
    r = k.books.get_recipe(bid, rid)
    b = k.books.get(bid)
    try:
        v = view.recipe_view(r, factor=_num(q.get("x")), servings=_num(q.get("servings")),
                             weight=_num(q.get("weight")), mode=q.get("units") or "as-written",
                             altitude_m=k.altitude_m)
    except (ValueError, KeyError) as e:
        v = view.recipe_view(r, mode=q.get("units") or "as-written", altitude_m=k.altitude_m)
        v["scale_error"] = str(e)
    origin = None
    if r.get("origin"):
        try:
            origin = {"id": r["origin"], "name": k.recipes.get(r["origin"])["name"],
                      "changed": k.books.origin_changed(bid, rid)}
        except ValueError:
            origin = {"id": r["origin"], "name": None, "changed": False}
    styled = publish.styled_recipe(r, b["style"])
    v["book"] = {"id": bid, "title": b["title"], "style": b["style"], "origin": origin,
                 "styled": styled}
    return v


async def book_recipe_get(request: Request):
    k = kitchen()
    try:
        return JSONResponse(_book_recipe_view(k, request.path_params["bid"], request.path_params["rid"],
                                              request.query_params))
    except ValueError as e:
        return err(str(e), 404)


async def book_recipe_put(request: Request):
    k = kitchen()
    bid, rid = request.path_params["bid"], request.path_params["rid"]
    try:
        existing = k.books.get_recipe(bid, rid)
    except ValueError as e:
        return err(str(e), 404)
    body = await request.json()
    if body.get("base_updated_at") and body["base_updated_at"] != existing.get("updated_at") \
            and not body.get("force"):
        return JSONResponse({"error": "changed", "recipe": existing}, status_code=409)
    patch = {}
    if any(f in body for f in ("name", "ingredients", "steps")):
        try:
            patch = clean_recipe(body, existing)
        except ValueError as e:
            return err(str(e))
        # no headings left in the editor means no step sections (not "keep the old ones")
        patch.setdefault("step_sections", [])
        # what the editor cleared must go: the store merges, so a missing key would keep the old value
        for f in ("icon", *times_mod.FIELDS):
            if f in body:
                patch.setdefault(f, None)
    for f in ("headnote", "editor_notes"):
        if f in body:
            patch[f] = str(body[f] or "")
    if body.get("status") in STATUSES:
        patch["status"] = body["status"]
    try:
        r = k.books.update_recipe(bid, rid, {**patch, "ingredients": patch.get("ingredients", existing["ingredients"])}
                                  if patch.get("ingredients") == [] else patch)
    except ValueError as e:
        return err(str(e))
    return JSONResponse(r)


async def book_recipe_delete(request: Request):
    k = kitchen()
    bid, rid = request.path_params["bid"], request.path_params["rid"]
    before = {rel: text for rel, text in k.snapshot().items()
              if rel in (f"books/{bid}/book.json", f"books/{bid}/recipes/{rid}.json")}
    try:
        k.books.remove_recipe(bid, rid)
    except ValueError as e:
        return err(str(e), 404)
    return JSONResponse({"undo": k.remember_undo(before)})


async def book_recipe_refresh(request: Request):
    k = kitchen()
    bid, rid = request.path_params["bid"], request.path_params["rid"]
    rel = f"books/{bid}/recipes/{rid}.json"
    before = {rel: k.snapshot().get(rel)}
    try:
        k.books.refresh_from_origin(bid, rid)
    except ValueError as e:
        return err(str(e), 404)
    return JSONResponse({"undo": k.remember_undo(before)})


# -- export / import
def _ids_from_query(k: Kitchen, q) -> list[str] | None:
    if q.get("ids"):
        return [i for i in q["ids"].split(",") if i]
    if q.get("tag"):
        return [r["id"] for r in k.summaries() if q["tag"] in r["tags"]]
    return None


def _download(data: bytes | str, name: str, mime: str) -> Response:
    body = data.encode("utf-8") if isinstance(data, str) else data
    safe = re.sub(r"[^A-Za-z0-9._-]+", "-", name)
    return Response(body, media_type=mime, headers={"Content-Disposition": f'attachment; filename="{safe}"'})


async def export_package(request: Request):
    k = kitchen()
    q = request.query_params
    try:
        data, name = publish.export_package(k.recipes, k.books, recipe_ids=_ids_from_query(k, q),
                                            book_id=q.get("book"), title=q.get("title", ""))
    except ValueError as e:
        return err(str(e), 404)
    return _download(data, name, "application/zip")


async def export_md(request: Request):
    k = kitchen()
    q = request.query_params
    try:
        if q.get("book"):
            text, name = publish.book_markdown(k.books, q["book"]), q["book"]
            used = [r for _, rs in k.books.recipes_in_order(q["book"]) for r in rs]
        else:
            ids = _ids_from_query(k, q) or [r["id"] for r in k.summaries()]
            text = publish.recipes_markdown(k.recipes, ids, title=q.get("title") or "My recipes",
                                            units=q.get("units") or "as-written")
            name = slugify(q.get("title") or "recipes")
            used = [k.recipes.get(i) for i in ids]
    except ValueError as e:
        return err(str(e), 404)
    data, fname, mime = publish.markdown_bundle(text, used, k.recipes, name)
    return _download(data, fname, mime)


async def print_view(request: Request):
    k = kitchen()
    q = request.query_params
    try:
        def flag(name):  # ?cover=0 / ?cover=1; missing: the default
            return None if q.get(name) in (None, "") else q[name] not in ("0", "false", "no")
        if q.get("book"):
            page = publish.book_print_html(k.books, q["book"], page=q.get("page", "A5"),
                                           cover=flag("cover") is not False, contents=flag("contents") is not False)
        else:
            ids = _ids_from_query(k, q) or [r["id"] for r in k.summaries()]
            page = publish.print_html(q.get("title") or "My recipes", [({"title": ""}, [k.recipes.get(i) for i in ids])],
                                      style={"units": q.get("units") or "as-written"}, page=q.get("page", "A5"),
                                      cover=flag("cover"), contents=flag("contents"))
    except ValueError as e:
        return HTMLResponse(f"<p>{e}</p>", status_code=404)
    return HTMLResponse(page)


async def package_preview(request: Request):
    k = kitchen()
    data = await request.body()
    if not data:
        return err("Choose a cookbook file first")
    if len(data) > 50 * 1024 * 1024:
        return err("That file is too big for a cookbook package")
    try:
        pv = publish.preview_package(k.recipes, k.books, data)
    except (ValueError, json.JSONDecodeError, KeyError) as e:
        return err(str(e))
    token = secrets.token_hex(6)
    k.uploads[token] = data
    if len(k.uploads) > 10:
        k.uploads.pop(next(iter(k.uploads)))
    return JSONResponse({"token": token, **pv})


async def package_import(request: Request):
    k = kitchen()
    body = await request.json()
    data = k.uploads.pop(body.get("token", ""), None)
    if data is None:
        return err("Choose the file again (the upload expired)", 410)
    before = k.snapshot()
    try:
        res = publish.import_package(k.recipes, k.books, data, choices=body.get("choices") or {},
                                     on_conflict=body.get("on_conflict", "copy"))
    except ValueError as e:
        return err(str(e))
    after = k.snapshot()
    undo_before = {rel: before.get(rel) for rel in set(before) | set(after) if before.get(rel) != after.get(rel)}
    res["undo"] = k.remember_undo(undo_before) if undo_before else None
    return JSONResponse(res)

# -- live updates
async def events(request: Request):
    k = kitchen()

    async def gen():
        last = None
        beat = 0
        while True:
            if await request.is_disconnected():
                break
            sig = await asyncio.to_thread(k.signature)
            if sig != last:
                if last is not None:
                    yield f"event: changed\ndata: {json.dumps({'sig': sig})}\n\n"
                last = sig
            beat += 1
            if beat % 15 == 0:
                yield ": keep-alive\n\n"
            await asyncio.sleep(1)
    return StreamingResponse(gen(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


# -- Claude
def _context(k: Kitchen, body: dict) -> str:
    ctx = body.get("context") or {}
    rid = ctx.get("recipe_id")
    lines = []
    bid = ctx.get("book_id")
    if bid:
        try:
            b = k.books.get(bid)
            st = b["style"]
            lines.append(
                f"The cook is writing a cookbook: “{b['title']}” (book id `{bid}`). Book recipes are "
                "the book's own editions: read them with get_book / get_book_recipe and change them "
                "with update_book_recipe, NEVER update_recipe (that changes the family recipe). "
                f"House style: amounts printed as {UNIT_STYLES.get(st['units'], st['units'])}; "
                f"temperatures as {dict(c='°C', f='°F').get(st['temperature'], '°C with °F')}. "
                "The export does those unit and temperature conversions by itself, so keep each "
                "ingredient as one number with one unit (grams preferred) and write oven "
                "temperatures like 220C in steps. Headnotes are 2-4 warm sentences in the author's "
                "voice. When a recipe matches the house style, set its status to “edited”; only the "
                "author marks “ready”.")
            if st.get("guidelines", "").strip():
                lines.append("Publisher's guidelines:\n" + st["guidelines"].strip()[:6000])
            if rid:
                r = k.books.get_recipe(bid, rid)
                lines.append(f"They are looking at the book's edition of “{r['name']}” "
                             f"(book_id `{bid}`, recipe_id `{rid}`). “This recipe” means that one.")
        except ValueError:
            pass
        return "\n".join(lines)
    if rid:
        try:
            r = k.recipes.get(rid)
            lines.append(f"The cook is looking at the recipe “{r['name']}” (id `{rid}`). "
                         "“This recipe” means that one.")
            f = _num(ctx.get("factor"), 1) or 1
            if abs(f - 1) > 1e-6:
                lines.append(f"The page shows it scaled ×{f:g} (only on screen, not saved).")
        except ValueError:
            pass
    if ctx.get("cooking"):
        lines.append(f"They are cooking it right now, in cooking session `{ctx['cooking']}`; "
                     "use cooking_status for where they are.")
    units = ctx.get("units")
    if units == "us":
        lines.append("They like US cups and spoons.")
    elif units == "metric":
        lines.append("They like grams and millilitres.")
    return "\n".join(lines)


async def chat(request: Request):
    k = kitchen()
    body = await request.json()
    message = str(body.get("message", "")).strip()
    if not message:
        return err("Type a message first")
    run = claude.Run()
    run_id = secrets.token_hex(6)
    k.runs[run_id] = run
    before = k.snapshot()
    names = {r["id"]: r["name"] for r in k.summaries()}

    async def gen():
        yield json.dumps({"type": "run", "id": run_id}) + "\n"
        try:
            async for ev in claude.chat(run, message=message, data_dir=str(k.data_dir),
                                        model=k.settings.get("model", "sonnet"),
                                        session=body.get("session"), altitude_m=k.altitude_m,
                                        context=_context(k, body), recipe_names=names):
                yield json.dumps(ev) + "\n"
        except Exception as e:  # noqa: BLE001 - shown to the cook
            yield json.dumps({"type": "error", "message": f"Couldn't reach Claude: {e}"}) + "\n"
        finally:
            k.runs.pop(run_id, None)
            after = k.snapshot()
            changes, undo_before = [], {}
            for rel in sorted(set(before) | set(after)):
                if before.get(rel) != after.get(rel):
                    kind = "added" if rel not in before else "deleted" if rel not in after else "changed"
                    changes.append({**describe_path(rel, after.get(rel) or before.get(rel)), "kind": kind})
                    undo_before[rel] = before.get(rel)
            if changes:
                token = k.remember_undo(undo_before)
                yield json.dumps({"type": "changes", "changes": changes, "undo": token}) + "\n"
            yield json.dumps({"type": "end"}) + "\n"
    return StreamingResponse(gen(), media_type="application/x-ndjson",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


async def chat_stop(request: Request):
    run = kitchen().runs.get(request.path_params["run"])
    if run:
        run.stop()
    return JSONResponse({"ok": True})


IMPORT_SCHEMA = {
    "type": "object",
    "properties": {
        "ok": {"type": "boolean", "description": "false if no recipe could be found"},
        "problem": {"type": "string", "description": "why not, in one short sentence, if ok is false"},
        "name": {"type": "string"},
        "servings": {"type": "number"},
        "yield_unit": {"type": "string", "description": "serving, loaf, cookie, muffin, pizza…"},
        "ingredients": {"type": "array", "items": {
            "type": "object",
            "properties": {"name": {"type": "string"}, "amount": {"type": "number"},
                           "unit": {"type": "string"},
                           "section": {"type": "string", "description": "the part of the recipe it's for (Dough, Filling, Sauce…); empty if the recipe has no parts"}},
            "required": ["name", "amount", "unit"]}},
        "steps": {"type": "array", "items": {
            "type": "object",
            "properties": {"text": {"type": "string"},
                           "section": {"type": "string", "description": "the part of the method it belongs to; empty if the recipe has no parts"}},
            "required": ["text"]}},
        "notes": {"type": "string"},
        "tags": {"type": "array", "items": {"type": "string"}},
        "source": {"type": "string"},
        "prep_minutes": {"type": "integer", "description": "hands-on time in minutes, if the recipe says or it can be estimated; 0 if unknown"},
        "total_minutes": {"type": "integer", "description": "start to table in minutes, waiting included; 0 if unknown"},
    },
    "required": ["ok", "name", "ingredients", "steps"],
}


async def import_recipe(request: Request):
    k = kitchen()
    body = await request.json()
    text, url = str(body.get("text", "")).strip(), str(body.get("url", "")).strip()
    if not text and not url:
        return err("Paste a recipe or a link first")
    if url and not re.match(r"^https?://", url):
        url = "https://" + url
    task = (f"Read the recipe at {url} with WebFetch." if url else
            f"Here is a recipe the cook pasted:\n\n<<<\n{text[:20000]}\n>>>")
    message = task + """

Turn it into a structured recipe. DO NOT save it: only return it.
- Keep the original language of the recipe.
- ingredients: amount as a number (½ -> 0.5), unit as written in short form
  (g, kg, ml, l, cup, tbsp, tsp, oz, lb, clove, pinch, count for whole items like eggs,
  "to taste" with amount 0). Put preparation notes in the name ("onion, finely diced").
- steps: one action per step, in order, times written as numbers ("bake 25 min").
- sections: if the recipe is made of parts with their own ingredients or method
  ("For the dough", "Filling", "Sauce", "To serve"), put the part's short name in
  each ingredient's and step's section, as the recipe names it. Otherwise leave it empty.
- prep_minutes / total_minutes: as the recipe states them (prep / total or "ready
  in"); if it doesn't, a fair estimate from the steps, or 0 when you can't tell.
- tags: 2-4 short lowercase words (bread, dessert, quick, vegetarian…).
- source: the link, or the book/person if mentioned.
If there is no recipe, set ok to false and say why in problem."""
    run = claude.Run()
    result = None
    errors = []
    async for ev in claude.chat(run, message=message, data_dir=str(k.data_dir),
                                model=k.settings.get("model", "sonnet"), session=None,
                                altitude_m=0, context="", recipe_names={},
                                extra_tools=["WebFetch"] if url else [],
                                json_schema=IMPORT_SCHEMA):
        if ev["type"] == "result":
            result = ev
        elif ev["type"] == "error":
            errors.append(ev["message"])
    data = (result or {}).get("structured")
    if not data and result and result.get("text"):
        m = re.search(r"\{.*\}", result["text"], re.S)
        if m:
            try:
                data = json.loads(m.group(0))
            except json.JSONDecodeError:
                data = None
    if not data:
        return err(errors[0] if errors else "Claude couldn't read a recipe from that", 502)
    if not data.get("ok", True):
        return err(data.get("problem") or "That doesn't look like a recipe", 422)
    if url and not data.get("source"):
        data["source"] = url
    data.pop("ok", None)
    data.pop("problem", None)
    # the page's editor takes the stored form: plain steps + step_sections
    data["ingredients"] = sections_mod.normalize_ingredients(data.get("ingredients") or [])
    for line in data["ingredients"]:
        if isinstance(line, dict) and not line.get("section"):
            line.pop("section", None)
    texts, secs = sections_mod.normalize_steps(
        [x for x in data.get("steps") or [] if str((x.get("text") or "") if isinstance(x, dict) else x).strip()])
    data["steps"] = texts
    if secs:
        data["step_sections"] = secs
    for f in times_mod.FIELDS:
        try:
            v, hi = times_mod.time_range(data.get(f))
        except ValueError:
            v, hi = None, None
        if v:
            data[f] = v
        else:
            data.pop(f, None)
        if v and hi:
            data[times_mod.MAX_OF[f]] = hi
    return JSONResponse({"draft": data})


# ------------------------------------------------------------------ access
def _is_local(request: Request) -> bool:
    host = request.client.host if request.client else ""
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return host in ("localhost", "testclient")


LOCKED = """<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width">
<title>Cookbook</title><body style="font:17px system-ui;background:#FAF5EA;color:#2A211B;
display:grid;place-items:center;min-height:90vh;text-align:center;padding:24px">
<div><h1 style="font-weight:600">Open the phone link</h1><p>For your privacy, the Cookbook
only opens on other devices with its phone link.<br>On the computer, open the Cookbook and
press <b>Open on your phone</b> to see the link and QR code.</p></div>"""


class KeyGate(BaseHTTPMiddleware):
    """This computer always gets in; other devices need the phone link's key."""

    async def dispatch(self, request: Request, call_next):
        if _is_local(request):
            return await call_next(request)
        k = kitchen()
        key = k.settings["key"]
        q = request.query_params.get("key")
        if q and secrets.compare_digest(q, key):
            resp = RedirectResponse(str(request.url.remove_query_params("key")), 303)
            resp.set_cookie("cookbook_key", key, max_age=400 * 86400, samesite="lax", httponly=True)
            return resp
        c = request.cookies.get("cookbook_key", "")
        if c and secrets.compare_digest(c, key):
            return await call_next(request)
        if request.url.path.startswith("/api/"):
            return err("Open the Cookbook's phone link on this device", 401)
        if request.url.path.startswith("/static/"):
            return await call_next(request)
        return HTMLResponse(LOCKED, status_code=401)


def create_app() -> Starlette:
    routes = [
        Route("/", index),
        Route("/api/state", state),
        Route("/api/recipes", recipe_create, methods=["POST"]),
        Route("/api/recipes/{rid}", recipe_get),
        Route("/api/recipes/{rid}", recipe_put, methods=["PUT"]),
        Route("/api/recipes/{rid}", recipe_delete, methods=["DELETE"]),
        Route("/api/recipes/{rid}/duplicate", recipe_duplicate, methods=["POST"]),
        Route("/api/recipes/{rid}/measure", ingredient_measure, methods=["POST"]),
        Route("/api/books/{bid}/recipes/{rid}/measure", ingredient_measure, methods=["POST"]),
        Route("/api/recipes/{rid}/photos", photo_add, methods=["POST"]),
        Route("/api/recipes/{rid}/photos/{pid}", photo_edit, methods=["PUT", "DELETE"]),
        Route("/api/books/{bid}/recipes/{rid}/photos", photo_add, methods=["POST"]),
        Route("/api/books/{bid}/recipes/{rid}/photos/{pid}", photo_edit, methods=["PUT", "DELETE"]),
        Route("/photos/{name}", photo_file),
        Route("/api/icon", icon_add, methods=["POST"]),
        Route("/api/undo/{token}", undo, methods=["POST"]),
        Route("/api/starters", starters, methods=["POST"]),
        Route("/api/examples/remove", examples_remove, methods=["POST"]),
        Route("/api/settings", settings_post, methods=["POST"]),
        Route("/api/share", share),
        Route("/api/cook", cook_start, methods=["POST"]),
        Route("/api/cook/{sid}", cook_get),
        Route("/api/cook/{sid}", cook_update, methods=["POST"]),
        Route("/api/events", events),
        Route("/api/books", books_create, methods=["POST"]),
        Route("/api/books/{bid}", book_get),
        Route("/api/books/{bid}", book_put, methods=["PUT"]),
        Route("/api/books/{bid}", book_delete, methods=["DELETE"]),
        Route("/api/books/{bid}/recipes", book_add, methods=["POST"]),
        Route("/api/books/{bid}/recipes/{rid}", book_recipe_get),
        Route("/api/books/{bid}/recipes/{rid}", book_recipe_put, methods=["PUT"]),
        Route("/api/books/{bid}/recipes/{rid}", book_recipe_delete, methods=["DELETE"]),
        Route("/api/books/{bid}/recipes/{rid}/refresh", book_recipe_refresh, methods=["POST"]),
        Route("/export/package", export_package),
        Route("/export/md", export_md),
        Route("/print", print_view),
        Route("/api/package/preview", package_preview, methods=["POST"]),
        Route("/api/package/import", package_import, methods=["POST"]),
        Route("/api/chat", chat, methods=["POST"]),
        Route("/api/chat/{run}/stop", chat_stop, methods=["POST"]),
        Route("/api/import", import_recipe, methods=["POST"]),
        Mount("/static", StaticFiles(directory=STATIC), name="static"),
    ]
    return Starlette(routes=routes, middleware=[Middleware(KeyGate)])


def lan_ip() -> str | None:
    """This computer's address on the home network (never 127.x)."""
    import socket
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("192.168.255.255", 1))
        ip = s.getsockname()[0]
    except OSError:
        ip = None
    finally:
        s.close()
    if ip and not ip.startswith("127."):
        return ip
    return None


async def not_found(request, exc):
    return Response("Not found", status_code=404)
