"""Sections inside a recipe: "Dough" and "Filling", "Sauce" and "Meat", "To finish"...

How they are stored (kept simple so everything else keeps working):

- Ingredients carry their section on the line itself:
      {"name": "flour", "amount": 250, "unit": "g", "section": "Dough"}
  Scaling, unit conversion and baker's percentages still see one flat list.
- Steps stay plain strings (photos, cook-along and books count them by position);
  their sections are a short list of where each one starts:
      "step_sections": [{"title": "Dough", "start": 0}, {"title": "Filling", "start": 3}]
  An entry with an empty title ends the previous section.

Ingredient sections and step sections are independent: a recipe can list
ingredients for "Dough" and "Filling" but write one method, or the other way round.

What is accepted as input (from Claude, the CLI and the editor alike):

- a heading row in the ingredient list, {"section": "Filling"} with no name,
  which applies to the lines after it (an empty title ends it);
- a line with its own "section" (or "group"), which applies to that line only;
- a heading row in the step list, {"section": "Filling"} with no text;
- a step written as {"text": "...", "section": "Filling"};
- or plain steps plus a separate step_sections list.
"""

from __future__ import annotations

import re


def title(x) -> str:
    """A clean section title: 'For the dough:' -> 'For the dough'."""
    return re.sub(r"\s+", " ", str(x or "")).strip().rstrip(":").strip()


def _heading_of(item) -> str | None:
    """The title if `item` is a heading row (a dict with a section and nothing else), else None."""
    if not isinstance(item, dict):
        return None
    if any(item.get(k) not in (None, "") for k in ("name", "text", "t", "amount")):
        return None
    for k in ("section", "heading", "title"):
        if k in item:
            return title(item[k])
    return None


# ------------------------------------------------------------------ ingredients
def normalize_ingredients(items) -> list:
    """Fold heading rows into the lines after them; keep each line's own section.

    Lines are returned as given otherwise (validation happens elsewhere)."""
    if not isinstance(items, list):
        return items
    out, current = [], ""
    for it in items:
        h = _heading_of(it)
        if h is not None:
            current = h
            continue
        if isinstance(it, dict):
            it = dict(it)
            own = it.pop("group", None)
            if "section" in it or own is not None:
                s = title(it.get("section", own))
            else:
                s = current
            if s:
                it["section"] = s
            else:
                it.pop("section", None)
        out.append(it)
    return out


def ingredient_groups(lines: list[dict]) -> list[dict]:
    """[{title, items: [{index, line}]}] for each run of lines with the same section.

    A recipe without sections gives one group with title None."""
    groups: list[dict] = []
    for i, line in enumerate(lines or []):
        s = (line.get("section") or None) if isinstance(line, dict) else None
        if not groups or groups[-1]["title"] != s:
            groups.append({"title": s, "items": []})
        groups[-1]["items"].append({"index": i, "line": line})
    return groups


def find_ingredient(lines: list[dict], name: str, section: str | None = None) -> dict:
    """The one line called `name` (in `section`, if given). Clear errors when it's ambiguous."""
    key = name.strip().lower()
    hits = [l for l in lines if l["name"].strip().lower() == key]
    if section:
        sk = title(section).lower()
        hits = [l for l in hits if (l.get("section") or "").lower() == sk]
    if not hits:
        where = f" in section {section!r}" if section else ""
        raise ValueError(f"{name!r} is not in this recipe{where}")
    if len(hits) > 1:
        secs = ", ".join(repr(l.get("section") or "(no section)") for l in hits)
        raise ValueError(f"{name!r} appears {len(hits)} times ({secs}). Say which section.")
    return hits[0]


# ------------------------------------------------------------------------ steps
def clean_step_sections(secs, n_steps: int) -> list[dict]:
    """Valid, sorted [{title, start}] for a recipe with `n_steps` steps."""
    by_start: dict[int, str] = {}
    for s in secs or []:
        if not isinstance(s, dict):
            continue
        try:
            start = int(s.get("start"))
        except (TypeError, ValueError):
            continue
        if 0 <= start < n_steps:
            by_start[start] = title(s.get("title", s.get("section", "")))
    out, prev = [], ""
    for start in sorted(by_start):
        t = by_start[start]
        if t == prev:                     # same section again: nothing new starts here
            continue
        out.append({"title": t, "start": start})
        prev = t
    return out


def normalize_steps(steps, step_sections=None) -> tuple[list[str], list[dict]]:
    """(plain step texts, step_sections) from any accepted form of steps.

    Sections written inline (heading rows or {"text", "section"}) win over `step_sections`."""
    texts: list[str] = []
    inline: list[dict] = []
    current = ""
    for s in steps or []:
        h = _heading_of(s)
        if h is not None:
            current = h
            inline.append({"title": h, "start": len(texts)})
            continue
        if isinstance(s, dict):
            text = str(s.get("text", s.get("t", "")) or "")
            if "section" in s:
                t = title(s["section"])
                if t != current:
                    inline.append({"title": t, "start": len(texts)})
                    current = t
        else:
            text = str(s)
        texts.append(text)
    used = inline if inline else (step_sections or [])
    return texts, clean_step_sections(used, len(texts))


def step_section_titles(n_steps: int, step_sections) -> list[str | None]:
    """The section title of every step (None outside any section)."""
    out: list[str | None] = [None] * n_steps
    secs = clean_step_sections(step_sections, n_steps)
    for k, s in enumerate(secs):
        end = secs[k + 1]["start"] if k + 1 < len(secs) else n_steps
        for i in range(s["start"], end):
            out[i] = s["title"] or None
    return out


def step_groups(steps: list[str], step_sections) -> list[dict]:
    """[{title, items: [{index, text}]}] for each run of steps in the same section."""
    titles = step_section_titles(len(steps or []), step_sections)
    groups: list[dict] = []
    for i, text in enumerate(steps or []):
        t = titles[i]
        if not groups or groups[-1]["title"] != t:
            groups.append({"title": t, "items": []})
        groups[-1]["items"].append({"index": i, "text": text})
    return groups


def has_sections(recipe: dict) -> bool:
    return bool(recipe.get("step_sections")) or any(
        isinstance(l, dict) and l.get("section") for l in recipe.get("ingredients") or [])
