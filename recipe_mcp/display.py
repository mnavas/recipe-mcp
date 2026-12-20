"""How the Cookbook shows a recipe: scaled, in the units the cook wants.

Everything numeric comes from the same core modules the MCP tools use
(units, ingredients, items, scaling, altitude), so the page and Claude
always agree.
"""

from __future__ import annotations

import math
import re
from fractions import Fraction

from . import altitude, ingredients, items, scaling, units

UNIT_MODES = ("as-written", "metric", "us")

# Everyday names the density table knows under a more precise name.
_ALIASES = {
    "salt": "table salt", "fine salt": "table salt", "sea salt": "table salt",
    "sugar": "granulated sugar", "white sugar": "granulated sugar",
    "caster sugar": "granulated sugar", "icing sugar": "powdered sugar",
    "flour": "all-purpose flour", "plain flour": "all-purpose flour",
    "strong flour": "bread flour", "rice": "white rice", "oil": "vegetable oil",
    "yeast": "instant yeast", "dry yeast": "instant yeast", "oats": "rolled oats",
    "cocoa": "cocoa powder", "heavy cream": "cream", "double cream": "cream",
    "whole milk": "milk", "unsalted butter": "butter", "salted butter": "butter",
    "extra virgin olive oil": "olive oil", "mustard": "dijon mustard",
    "baking soda": "baking soda", "bicarbonate of soda": "baking soda",
}
_KNOWN: list[str] | None = None
_LIQUIDS = {"water", "milk", "cream", "olive oil", "vegetable oil", "sesame oil",
            "soy sauce", "vinegar", "honey", "maple syrup", "molasses",
            "vanilla extract", "coconut oil"}


def _known() -> list[str]:
    global _KNOWN
    if _KNOWN is None:
        _KNOWN = sorted((d["name"] for d in ingredients.list_ingredients()),
                        key=len, reverse=True)
    return _KNOWN


def density_name(name: str) -> str | None:
    """The density-table name for an ingredient line, or None if unknown."""
    key = re.sub(r"\s+", " ", name.strip().lower())
    key = re.sub(r"\(.*?\)", "", key).strip()
    if key in _ALIASES:
        return _ALIASES[key]
    known = _known()
    if key in known:
        return key
    for k in known:                       # "strong white bread flour" -> "bread flour"
        if re.search(rf"\b{re.escape(k)}\b", key):
            return k
    for alias, k in _ALIASES.items():     # "coarse sea salt" -> "table salt"
        if re.search(rf"\b{re.escape(alias)}\b", key):
            return k
    return None


# ---------------------------------------------------------------- formatting
_NICE = {Fraction(1, 8): "⅛", Fraction(1, 4): "¼", Fraction(1, 3): "⅓",
         Fraction(1, 2): "½", Fraction(2, 3): "⅔", Fraction(3, 4): "¾"}


def fraction_text(x: float, step: int = 4) -> str:
    """1.333 -> '1 ⅓' (nearest quarter or third, whichever is closer)."""
    if x <= 0:
        return "0"
    best = None
    for den in (step, 3, 8 if step >= 8 else step):
        f = Fraction(round(x * den), den)
        err = abs(float(f) - x)
        if best is None or err < best[0] - 1e-9:
            best = (err, f)
    f = best[1]
    if f == 0:
        f = Fraction(1, 8)
    whole, rest = divmod(f.numerator, f.denominator)
    rest = Fraction(rest, f.denominator)
    if rest == 0:
        return str(whole)
    frac = _NICE.get(rest, f"{rest.numerator}/{rest.denominator}")
    return f"{whole} {frac}" if whole else frac


def number_text(x: float) -> str:
    """Friendly decimal: 500, 12.5, 0.75, 1.5 k is never used (grams stay grams)."""
    if x >= 100:
        return str(round(x))
    if x >= 10:
        r = round(x, 1)
        return str(int(r)) if r == int(r) else f"{r}"
    r = round(x, 2)
    return str(int(r)) if r == int(r) else f"{r:g}"


_COUNT_UNITS = {"count", "piece", "pieces", "pc", "pcs", "whole", "", "each", "x"}


def _plural(unit: str, amount: float) -> str:
    u = unit
    if u in ("cup", "clove", "leaf", "slice", "sprig", "can", "stick", "loaf", "pinch", "dash"):
        if amount > 1 + 1e-9:
            return {"leaf": "leaves", "pinch": "pinches", "dash": "dashes", "loaf": "loaves"}.get(u, u + "s")
    return u


def amount_text(amount: float, unit: str) -> tuple[str, str]:
    """(amount, unit) as a cook reads them: 1 ½ cups, 2 tbsp, 500 g, 3 eggs."""
    u = (unit or "").strip()
    ul = u.lower()
    if ul in ("pinch", "dash", "to taste", "to_taste"):
        if ul in ("to taste", "to_taste"):
            return "", "to taste"
        return fraction_text(amount, 2) if amount != 1 else "1", _plural(ul, amount)
    if ul in _COUNT_UNITS:
        whole = round(amount)
        if abs(amount - whole) < 0.08:
            return str(whole), ""
        return fraction_text(amount, 4), ""
    if ul in ("cup", "cups", "tbsp", "tsp", "cup_us", "tablespoon", "teaspoon"):
        short = {"cups": "cup", "cup_us": "cup", "tablespoon": "tbsp", "teaspoon": "tsp"}.get(ul, ul)
        return fraction_text(amount, 4 if short == "cup" else 8 if short == "tsp" else 2), \
            _plural(short, amount)
    if ul in ("oz", "ounce", "lb", "pound"):
        return fraction_text(amount, 4), {"ounce": "oz", "pound": "lb"}.get(ul, ul)
    if units.is_weight_unit(ul) or units.is_volume_unit(ul):
        return number_text(amount), u
    return fraction_text(amount, 4) if amount < 10 and abs(amount - round(amount)) > 0.05 \
        else number_text(amount), _plural(ul, amount) if ul else u


# --------------------------------------------------------------- conversion
def _to_metric(line: dict) -> dict | None:
    """Volume/imperial -> grams (ml for liquids measured by volume)."""
    amt, unit, name = float(line["amount"]), line.get("unit", "g"), line["name"]
    ul = unit.strip().lower()
    if units.is_weight_unit(ul):
        if ul in ("g", "gram", "grams", "kg", "kilogram", "mg"):
            return None
        g = units.to_grams(amt, ul)
        return {"amount": g, "unit": "g", "approx": False}
    if units.is_volume_unit(ul):
        dn = density_name(name)
        if dn in _LIQUIDS or dn is None:
            if ul in ("ml", "l", "milliliter", "millilitre", "liter", "litre", "cl", "dl"):
                return None
            if dn is None and ul in ("tsp", "tbsp", "teaspoon", "tablespoon", "pinch"):
                return None                     # 1 tsp of an unknown spice stays 1 tsp
            ml = units.to_ml(amt, ul)
            return {"amount": ml, "unit": "ml", "approx": False}
        g = ingredients.volume_to_weight(dn, amt, ul, "g")
        return {"amount": g, "unit": "g", "approx": True}
    return None


def _to_us(line: dict) -> dict | None:
    """Grams/ml -> cups, tablespoons, teaspoons (via density for solids)."""
    amt, unit, name = float(line["amount"]), line.get("unit", "g"), line["name"]
    ul = unit.strip().lower()
    approx = False
    if units.is_volume_unit(ul):
        if ul in ("cup", "cups", "cup_us", "tbsp", "tsp", "tablespoon", "teaspoon", "floz", "fl_oz"):
            return None
        ml = units.to_ml(amt, ul)
    elif units.is_weight_unit(ul):
        dn = density_name(name)
        if dn is None:
            g = units.to_grams(amt, ul)
            if g >= 28:          # meat, cheese, starter… by weight: ounces / pounds
                if g >= 454:
                    return {"amount": g / 453.59237, "unit": "lb", "approx": False}
                return {"amount": g / 28.349523125, "unit": "oz", "approx": False}
            return None
        ml = ingredients.weight_to_volume(dn, amt, ul, "ml")
        approx = True
    else:
        return None
    tsp, tbsp, cup = 4.92892159375, 14.78676478125, 236.5882365
    if ml >= cup / 4 - 1:
        out = {"amount": ml / cup, "unit": "cup"}
    elif ml >= tbsp - 0.5:
        out = {"amount": ml / tbsp, "unit": "tbsp"}
    else:
        out = {"amount": ml / tsp, "unit": "tsp"}
    out["approx"] = approx
    return out


def convert_line(line: dict, mode: str) -> dict:
    """A display line: {name, amount, unit, text_amount, text_unit, approx, original}."""
    out = {"name": line["name"], "amount": float(line["amount"]),
           "unit": line.get("unit", "g"), "approx": False}
    conv = None
    try:
        if mode == "metric":
            conv = _to_metric(line)
        elif mode == "us":
            conv = _to_us(line)
    except (ValueError, KeyError):
        conv = None
    if conv:
        out.update(conv)
        a, u = amount_text(line["amount"], line.get("unit", "g"))
        out["original"] = f"{a} {u}".strip()
    a, u = amount_text(out["amount"], out["unit"])
    out["text_amount"], out["text_unit"] = a, u
    return out


# ------------------------------------------------------------------- views
def _factor(recipe: dict, factor=None, servings=None, weight=None) -> tuple[float, dict]:
    if servings:
        base = float(recipe.get("servings") or 1)
        return float(servings) / base, {"servings": float(servings)}
    if weight:
        cur = scaling.total_grams(recipe["ingredients"])
        if cur <= 0:
            raise ValueError("This recipe has no weight to scale from")
        return float(weight) / cur, {"weight": float(weight)}
    f = float(factor) if factor else 1.0
    return f, {"factor": f}


TIMER_RE = re.compile(
    r"(?P<a>\d+(?:[.,]\d+)?)(?:\s*(?:-|–|to)\s*(?P<b>\d+(?:[.,]\d+)?))?\s*"
    r"(?P<u>hours?|hrs?|h|minutes?|mins?|seconds?|secs?)\b",
    re.IGNORECASE)


def timers(text: str) -> list[dict]:
    """'Bulk ferment 4-6 h, rest 30 min' -> [{label, seconds, max_seconds}]."""
    out = []
    for m in TIMER_RE.finditer(text):
        u = m["u"].lower()
        mult = 3600 if u.startswith("h") else 1 if u.startswith("s") else 60
        a = float(m["a"].replace(",", "."))
        b = float(m["b"].replace(",", ".")) if m["b"] else None
        sec = int(a * mult)
        if sec <= 0 or sec > 72 * 3600:
            continue
        out.append({"label": m.group(0).strip(), "seconds": sec,
                    "max_seconds": int(b * mult) if b else None,
                    "start": m.start(), "end": m.end()})
    return out


def recipe_view(recipe: dict, *, factor=None, servings=None, weight=None,
                mode: str = "as-written", altitude_m: float = 0.0) -> dict:
    """Everything the recipe page shows, computed in one place."""
    f, scale = _factor(recipe, factor, servings, weight)
    lines = scaling.scale_recipe(recipe["ingredients"], factor=f)["ingredients"]
    shown = [convert_line(l, mode if mode in UNIT_MODES else "as-written") for l in lines]

    total = None
    try:
        total = scaling.total_grams(lines)
    except ValueError:
        pass
    bakers = None
    if any("flour" in l["name"].lower() for l in lines):
        try:
            bp = scaling.bakers_percentages(lines)
            bakers = [r["bakers_percent"] for r in bp["ingredients"]]
        except ValueError:
            bakers = None
    for row, pct in zip(shown, bakers or []):
        row["bakers_percent"] = round(pct, 1)

    base_serv = float(recipe.get("servings") or 1)
    tags = [t.lower() for t in recipe.get("tags", [])]
    is_baking = bool(bakers) or any(t in tags for t in ("baking", "bread", "dessert", "cake"))
    boil_related = any(re.search(r"\b(boil|simmer|poach|pasta|rice)\b", s, re.I)
                       for s in recipe.get("steps", []))
    alt = None
    if altitude_m and altitude_m >= 600 and (is_baking or boil_related):
        alt = {"altitude_m": altitude_m,
               "boiling": altitude.boiling_point(altitude_m)}
        if is_baking:
            alt["baking"] = altitude.baking_adjustments(altitude_m)

    caveats = scaling.scaling_caveats(f)["caveats"] if abs(f - 1) > 1e-6 else []
    steps = [{"text": s, "timers": timers(s)} for s in recipe.get("steps", [])]
    return {
        "recipe": recipe,
        "factor": round(f, 6),
        "scale": scale,
        "servings": round(base_serv * f, 2),
        "mode": mode,
        "ingredients": shown,
        "total_grams": round(total, 1) if total else None,
        "has_bakers": bool(bakers),
        "steps": steps,
        "caveats": caveats,
        "altitude": alt,
    }
