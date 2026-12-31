"""How the Cookbook shows a recipe: scaled, in the units the cook wants.

Everything numeric comes from the same core modules the MCP tools use
(units, ingredients, items, scaling, altitude), so the page and Claude
always agree.
"""

from __future__ import annotations

import math
import re
from fractions import Fraction

from . import altitude, ingredients, items, scaling, sections, times, units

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
_NICE = {Fraction(1, 8): "⅛", Fraction(1, 4): "¼", Fraction(1, 3): "⅓", Fraction(3, 8): "⅜",
         Fraction(1, 2): "½", Fraction(5, 8): "⅝", Fraction(2, 3): "⅔", Fraction(3, 4): "¾", Fraction(7, 8): "⅞"}


def fraction_text(x: float, step: int = 4) -> str:
    """1.333 -> '1 ⅓' (nearest quarter or third, whichever is closer)."""
    if x <= 0:
        return "0"
    best = None
    if abs(x * 8 - round(x * 8)) < 1e-6:        # written in eighths (1 ⅝ cups): keep it exact
        step = 8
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
    r = round(x, 1 if x >= 1 else 2)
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
        text = fraction_text(amount, 4 if short == "cup" else 8 if short == "tsp" else 2)
        return text, _plural(short, amount if text != "1" else 1)
    if ul in ("lb", "pound", "lbs", "pounds"):
        lb = int(amount)
        oz = round((amount - lb) * 16)
        if oz == 16:
            lb, oz = lb + 1, 0
        if lb == 0:
            return fraction_text(amount * 16, 4), "oz"
        return (f"{lb} lb {oz}", "oz") if oz else (str(lb), "lb")
    if ul in ("oz", "ounce"):
        return fraction_text(amount, 4), "oz"
    if units.is_weight_unit(ul) or units.is_volume_unit(ul):
        return number_text(amount), u
    return fraction_text(amount, 4) if amount < 10 and abs(amount - round(amount)) > 0.05 \
        else number_text(amount), _plural(ul, amount) if ul else u


# --------------------------------------------------------------- conversion
MEASURES = ("weight", "volume")
_SPOONS = {"tsp", "tbsp", "teaspoon", "teaspoons", "tablespoon", "tablespoons"}
_METRIC_UNITS = {"g", "gram", "grams", "kg", "kilogram", "kilograms", "mg", "ml", "l", "cl", "dl",
                 "milliliter", "millilitre", "liter", "litre"}
_US_TSP, _US_TBSP, _US_CUP = 4.92892159375, 14.78676478125, 236.5882365


def _kind(unit: str) -> str:
    ul = (unit or "").strip().lower()
    if units.is_weight_unit(ul):
        return "weight"
    if units.is_volume_unit(ul):
        return "volume"
    if ul in _COUNT_UNITS or items.has_item(ul):
        return "count"
    return "other"                      # pinch, to taste, can, sprig…


def _grams_ml(line: dict) -> tuple[float | None, float | None, str]:
    """The line as grams and as millilitres, where the tables allow; plus what it was written as."""
    amt, ul, name = float(line["amount"]), (line.get("unit") or "").strip().lower(), line["name"]
    kind = _kind(ul)
    dn = density_name(name)
    g = ml = None
    try:
        if kind == "weight":
            g = units.to_grams(amt, ul)
            ml = ingredients.weight_to_volume(dn, amt, ul, "ml") if dn else None
        elif kind == "volume":
            ml = units.to_ml(amt, ul)
            g = ingredients.volume_to_weight(dn, amt, ul, "g") if dn else None
        elif kind == "count" and amt > 0:
            who = name if items.has_item(name) else ul if items.has_item(ul) else None
            if who:
                g = items.count_to_weight(who, amt)
    except (ValueError, KeyError):
        pass
    return g, ml, kind


def auto_measure(line: dict, system: str) -> str:
    """How a cook would usually measure this: liquids and spoonfuls by volume, the rest by
    weight in metric kitchens; in US kitchens, dry goods by the cup too."""
    kind = _kind(line.get("unit", ""))
    if kind in ("count", "other"):
        return kind
    dn = density_name(line["name"])
    if dn in _LIQUIDS:
        return "volume"
    if (line.get("unit") or "").strip().lower() in _SPOONS:
        return "volume"
    if system == "us":
        return "volume" if dn else "weight"     # flour/sugar in cups; meat, cheese in oz/lb
    if system == "metric":
        return "weight"
    return kind


def _system_of(unit: str) -> str:
    """The system a written unit belongs to (for 'as written' with a chosen measure)."""
    ul = (unit or "").strip().lower()
    if ul in _METRIC_UNITS:
        return "metric"
    if ul in ("oz", "ounce", "ounces", "lb", "lbs", "pound", "pounds", "cup", "cups", "floz", "fl_oz", "quart", "pint"):
        return "us"
    return "metric"


def _render(g: float | None, ml: float | None, measure: str, system: str) -> dict | None:
    if measure == "weight" and g is not None:
        if system == "us":
            return {"amount": g / 453.59237, "unit": "lb"} if g >= 453 else {"amount": g / 28.349523125, "unit": "oz"}
        return {"amount": round(g) if g >= 10 else g, "unit": "g"}
    if measure == "volume" and ml is not None:
        if system == "us":
            c = ml / _US_CUP
            odd_eighth = c < 1 and abs(c * 8 - round(c * 8)) < 0.03 and round(c * 8) % 2 == 1
            if ml >= _US_CUP / 4 - 1 and not odd_eighth:        # ⅜ cup reads better as 6 tbsp
                return {"amount": c, "unit": "cup"}
            if ml >= _US_TBSP - 0.5:
                return {"amount": ml / _US_TBSP, "unit": "tbsp"}
            return {"amount": ml / _US_TSP, "unit": "tsp"}
        if ml < 14.5:
            return {"amount": ml / 5, "unit": "tsp"}
        if ml < 45:
            return {"amount": ml / 15, "unit": "tbsp"}
        if ml >= 1000:
            return {"amount": round(ml / 50) * 50 / 1000, "unit": "l"}
        return {"amount": round(ml / 5) * 5, "unit": "ml"}
    return None


def convert_line(line: dict, mode: str, measure: str | None = None) -> dict:
    """A display line: {name, amount, unit, text_amount, text_unit, approx, original,
    measure (weight/volume/count/other), measure_set (the recipe's choice, or None),
    options {weight: text|None, volume: text|None}}.

    mode is the system (as-written, metric, us). Each ingredient is weighed or measured
    by volume: its own choice (line["measure"] or `measure`) if it has one, else what
    suits it in that system. 'as-written' converts only ingredients with a choice."""
    amt, unit = float(line["amount"]), line.get("unit", "g")
    chosen = measure if measure in MEASURES else line.get("measure") if line.get("measure") in MEASURES else None
    g, ml, kind = _grams_ml(line)
    system = mode if mode in ("metric", "us") else _system_of(unit)
    want = chosen or (auto_measure(line, mode) if mode in ("metric", "us") else kind)
    auto = auto_measure(line, mode) if mode in ("metric", "us") else kind
    out = {"name": line["name"], "amount": amt, "unit": unit, "approx": False,
           "measure": kind, "measure_set": chosen, "auto": auto}
    if line.get("section"):
        out["section"] = line["section"]
    conv = None
    ul = (unit or "").strip().lower()
    # already in the right system; spoonfuls stay spoonfuls in metric kitchens too
    same = want == kind and ((_system_of(unit) == system and ul not in _SPOONS)
                             or (ul in _SPOONS and system == "metric" and (ml or 0) <= 61))
    if want in MEASURES and not same and (mode in ("metric", "us") or (chosen and chosen != kind)):
        conv = _render(g, ml, want, system)
        # nothing to change when it's already written that way
        if conv and conv["unit"] == (unit or "").strip().lower() and abs(conv["amount"] - amt) < 1e-9:
            conv = None
    if conv:
        out.update(conv)
        out["measure"] = want
        out["approx"] = want != kind and density_name(line["name"]) != "water"
        a, u = amount_text(amt, unit)
        out["original"] = f"{a} {u}".strip()
    elif want in MEASURES and kind in MEASURES:
        out["measure"] = kind
    a, u = amount_text(out["amount"], out["unit"])
    out["text_amount"], out["text_unit"] = a, u
    opts = {}
    for m in MEASURES:
        r = _render(g, ml, m, system)
        opts[m] = (" ".join(x for x in amount_text(r["amount"], r["unit"]) if x)) if r else None
    out["options"] = opts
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


# numbers in steps: digits, or words ("una hora", "dos minutos", "an hour")
_TWORDS = {"un": 1, "una": 1, "uno": 1, "an": 1, "one": 1, "dos": 2, "two": 2, "tres": 3, "three": 3,
           "cuatro": 4, "four": 4, "cinco": 5, "five": 5, "seis": 6, "six": 6, "siete": 7, "seven": 7,
           "ocho": 8, "eight": 8, "nueve": 9, "nine": 9, "diez": 10, "ten": 10, "doce": 12, "twelve": 12,
           "quince": 15, "fifteen": 15, "veinte": 20, "twenty": 20, "treinta": 30, "thirty": 30,
           "cuarenta": 40, "forty": 40, "cuarenta y cinco": 45, "forty-five": 45, "sesenta": 60, "sixty": 60}
_TNUM = (r"(?:\d+(?:[.,]\d+)?|(?<![a-záéíóúñ])(?:"
         + "|".join(sorted((re.escape(w) for w in _TWORDS), key=len, reverse=True))
         + r")(?![a-záéíóúñ]))")
_L = r"(?![a-záéíóúñ])"   # a Latin unit ends its word ("5 m" isn't minutes, "minutos" isn't "min" + "utos")
_TH = rf"(?:(?:hours?|hrs?|horas?|hs|h){_L}|時間)"
_TM = rf"(?:(?:minutes?|mins?|minutos?|min\.?|m){_L}|分)"
_TS = rf"(?:(?:seconds?|secs?|segundos?|seg|s){_L}|秒)"
_TUNIT = rf"(?:{_TH}|(?:minutes?|mins?|minutos?){_L}|分|{_TS})"
# one time made of parts: "1 hora y 30 minutos", "1 h 30", "1h30", "1時間30分", "2 horas y media";
# and times said in words: "media hora", "half an hour", "un cuarto de hora"
_COMPOUND_RE = re.compile(
    rf"(?P<h>{_TNUM})\s*{_TH}\s*,?\s*(?:"
    rf"(?:y|and|con|&)\s*(?:(?P<half>media|(?:a\s+)?half){_L}|(?P<m>\d+)\s*{_TM})"
    rf"|(?P<m2>\d{{1,2}})(?:\s*{_TM}|(?=\s*(?:[.,;:)!]|$)))"
    rf"|(?P<m3>\d{{2}})(?!\d))"
    rf"|(?P<halfhour>media\s+hora|half\s+an\s+hour){_L}"
    rf"|(?P<quarter>un\s+cuarto\s+de\s+hora|(?:a\s+)?quarter\s+of\s+an\s+hour){_L}",
    re.IGNORECASE)
_SINGLE_RE = re.compile(rf"(?P<a>{_TNUM})\s*(?P<u>{_TUNIT})", re.IGNORECASE)
_RSEP = r"\s*(?:-|–|—|~|〜|(?:to|or|a|o)(?![a-záéíóúñ]))\s*"
# "4-6 h", "20 a 30 minutos", "dos a tres horas": the unit comes once, at the end
_SHARED_RE = re.compile(rf"(?P<a>{_TNUM}){_RSEP}(?P<b>{_TNUM})\s*(?P<u>{_TUNIT})", re.IGNORECASE)
_RSEP_RE = re.compile(_RSEP, re.IGNORECASE)
_TSTART_RE = re.compile(rf"{_TNUM}|(?<![a-záéíóúñ])(?:media|half|a\s+quarter|quarter)(?![a-záéíóúñ])", re.IGNORECASE)


def _tnum(s: str) -> float:
    s = s.strip().lower()
    return float(_TWORDS[s]) if s in _TWORDS else float(s.replace(",", "."))


def _tmult(u: str) -> int:
    u = u.lower()
    if u.startswith("h") or u == "時間":
        return 3600
    if u.startswith("s") or u == "秒":
        return 1
    return 60


def _duration(text: str, i: int):
    """The time that starts at text[i], as (end, seconds), or None."""
    m = _COMPOUND_RE.match(text, i)
    if m:
        if m["halfhour"]:
            return m.end(), 1800
        if m["quarter"]:
            return m.end(), 900
        mins = 30 if m["half"] else int(m["m"] or m["m2"] or m["m3"])
        return m.end(), int(_tnum(m["h"]) * 3600 + mins * 60)
    m = _SINGLE_RE.match(text, i)
    if m:
        return m.end(), int(_tnum(m["a"]) * _tmult(m["u"]))
    return None


def timers(text: str) -> list[dict]:
    """'Bulk ferment 4-6 h, rest 30 min' -> [{label, seconds, max_seconds}].

    A range ("4-6 h", "45 min - 1 h", "20 a 30 minutos", "1 h 30 - 2 h") gives the
    short end in seconds and the long end in max_seconds. "1 hora y 30 minutos",
    "1 h 30" and "media hora" are one timer each.
    """
    out, i = [], 0
    while True:
        m = _TSTART_RE.search(text, i)
        if not m:
            break
        start = m.start()
        shared = _SHARED_RE.match(text, start)
        if shared:
            mult = _tmult(shared["u"])
            end, sec, mx = shared.end(), int(_tnum(shared["a"]) * mult), int(_tnum(shared["b"]) * mult)
        else:
            d = _duration(text, start)
            if not d:
                i = m.end()
                continue
            (end, sec), mx = d, None
            sep = _RSEP_RE.match(text, end)
            d2 = _duration(text, sep.end()) if sep else None
            if d2:
                end, mx = d2
        if mx is not None and mx < sec:
            sec, mx = mx, sec
        if mx == sec:
            mx = None
        i = end
        if sec <= 0 or (mx or sec) > 72 * 3600:
            continue
        out.append({"label": text[start:end].strip(), "seconds": sec, "max_seconds": mx,
                    "start": start, "end": end})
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
        # In a recipe made of parts, baker's % belongs to the parts with flour (the dough),
        # not to the filling or the frying oil.
        part = list(range(len(lines)))
        if any(l.get("section") for l in lines):
            floury = {l.get("section") for l in lines if "flour" in l["name"].lower()}
            part = [i for i, l in enumerate(lines) if l.get("section") in floury]
        try:
            bp = scaling.bakers_percentages([lines[i] for i in part])
            bakers = [None] * len(lines)
            for i, r in zip(part, bp["ingredients"]):
                bakers[i] = r["bakers_percent"]
        except ValueError:
            bakers = None
    for row, pct in zip(shown, bakers or []):
        if pct is not None:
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
    texts = recipe.get("steps", [])
    titles = sections.step_section_titles(len(texts), recipe.get("step_sections"))
    steps = [{"text": s, "timers": timers(s), "section": titles[i],
              "heading": titles[i] if titles[i] and (i == 0 or titles[i - 1] != titles[i]) else None}
             for i, s in enumerate(texts)]
    return {
        "recipe": recipe,
        "factor": round(f, 6),
        "scale": scale,
        "servings": round(base_serv * f, 2),
        "times": {k: {"minutes": recipe[k], "text": times.range_text(recipe[k], recipe.get(times.MAX_OF[k])),
                      **({"max_minutes": recipe[times.MAX_OF[k]]} if recipe.get(times.MAX_OF[k]) else {})}
                  for k in times.FIELDS if recipe.get(k)},
        "mode": mode,
        "ingredients": shown,
        "total_grams": round(total, 1) if total else None,
        "has_bakers": bool(bakers),
        "steps": steps,
        "caveats": caveats,
        "altitude": alt,
    }
