"""Run Claude Code headless with the recipe tools, for the Cookbook's chat panel.

Each message runs ``claude -p`` once, resuming the same Claude session, with
only this project's MCP server connected (no shell, no file access). Output is
the ``stream-json`` event stream, turned into small UI events here.
"""

from __future__ import annotations

import asyncio
import json
import os
import shutil
import sys
from pathlib import Path
from typing import AsyncIterator

REPO = Path(__file__).resolve().parents[2]
SERVER = "recipes"                       # MCP server name -> tool prefix mcp__recipes__

MODELS = {
    "sonnet": "Sonnet — quick and good (recommended)",
    "opus": "Opus — most careful, slower",
    "haiku": "Haiku — fastest, simplest",
}

FRIENDLY = {
    "list_recipes": "Looking through your recipes",
    "set_ingredient_measure": "Changing how {recipe} measures an ingredient",
    "list_recipe_photos": "Looking at the photos of {recipe}",
    "add_recipe_photo": "Adding a photo to {recipe}",
    "update_recipe_photo": "Changing a photo of {recipe}",
    "remove_recipe_photo": "Taking a photo off {recipe}",
    "search_recipes": "Searching your recipes",
    "get_recipe": "Reading {recipe}",
    "save_recipe": "Saving {name}",
    "update_recipe": "Changing {recipe}",
    "delete_recipe": "Deleting {recipe}",
    "set_recipe_ingredient_unit": "Changing a unit in {recipe}",
    "scale_stored_recipe": "Scaling {recipe}",
    "scale_recipe": "Scaling amounts",
    "bakers_percentages": "Working out baker's percentages",
    "apply_bakers_percentages": "Turning percentages into grams",
    "recipe_to_percentages": "Working out percentages",
    "weight_to_volume": "Converting weight to volume",
    "volume_to_weight": "Converting volume to weight",
    "convert_weight": "Converting weights",
    "convert_volume": "Converting volumes",
    "count_to_weight": "Weighing whole items",
    "weight_to_count": "Counting whole items",
    "convert_temperature": "Converting temperature",
    "oven_temperature": "Checking the oven temperature",
    "water_boiling_point": "Checking boiling point at altitude",
    "altitude_baking_adjustments": "Adjusting for altitude",
    "convert_yeast": "Converting yeast",
    "convert_salt": "Converting salt",
    "scale_for_pan": "Fitting it to the pan",
    "start_cooking": "Starting a cooking session",
    "complete_step": "Ticking off a step",
    "cooking_status": "Checking the cooking session",
}


def claude_path() -> str | None:
    found = shutil.which("claude")
    if found:
        return found
    for p in (Path.home() / ".local/bin/claude", Path.home() / ".claude/local/claude"):
        if p.exists():
            return str(p)
    return None


def tool_label(name: str, args: dict, names: dict[str, str]) -> str:
    short = name.split("__")[-1]
    tmpl = FRIENDLY.get(short) or short.replace("_", " ").capitalize()
    rid = args.get("recipe_id") or args.get("id") or ""
    recipe = names.get(rid) or (f"“{rid}”" if rid else "the recipe")
    if rid in names:
        recipe = f"“{names[rid]}”"
    return tmpl.format(recipe=recipe, name=f"“{args.get('name', 'a recipe')}”")


def system_prompt(altitude_m: float, context: str) -> str:
    alt = (f"The cook's home altitude is {altitude_m:g} m; use the altitude tools when "
           "boiling, baking or pressure-cooking matters." if altitude_m else "")
    return f"""You are the cooking assistant built into the user's Cookbook app.
The recipes in the Cookbook are exactly the ones in your recipe tools (list_recipes,
get_recipe, save_recipe, update_recipe, ...). The page refreshes by itself when you
change a recipe, and the cook can undo your changes with one click, so when they ask
for a change, make it with the tools instead of only describing it.
- Never invent conversions, weights or temperatures: use the conversion tools.
- Changing what a dish is (vegan, gluten-free, a different size kept for good) goes
  into a NEW recipe with a clear name, unless the cook says to change the original.
- Ask before deleting a recipe.
- Keep answers short and warm, like a cook at the counter: a few lines or a short
  list. Use amounts a cook can measure. Reply in the cook's language.
- Steps are plain sentences with times written as numbers ("rest 30 min"), so the
  app can turn them into timers.
{alt}
{context}""".strip()


def _mcp_config(data_dir: str, workdir: Path) -> Path:
    cfg = {"mcpServers": {SERVER: {
        "command": sys.executable,
        "args": ["-m", "recipe_mcp"],
        "cwd": str(REPO),
        "env": {"RECIPE_MCP_DATA_DIR": data_dir, "PYTHONPATH": str(REPO)},
    }}}
    p = workdir / "mcp.json"
    p.write_text(json.dumps(cfg, indent=2))
    return p


class Run:
    """One Claude message being answered."""

    def __init__(self):
        self.proc: asyncio.subprocess.Process | None = None
        self.stopped = False

    def stop(self):
        self.stopped = True
        if self.proc and self.proc.returncode is None:
            try:
                self.proc.terminate()
            except ProcessLookupError:
                pass


async def chat(run: Run, *, message: str, data_dir: str, model: str, session: str | None,
               altitude_m: float, context: str, recipe_names: dict[str, str],
               extra_tools: list[str] | None = None,
               json_schema: dict | None = None) -> AsyncIterator[dict]:
    """Yield UI events: session, text, tool, tool_done, result, error."""
    exe = claude_path()
    if not exe:
        yield {"type": "error", "message": "Claude Code isn't installed on this computer."}
        return
    workdir = Path(data_dir) / "claude"
    workdir.mkdir(parents=True, exist_ok=True)
    cfg = _mcp_config(data_dir, workdir)
    cmd = [exe, "-p", message, "--output-format", "stream-json", "--verbose",
           "--include-partial-messages", "--mcp-config", str(cfg), "--strict-mcp-config",
           "--tools", ",".join(extra_tools or []) or "",
           "--allowedTools", f"mcp__{SERVER}", *(extra_tools or []),
           "--permission-mode", "dontAsk", "--setting-sources", "",
           "--append-system-prompt", system_prompt(altitude_m, context)]
    if model:
        cmd += ["--model", model]
    if session:
        cmd += ["--resume", session]
    if json_schema:
        cmd += ["--json-schema", json.dumps(json_schema), "--no-session-persistence"]
    env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDECODE")}
    run.proc = await asyncio.create_subprocess_exec(
        *cmd, cwd=str(workdir), env=env, stdin=asyncio.subprocess.DEVNULL,
        stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE, limit=16 * 1024 * 1024)
    tools: dict[str, dict] = {}       # tool_use id -> {name, args}
    streamed_text = False
    got_result = False
    assert run.proc.stdout
    async for raw in run.proc.stdout:
        try:
            e = json.loads(raw)
        except json.JSONDecodeError:
            continue
        t = e.get("type")
        if t == "system" and e.get("subtype") == "init":
            yield {"type": "session", "id": e.get("session_id")}
            ok = any(s.get("name") == SERVER and s.get("status") == "connected"
                     for s in e.get("mcp_servers", []))
            if not ok:
                yield {"type": "error", "message": "The recipe tools didn't start, so "
                       "Claude can't see your recipes. Check that the project's .venv works."}
        elif t == "stream_event":
            ev = e.get("event", {})
            if ev.get("type") == "content_block_delta" and ev.get("delta", {}).get("type") == "text_delta":
                streamed_text = True
                yield {"type": "text", "delta": ev["delta"]["text"]}
            elif ev.get("type") == "message_start":
                streamed_text = streamed_text  # new assistant message
        elif t == "assistant":
            for c in e.get("message", {}).get("content", []):
                if c.get("type") == "tool_use":
                    args = c.get("input") or {}
                    tools[c["id"]] = {"name": c["name"], "args": args}
                    yield {"type": "tool", "id": c["id"], "name": c["name"].split("__")[-1],
                           "label": tool_label(c["name"], args, recipe_names)}
                elif c.get("type") == "text" and not streamed_text:
                    yield {"type": "text", "delta": c.get("text", "")}
            yield {"type": "break"}
        elif t == "user":
            for c in e.get("message", {}).get("content", []) or []:
                if isinstance(c, dict) and c.get("type") == "tool_result":
                    yield {"type": "tool_done", "id": c.get("tool_use_id"),
                           "ok": not c.get("is_error")}
        elif t == "result":
            got_result = True
            yield {"type": "result", "ok": not e.get("is_error"),
                   "text": e.get("result", ""), "structured": e.get("structured_output"),
                   "cost": e.get("total_cost_usd"), "session": e.get("session_id"),
                   "subtype": e.get("subtype")}
    err = b""
    if run.proc.stderr:
        err = await run.proc.stderr.read()
    code = await run.proc.wait()
    if run.stopped:
        yield {"type": "stopped"}
    elif not got_result:
        msg = err.decode(errors="replace").strip().splitlines()[-1:] or [f"exit code {code}"]
        if "login" in msg[0].lower() or "auth" in msg[0].lower():
            hint = "Claude Code isn't signed in. Run `claude` once in a terminal to sign in."
        else:
            hint = f"Claude stopped unexpectedly: {msg[0][:300]}"
        yield {"type": "error", "message": hint}
