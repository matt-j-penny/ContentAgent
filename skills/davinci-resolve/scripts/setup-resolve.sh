#!/usr/bin/env bash
# Install the pinned DaVinci Resolve MCP server (samuelgursky/davinci-resolve-mcp, MIT)
# and register it with Claude Code and Claude Desktop when they are installed.
# Prints the server config for any other MCP client. Safe to re-run.
#
#   macOS, Linux (native Resolve at /opt/resolve) and Windows from Git Bash.
#   WSL2 is not supported: Resolve's scripting library loads in-process.
#
# Install folder: $CONTENTAGENT_TOOLS (default ~/.contentagent-tools)/davinci-resolve-mcp
set -euo pipefail

REPO_URL="https://github.com/samuelgursky/davinci-resolve-mcp.git"
PIN="6cdbe388c68ce992322ac293fc3e50c945b5b1f9"   # tag v2.72.0; this code was verified on Resolve Studio 21.0.3.7
TOOLS="${CONTENTAGENT_TOOLS:-$HOME/.contentagent-tools}"
VENDOR="$TOOLS/davinci-resolve-mcp"
NAME="davinci-resolve"

say()  { printf '%s\n' "$*"; }
fail() { printf 'ERROR: %s\n' "$*" >&2; exit 1; }

OS="$(uname -s)"
IS_WINDOWS=0
if [[ "$OS" == "Linux" ]] && grep -qi microsoft /proc/version 2>/dev/null; then
  fail "WSL2 can't drive a Windows-side Resolve. Run this from Git Bash on Windows instead."
fi
case "$OS" in
  Darwin)
    APP_PATH="/Applications/DaVinci Resolve/DaVinci Resolve.app"
    SCRIPT_API="/Library/Application Support/Blackmagic Design/DaVinci Resolve/Developer/Scripting"
    SCRIPT_LIB="$APP_PATH/Contents/Libraries/Fusion/fusionscript.so"
    DESKTOP_CONFIG="$HOME/Library/Application Support/Claude/claude_desktop_config.json"
    ;;
  Linux)
    APP_PATH="/opt/resolve"
    SCRIPT_API="/opt/resolve/Developer/Scripting"
    SCRIPT_LIB="/opt/resolve/libs/Fusion/fusionscript.so"
    DESKTOP_CONFIG=""
    ;;
  MINGW*|MSYS*)
    IS_WINDOWS=1
    APP_PATH="/c/Program Files/Blackmagic Design/DaVinci Resolve/Resolve.exe"
    SCRIPT_API="/c/ProgramData/Blackmagic Design/DaVinci Resolve/Support/Developer/Scripting"
    SCRIPT_LIB="/c/Program Files/Blackmagic Design/DaVinci Resolve/fusionscript.dll"
    DESKTOP_CONFIG="${APPDATA:-}/Claude/claude_desktop_config.json"
    ;;
  *) fail "unsupported OS: $OS (on Windows, run this from Git Bash)" ;;
esac
[[ -e "$APP_PATH" ]] || say "WARNING: DaVinci Resolve not found at $APP_PATH. Install it, then re-run."

command -v git >/dev/null 2>&1 || fail "git is required."
PY=python3; "$PY" -c '' 2>/dev/null || PY=python
"$PY" -c '' 2>/dev/null || fail "Python 3 is required."

mkdir -p "$TOOLS"
if [[ ! -d "$VENDOR/.git" ]]; then
  say "[server] cloning davinci-resolve-mcp..."
  git clone --quiet "$REPO_URL" "$VENDOR"
fi
if [[ "$(git -C "$VENDOR" rev-parse HEAD)" != "$PIN" ]]; then
  say "[server] checking out pinned build ${PIN:0:7}..."
  git -C "$VENDOR" fetch --quiet origin
  git -C "$VENDOR" -c advice.detachedHead=false checkout --quiet "$PIN"
fi
venv_py() {
  if [[ -e "$VENDOR/venv/Scripts/python.exe" ]]; then echo "$VENDOR/venv/Scripts/python.exe"
  else echo "$VENDOR/venv/bin/python"; fi
}
if [[ ! -x "$(venv_py)" ]]; then
  say "[server] building its Python environment (one time)..."
  (cd "$VENDOR" && "$PY" install.py --clients manual)
fi
VENV_PY="$(venv_py)"
[[ -x "$VENV_PY" ]] || fail "no venv python after install.py; run '$PY install.py --clients manual' in $VENDOR and read its output"
say "[server] ready at $VENDOR (pinned ${PIN:0:7})"

if [[ "$IS_WINDOWS" -eq 1 ]]; then
  J_PY="$(cygpath -m "$VENV_PY")"; J_SERVER="$(cygpath -m "$VENDOR/src/server.py")"
  J_API="$(cygpath -m "$SCRIPT_API")"; J_LIB="$(cygpath -m "$SCRIPT_LIB")"
else
  J_PY="$VENV_PY"; J_SERVER="$VENDOR/src/server.py"; J_API="$SCRIPT_API"; J_LIB="$SCRIPT_LIB"
fi
ENTRY="$("$PY" -c '
import json, sys
py, server, api, lib = sys.argv[1:5]
print(json.dumps({"command": py, "args": [server],
                  "env": {"RESOLVE_SCRIPT_API": api, "RESOLVE_SCRIPT_LIB": lib, "PYTHONPATH": api + "/Modules"}}))
' "$J_PY" "$J_SERVER" "$J_API" "$J_LIB")"

if command -v claude >/dev/null 2>&1; then
  claude mcp remove -s user "$NAME" >/dev/null 2>&1 || true
  claude mcp add-json -s user "$NAME" "$ENTRY" >/dev/null && say "[client] Claude Code: added '$NAME' (user scope)"
fi
if [[ -n "$DESKTOP_CONFIG" && -d "$(dirname "$DESKTOP_CONFIG")" ]]; then
  [[ -f "$DESKTOP_CONFIG" ]] && cp "$DESKTOP_CONFIG" "$DESKTOP_CONFIG.bak"
  "$PY" - "$DESKTOP_CONFIG" "$NAME" "$ENTRY" <<'PY'
import json, os, sys
path, name, entry = sys.argv[1:4]
cfg = json.load(open(path)) if os.path.exists(path) else {}
cfg.setdefault("mcpServers", {})[name] = json.loads(entry)
with open(path, "w") as fh:
    json.dump(cfg, fh, indent=2)
    fh.write("\n")
PY
  say "[client] Claude Desktop: added '$NAME' (previous config saved as .bak)"
fi

say ""
say "For any other MCP client, add this server as \"$NAME\":"
say "$ENTRY"
say ""
say "Next: restart your AI app, open DaVinci Resolve, and ask for the Resolve version."
say "The free edition of Resolve also needs the server's in-app bridge script (see $VENDOR docs)."
