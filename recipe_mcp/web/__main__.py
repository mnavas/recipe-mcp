"""Start the Cookbook.

    python -m recipe_mcp.web [serve] [--port 8765] [--local]   run here, print the links
    python -m recipe_mcp.web open                              start in the background if needed, open it
    python -m recipe_mcp.web stop                              stop the background Cookbook
"""

from __future__ import annotations

import argparse
import os
import shutil
import signal
import subprocess
import sys
import threading
import time
import urllib.request
import webbrowser
from pathlib import Path

DEFAULT_PORT = 8765


def _answers(port: int) -> bool:
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/state", timeout=1.5) as r:
            return r.status == 200
    except Exception:  # noqa: BLE001
        return False


def _pidfile() -> Path:
    from .app import kitchen
    return kitchen().data_dir / "cookbook.pid"


def serve(port: int, local: bool) -> int:
    import uvicorn

    from . import app as appmod
    k = appmod.kitchen()
    k.port = port
    k.lan_ip = None if local else appmod.lan_ip()
    host = "127.0.0.1" if local else "0.0.0.0"

    def announce():
        for _ in range(100):
            if _answers(port):
                break
            time.sleep(0.1)
        print("\n  Cookbook is ready", flush=True)
        print(f"  On this computer:  http://localhost:{port}", flush=True)
        if local:
            print("  Phones and tablets: off (started with --local)", flush=True)
        elif k.lan_ip:
            print(f"  On your phone:     http://{k.lan_ip}:{port}/?key={k.settings['key']}", flush=True)
            print("                     (or press “Open on your phone” in the Cookbook for a QR code)",
                  flush=True)
        else:
            print("  On your phone:     no network found (connect to Wi-Fi and restart)", flush=True)
        print(f"  Recipes:           {k.recipes.dir}\n", flush=True)
    threading.Thread(target=announce, daemon=True).start()
    _pidfile().write_text(str(os.getpid()))
    try:
        uvicorn.run(appmod.create_app(), host=host, port=port, log_level="warning",
                    timeout_graceful_shutdown=2)
    finally:
        try:
            if _pidfile().read_text().strip() == str(os.getpid()):
                _pidfile().unlink()
        except OSError:
            pass
    return 0


def open_(port: int, local: bool) -> int:
    url = f"http://localhost:{port}/"
    if not _answers(port):
        log = _pidfile().with_name("cookbook.log")
        args = [sys.executable, "-m", "recipe_mcp.web", "serve", "--port", str(port)]
        if local:
            args.append("--local")
        # Windows: no console window, and closing the terminal doesn't stop the Cookbook
        quiet = {"creationflags": subprocess.CREATE_NO_WINDOW} if sys.platform == "win32" else {}
        with open(log, "ab") as fh:
            subprocess.Popen(args, cwd=str(Path(__file__).resolve().parents[2]),
                             stdout=fh, stderr=fh, stdin=subprocess.DEVNULL,
                             start_new_session=True, **quiet)
        for _ in range(100):
            if _answers(port):
                break
            time.sleep(0.15)
        else:
            print(f"The Cookbook didn't start. See {log}", file=sys.stderr)
            return 1
    print(f"Cookbook: {url}")
    if not (shutil.which("xdg-open") and subprocess.call(
            ["xdg-open", url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) == 0):
        webbrowser.open(url)          # Windows and macOS
    return 0


def stop() -> int:
    p = _pidfile()
    try:
        pid = int(p.read_text().strip())
    except (OSError, ValueError):
        print("The Cookbook isn't running in the background.")
        return 0
    try:
        os.kill(pid, signal.SIGTERM)
        print("Stopped the Cookbook.")
    except OSError:                    # Windows has no ProcessLookupError for this
        print("The Cookbook wasn't running.")
    try:
        p.unlink()
    except OSError:
        pass
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="cookbook", description="Your recipes, with Claude beside them.")
    ap.add_argument("command", nargs="?", default="serve", choices=["serve", "open", "stop"])
    ap.add_argument("--port", type=int, default=int(os.environ.get("COOKBOOK_PORT", DEFAULT_PORT)))
    ap.add_argument("--local", action="store_true", help="only this computer (no phone link)")
    a = ap.parse_args(argv)
    if a.command == "open":
        return open_(a.port, a.local)
    if a.command == "stop":
        return stop()
    return serve(a.port, a.local)


if __name__ == "__main__":
    sys.exit(main())
