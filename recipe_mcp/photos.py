"""Photos of a dish or of its steps.

A recipe lists its photos in ``recipe["photos"]``::

    {"id": "3f2a…", "ext": "jpg", "w": 2400, "h": 1600,
     "caption": "Shaped, before the last rise",   # may be ""
     "step": 3}                                    # step index (0-based), or None for the dish

The image files live in ``<data_dir>/photos/`` and are named by a hash of their
content, so a recipe, its copies in books, and shared packages all point at the
same file, and undoing a change never needs the file back. Your photos stay in
the data folder, never in the project.
"""
from __future__ import annotations

import hashlib
import io
import re
from pathlib import Path

MAX_BYTES = 30 * 1024 * 1024        # what we accept from an upload
MAX_SIDE = 2400                     # long side kept: plenty for print at A5/6x9
THUMB_SIDE = 720                    # for the page, lists and cook mode
ID_RE = re.compile(r"^[0-9a-f]{16}$")
EXTS = ("jpg", "png", "webp")


def _pil():
    try:
        from PIL import Image, ImageOps
    except ImportError as e:  # pragma: no cover - Pillow is a dependency
        raise RuntimeError("Photos need Pillow: pip install pillow") from e
    return Image, ImageOps


class PhotoStore:
    def __init__(self, data_dir: str | Path):
        self.dir = Path(data_dir) / "photos"
        self.dir.mkdir(parents=True, exist_ok=True)

    def path(self, photo_id: str, *, thumb: bool = False) -> Path | None:
        if not ID_RE.match(photo_id or ""):
            return None
        for ext in EXTS:
            p = self.dir / f"{photo_id}.{ext}"
            if p.exists():
                if not thumb:
                    return p
                t = self.dir / f"{photo_id}-t.jpg"
                if not t.exists():
                    self._thumb(p, t)
                return t
        return None

    def exists(self, photo_id: str) -> bool:
        return self.path(photo_id) is not None

    def add(self, data: bytes) -> dict:
        """Store an image (turned upright, at most MAX_SIDE px). Returns its photo entry."""
        if not data:
            raise ValueError("That file is empty")
        if len(data) > MAX_BYTES:
            raise ValueError("That image is too big (30 MB at most)")
        Image, ImageOps = _pil()
        try:
            im = Image.open(io.BytesIO(data))
            im.load()
        except Exception as e:
            raise ValueError("That isn't an image this app can read (JPEG, PNG, WebP, GIF…)") from e
        im = ImageOps.exif_transpose(im)
        alpha = im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info)
        im = im.convert("RGBA" if alpha else "RGB")
        im.thumbnail((MAX_SIDE, MAX_SIDE), Image.LANCZOS)
        buf = io.BytesIO()
        ext = "png" if alpha else "jpg"
        if alpha:
            im.save(buf, "PNG", optimize=True)
        else:
            im.save(buf, "JPEG", quality=88, optimize=True, progressive=True)
        out = buf.getvalue()
        pid = hashlib.sha256(out).hexdigest()[:16]
        p = self.dir / f"{pid}.{ext}"
        if not p.exists():
            tmp = p.with_suffix(".tmp")
            tmp.write_bytes(out)
            tmp.replace(p)
        return {"id": pid, "ext": ext, "w": im.width, "h": im.height}

    def add_file(self, path: str | Path) -> dict:
        p = Path(path).expanduser()
        if not p.is_file():
            raise ValueError(f"No file at {p}")
        return self.add(p.read_bytes())

    def put_raw(self, name: str, data: bytes) -> bool:
        """Store a photo file exactly as given (from a package). Name must be <id>.<ext>."""
        stem, _, ext = name.rpartition(".")
        if not ID_RE.match(stem) or ext not in EXTS:
            return False
        p = self.dir / name
        if not p.exists():
            p.write_bytes(data)
        return True

    def _thumb(self, src: Path, dst: Path):
        Image, _ = _pil()
        with Image.open(src) as im:
            im = im.convert("RGB")
            im.thumbnail((THUMB_SIDE, THUMB_SIDE), Image.LANCZOS)
            im.save(dst, "JPEG", quality=82, optimize=True, progressive=True)


# -- photos inside a recipe ------------------------------------------------------

def clean(photos, steps_count: int) -> list[dict]:
    """Keep well-formed entries; a step that no longer exists becomes a dish photo."""
    out, seen = [], set()
    for ph in photos or []:
        if not isinstance(ph, dict) or not ID_RE.match(str(ph.get("id", ""))):
            continue
        if ph["id"] in seen:
            continue
        seen.add(ph["id"])
        step = ph.get("step")
        try:
            step = int(step) if step is not None and step != "" else None
        except (TypeError, ValueError):
            step = None
        if step is not None and not 0 <= step < steps_count:
            step = None
        out.append({"id": ph["id"], "ext": ph.get("ext") if ph.get("ext") in EXTS else "jpg",
                    "w": int(ph.get("w") or 0), "h": int(ph.get("h") or 0),
                    "caption": str(ph.get("caption") or "").strip(), "step": step})
    return out


def attach(recipe: dict, entry: dict, *, caption: str = "", step: int | None = None) -> dict:
    """Add a stored photo to a recipe dict (in place). Returns the new entry."""
    photos = clean(recipe.get("photos"), len(recipe.get("steps") or []))
    photos = [p for p in photos if p["id"] != entry["id"]]
    if step is not None and not 0 <= int(step) < len(recipe.get("steps") or []):
        raise ValueError(f"This recipe has {len(recipe.get('steps') or [])} steps; step numbers start at 1")
    new = {**entry, "caption": caption.strip(), "step": None if step is None else int(step)}
    photos.append(new)
    recipe["photos"] = photos
    return new


def edit(recipe: dict, photo_id: str, *, caption: str | None = None, step="keep",
         position: int | None = None) -> dict:
    """Change a photo's caption, step (None = the dish) or position, in place."""
    photos = clean(recipe.get("photos"), len(recipe.get("steps") or []))
    i = next((i for i, p in enumerate(photos) if p["id"] == photo_id), None)
    if i is None:
        raise ValueError(f"No photo {photo_id!r} in this recipe")
    ph = photos[i]
    if caption is not None:
        ph["caption"] = caption.strip()
    if step != "keep":
        if step is not None and not 0 <= int(step) < len(recipe.get("steps") or []):
            raise ValueError("That step doesn't exist")
        ph["step"] = None if step is None else int(step)
    if position is not None:
        photos.pop(i)
        photos.insert(max(0, min(int(position), len(photos))), ph)
    recipe["photos"] = photos
    return ph


def detach(recipe: dict, photo_id: str) -> bool:
    photos = clean(recipe.get("photos"), len(recipe.get("steps") or []))
    keep = [p for p in photos if p["id"] != photo_id]
    recipe["photos"] = keep
    return len(keep) != len(photos)


def describe(recipe: dict) -> list[dict]:
    """Photos for an assistant: number, what they show, caption."""
    out = []
    for p in clean(recipe.get("photos"), len(recipe.get("steps") or [])):
        out.append({"id": p["id"], "shows": "the dish" if p["step"] is None else f"step {p['step'] + 1}",
                    "caption": p["caption"], "size": f"{p['w']}×{p['h']}"})
    return out


def file_name(entry: dict) -> str:
    return f"{entry['id']}.{entry.get('ext') or 'jpg'}"


# A recipe's icon, the little square in lists: an emoji ("🍗") or a picture of
# its own ("photo:3f2a….jpg", stored with the photos). Without one, the list
# shows the dish photo, else the recipe's first letter.
ICON_PHOTO_RE = re.compile(r"^photo:([0-9a-f]{16})\.(jpg|png|webp)$")


def clean_icon(value) -> str:
    """A valid icon, or "" for none."""
    v = str(value or "").strip()
    if not v:
        return ""
    if v.startswith("photo:"):
        return v if ICON_PHOTO_RE.match(v) else ""
    # an emoji or two: short, and nothing that could be markup
    if len(v) > 16 or any(c in v for c in "<>&\"'"):
        return ""
    return v


def icon_file(value) -> str | None:
    """The photo file name of a picture icon, else None."""
    m = ICON_PHOTO_RE.match(str(value or ""))
    return f"{m.group(1)}.{m.group(2)}" if m else None
