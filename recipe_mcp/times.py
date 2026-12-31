"""How long a recipe takes: optional, estimated, in whole minutes.

A recipe may carry two estimates:

- ``prep_minutes``  — hands-on time: measuring, chopping, kneading, shaping.
- ``total_minutes`` — from starting to eating, waiting included (rising,
  resting, baking). "Ready in".

Both are optional. People write times loosely, so :func:`minutes` reads
``90``, ``"90"``, ``"45 min"``, ``"1 h 30"``, ``"1:30"``, ``"1½ h"`` or
``"2 days"``; :func:`text` writes them back as ``"1 h 30 min"``.

Either can be a range — ``"20-30 min"``, ``"1-2 h"``, ``"45 min - 1 h"``. The
field keeps the shorter time, so everything that reads it still works, and
``prep_max_minutes`` / ``total_max_minutes`` keep the longer one.
"""
from __future__ import annotations

import re

FIELDS = ("prep_minutes", "total_minutes")
MAX_OF = {"prep_minutes": "prep_max_minutes", "total_minutes": "total_max_minutes"}
LABELS = {"prep_minutes": "Prep", "total_minutes": "Ready in"}
MAX = 60 * 24 * 14  # two weeks: anything longer is a typo

_FRAC = {"½": 0.5, "¼": 0.25, "¾": 0.75, "⅓": 1 / 3, "⅔": 2 / 3}
_UNIT = {
    "d": 1440, "day": 1440, "days": 1440,
    "h": 60, "hr": 60, "hrs": 60, "hour": 60, "hours": 60,
    "m": 1, "min": 1, "mins": 1, "minute": 1, "minutes": 1,
    # Spanish, for recipes written that way
    "día": 1440, "días": 1440, "dia": 1440, "dias": 1440, "hora": 60, "horas": 60, "minuto": 1, "minutos": 1,
}


def _num(s: str) -> float:
    s = s.replace(",", ".")
    frac = 0.0
    if s and s[-1] in _FRAC:
        frac, s = _FRAC[s[-1]], s[:-1]
    return (float(s) if s else 0.0) + frac


def minutes(value) -> int | None:
    """Read a time as whole minutes. Empty or 0 → None (no estimate).

    Raises ValueError for text that isn't a time, so a typo is reported
    instead of being saved as nothing.
    """
    if value is None or value is False:
        return None
    if isinstance(value, (int, float)):
        total = float(value)
    else:
        s = str(value).strip().lower()
        if not s:
            return None
        m = re.fullmatch(r"(\d+):(\d{1,2})", s)
        if m:
            total = int(m.group(1)) * 60 + int(m.group(2))
        else:
            parts = re.findall(r"(\d+(?:[.,]\d+)?[½¼¾⅓⅔]?|[½¼¾⅓⅔])\s*([a-zá-ú]+)?", s)
            leftover = re.sub(r"(\d+(?:[.,]\d+)?[½¼¾⅓⅔]?|[½¼¾⅓⅔])\s*([a-zá-ú]+)?|\band\b|\by\b|[\s,+]", "", s)
            if not parts or leftover:
                raise ValueError(f"“{value}” isn't a time — try “45 min” or “1 h 30”")
            total = 0.0
            for n, unit in parts:
                if unit and unit not in _UNIT:
                    raise ValueError(f"“{value}” isn't a time — try “45 min” or “1 h 30”")
                # a bare number is minutes, alone ("90") or after hours ("1 h 30")
                total += _num(n) * (_UNIT[unit] if unit else 1)
    if total < 0:
        raise ValueError("A time can't be negative")
    total = int(round(total))
    if total > MAX:
        raise ValueError(f"{text(total)} is longer than two weeks — is that right?")
    return total or None


_DASH = re.compile(r"\s*(?:-|–|—|~|〜)\s*")
_UNIT_WORD = re.compile(r"[a-zá-ú]+")


def time_range(value) -> tuple[int | None, int | None]:
    """Read a time that may be a range: "20-30 min" → (20, 30), "45 min" → (45, None).

    In "1-2 h" the first number takes the unit of the second. A range whose ends
    are equal is just that time; one written backwards is turned round.
    """
    if value is None or isinstance(value, (int, float, bool)):
        return minutes(value), None
    s = str(value).strip().lower()
    halves = [h for h in _DASH.split(s, maxsplit=1)] if not re.fullmatch(r"\d+:\d{1,2}", s) else [s]
    if len(halves) != 2 or not halves[0] or not halves[1]:
        return minutes(value), None
    lo_s, hi_s = halves
    if not _UNIT_WORD.search(lo_s) and ":" not in lo_s:
        unit = _UNIT_WORD.search(hi_s)
        if unit:
            lo_s = f"{lo_s} {unit.group(0)}"
    try:
        lo, hi = minutes(lo_s), minutes(hi_s)
    except ValueError:
        raise ValueError(f"“{value}” isn't a time — try “45 min”, “1 h 30” or “20-30 min”") from None
    if lo is None or hi is None:
        raise ValueError(f"“{value}” isn't a time — try “45 min”, “1 h 30” or “20-30 min”")
    lo, hi = min(lo, hi), max(lo, hi)
    return lo, (hi if hi > lo else None)


def text(mins) -> str:
    """1 → "1 min", 90 → "1 h 30 min", 1500 → "1 day 1 h"."""
    if not mins:
        return ""
    mins = int(mins)
    d, rest = divmod(mins, 1440)
    h, m = divmod(rest, 60)
    out = []
    if d:
        out.append(f"{d} day" + ("s" if d > 1 else ""))
    if h:
        out.append(f"{h} h")
    if m and not d:
        out.append(f"{m} min")
    return " ".join(out) or f"{mins} min"


def range_text(lo, hi=None) -> str:
    """(20, 30) → "20–30 min", (60, 120) → "1–2 h", (45, 90) → "45 min – 1 h 30 min"."""
    if not lo:
        return ""
    if not hi or int(hi) <= int(lo):
        return text(lo)
    lo, hi = int(lo), int(hi)
    if hi < 60:
        return f"{lo}–{hi} min"
    if lo % 60 == 0 and hi % 60 == 0 and hi < 1440:
        return f"{lo // 60}–{hi // 60} h"
    if lo % 1440 == 0 and hi % 1440 == 0:
        return f"{lo // 1440}–{hi // 1440} days"
    return f"{text(lo)} – {text(hi)}"


def clean(recipe: dict, patch: dict | None = None) -> dict:
    """Validate the time fields of `patch` (or of the recipe itself) in place.

    A field set to None, 0 or "" is removed: the recipe has no estimate. A range
    ("20-30 min") sets the field to its shorter end and ``*_max_minutes`` to the
    longer; setting the field to one time drops the old longer end.
    """
    target = recipe if patch is None else patch
    for f in FIELDS:
        mf = MAX_OF[f]
        if f not in target and mf not in target:
            continue
        drop = []
        if f in target:
            lo, hi = time_range(target[f])
            if mf in target and hi is None:
                hi = minutes(target[mf])
            if lo is None:
                drop = [f, mf]
            else:
                target[f] = lo
                if hi and hi > lo:
                    target[mf] = hi
                else:
                    drop = [mf]
        else:   # only the longer end changes
            hi = minutes(target[mf])
            lo = recipe.get(f)
            if hi and lo and hi > lo:
                target[mf] = hi
            else:
                drop = [mf]
        for k in drop:
            target.pop(k, None)
            if patch is not None:
                recipe.pop(k, None)
    return target


def summary(recipe: dict) -> str:
    """"Prep 20 min · Ready in 14 h", or "" when the recipe has no times."""
    return " · ".join(f"{LABELS[f]} {range_text(recipe[f], recipe.get(MAX_OF[f]))}" for f in FIELDS if recipe.get(f))


def of(recipe: dict) -> dict:
    """Just the time fields that are set, for copying between recipes."""
    out = {f: recipe[f] for f in FIELDS if recipe.get(f)}
    out.update({MAX_OF[f]: recipe[MAX_OF[f]] for f in out if recipe.get(MAX_OF[f])})
    return out
