#!/usr/bin/env bash
# install-desktop.sh — add the Cookbook to the app grid (your user only, no sudo).
#   ./install-desktop.sh            install / update
#   ./install-desktop.sh --remove   remove it again (your recipes and books stay)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ID=io.github.mnavas.Cookbook
APPS="$HOME/.local/share/applications"
ICONS="$HOME/.local/share/icons/hicolor/scalable/apps"

if [ "${1:-}" = "--remove" ]; then
    "$HERE/cookbook" stop >/dev/null 2>&1 || true
    rm -f "$APPS/$ID.desktop" "$ICONS/$ID.svg" "$HOME/.local/bin/cookbook"
    update-desktop-database -q "$APPS" 2>/dev/null || true
    echo "Removed. Your recipes and books are still in ~/.local/share/recipe-mcp."
    exit 0
fi

chmod +x "$HERE/cookbook"
mkdir -p "$APPS" "$ICONS" "$HOME/.local/bin"
# Set up the environment now, so the first click opens straight away.
"$HERE/cookbook" stop >/dev/null 2>&1 || true
cp "$HERE/recipe_mcp/web/static/icon.svg" "$ICONS/$ID.svg"
ln -sf "$HERE/cookbook" "$HOME/.local/bin/cookbook"
cat > "$APPS/$ID.desktop" <<DESKTOP
[Desktop Entry]
Type=Application
Name=Cookbook
GenericName=Recipe book
Comment=Your recipes, scaled and converted, with Claude beside you
Exec="$HERE/cookbook" open
Icon=$ID
Terminal=false
Categories=Utility;Education;
Keywords=recipe;cooking;baking;cookbook;kitchen;scale;convert;
StartupNotify=false
Actions=stop;

[Desktop Action stop]
Name=Stop the Cookbook server
Exec="$HERE/cookbook" stop
DESKTOP
gtk-update-icon-cache -q -t "$HOME/.local/share/icons/hicolor" 2>/dev/null || true
update-desktop-database -q "$APPS" 2>/dev/null || true
echo "Installed. Open “Cookbook” from the app grid, or run: cookbook"
command -v claude >/dev/null || echo "Note: Claude Code (claude) isn't on PATH, so Ask Claude and Import will be off. Everything else works."
