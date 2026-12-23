"""How long a recipe takes: optional, estimated, in whole minutes.

A recipe may carry two estimates:

- ``prep_minutes``  — hands-on time: measuring, chopping, kneading, shaping.
- ``total_minutes`` — from starting to eating, waiting included (rising,
  resting, baking). "Ready in".

Both are optional. People write times loosely, so :func:`minutes` reads
``90``, ``"90"``, ``"45 min"``, ``"1 h 30"``, ``"1:30"``, ``"1½ h"`` or
``"2 days"``; :func:`text` writes them back as ``"1 h 30 min"``.
"""
from __future__ import annotations

import re

FIELDS = ("prep_minutes", "total_minutes")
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


def clean(recipe: dict, patch: dict | None = None) -> dict:
    """Validate the time fields of `patch` (or of the recipe itself) in place.

    A field set to None, 0 or "" is removed: the recipe has no estimate.
    """
    target = recipe if patch is None else patch
    for f in FIELDS:
        if f not in target:
            continue
        v = minutes(target[f])
        if v is None:
            target.pop(f)
            if patch is not None:
                recipe.pop(f, None)
        else:
            target[f] = v
    return target


def summary(recipe: dict) -> str:
    """"Prep 20 min · Ready in 14 h", or "" when the recipe has no times."""
    return " · ".join(f"{LABELS[f]} {text(recipe[f])}" for f in FIELDS if recipe.get(f))


def of(recipe: dict) -> dict:
    """Just the time fields that are set, for copying between recipes."""
    return {f: recipe[f] for f in FIELDS if recipe.get(f)}
