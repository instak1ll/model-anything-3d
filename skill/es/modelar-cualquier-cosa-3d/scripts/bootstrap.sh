#!/usr/bin/env bash
# Bootstrap for macOS and Linux: Python, uv, Blender, Node/pnpm,
# MCP for Blender, and GPT-Researcher.
set -euo pipefail
export PYTHONUTF8=1
export PYTHONIOENCODING=utf-8

CONFIG_DIR="$HOME/.model-anything-3d"
mkdir -p "$CONFIG_DIR"

log() { printf '\n[model-anything-3d] %s\n' "$*"; }
note() { printf '  %s\n' "$*"; }
have() { command -v "$1" >/dev/null 2>&1; }

OS="$(uname -s)"
SUDO=""
if [ "$(id -u)" -ne 0 ]; then SUDO="sudo"; fi
if [ "$OS" = "Darwin" ]; then
  if ! have brew; then
    echo "Homebrew is required. Install it from https://brew.sh and rerun this script."
    exit 1
  fi
elif [ "$OS" != "Linux" ]; then
  echo "This bootstrap supports macOS and Linux. On Windows use scripts\\bootstrap.ps1."
  exit 1
fi

# ---------------------------------------------------------------------------
# Python
# ---------------------------------------------------------------------------
log "Python"
if ! have python3; then
  if [ "$OS" = "Darwin" ]; then
    brew install python@3.12
  elif have apt-get; then
    $SUDO apt-get update
    $SUDO apt-get install -y python3 python3-venv
  else
    echo "Install Python 3.10 or newer and rerun this script."
    exit 1
  fi
fi
note "$(python3 --version 2>&1)"

# ---------------------------------------------------------------------------
# uv
# ---------------------------------------------------------------------------
log "uv"
if ! have uv; then
  if [ "$OS" = "Darwin" ]; then
    brew install uv
  else
    curl -LsSf https://astral.sh/uv/install.sh | sh
    export PATH="$HOME/.local/bin:$PATH"
  fi
fi
if ! have uv; then
  echo "uv is not available on PATH. Open a new terminal or add ~/.local/bin to PATH, then rerun."
  exit 1
fi
note "$(uv --version 2>&1)"

# ---------------------------------------------------------------------------
# Blender
# ---------------------------------------------------------------------------
log "Blender"
BLENDER=""
if [ "$OS" = "Darwin" ] && [ -x "/Applications/Blender.app/Contents/MacOS/Blender" ]; then
  BLENDER="/Applications/Blender.app/Contents/MacOS/Blender"
fi
if [ -z "$BLENDER" ] && have blender; then BLENDER="$(command -v blender)"; fi
if [ -z "$BLENDER" ]; then
  if [ "$OS" = "Darwin" ]; then
    brew install --cask blender
    BLENDER="/Applications/Blender.app/Contents/MacOS/Blender"
  elif have snap; then
    $SUDO snap install blender --classic
    BLENDER="$(command -v blender || true)"
  elif have apt-get; then
    $SUDO apt-get update
    $SUDO apt-get install -y blender
    BLENDER="$(command -v blender || true)"
  elif have flatpak; then
    flatpak install -y flathub org.blender.Blender
    BLENDER="$(command -v blender || true)"
  else
    echo "Blender was not installed automatically. Download it from https://www.blender.org/download/ and rerun."
    exit 1
  fi
fi
if [ -z "$BLENDER" ]; then
  echo "Blender could not be found after installation. Add it to PATH or set BLENDER_EXE."
  exit 1
fi
note "$BLENDER"

# ---------------------------------------------------------------------------
# Node and pnpm (used by the Three.js viewer)
# ---------------------------------------------------------------------------
log "Node.js and pnpm"
NODE_MAJOR=0
if have node; then
  NODE_MAJOR="$(node --version | sed 's/^v//;s/\..*//')"
fi
if [ "${NODE_MAJOR:-0}" -lt 20 ]; then
  if [ "$OS" = "Darwin" ]; then
    brew install node
  elif have apt-get; then
    curl -fsSL https://deb.nodesource.com/setup_22.x | $SUDO -E bash -
    $SUDO apt-get install -y nodejs
  else
    echo "Install Node.js 20 or newer from https://nodejs.org/ and rerun."
    exit 1
  fi
fi
if have node; then note "Node $(node --version 2>&1)"; fi
if ! have pnpm; then
  if [ "$OS" = "Darwin" ]; then
    brew install pnpm
  else
    curl -fsSL https://get.pnpm.io/install.sh | sh -
    export PATH="$HOME/.local/share/pnpm:$HOME/.local/bin:$PATH"
  fi
fi
if have pnpm; then note "pnpm $(pnpm --version 2>&1)"; else echo "pnpm is still unavailable."; fi

# ---------------------------------------------------------------------------
# MCP for Blender
# ---------------------------------------------------------------------------
log "MCP for Blender"
uvx --from mcp-for-blender mcp-for-blender install-addon
uv tool install mcp-for-blender || echo "Warning: the MCP server tool could not be installed as a persistent command."
note "MCP add-on installed. The skill's bridge can start Blender and connect."

# ---------------------------------------------------------------------------
# Deep research: GPT-Researcher
# ---------------------------------------------------------------------------
log "Deep research (GPT-Researcher)"
RESEARCH_DIR="$CONFIG_DIR/research"
VENS="$RESEARCH_DIR/.venv"
RESEARCH_PY="$VENS/bin/python"
mkdir -p "$RESEARCH_DIR"
if [ ! -x "$RESEARCH_PY" ]; then
  uv venv --python 3.12 "$VENS"
fi
if ! "$RESEARCH_PY" -c "import gpt_researcher" 2>/dev/null; then
  note "Installing gpt-researcher (this can take a few minutes)."
  uv pip install --python "$RESEARCH_PY" gpt-researcher ddgs requests beautifulsoup4
fi
"$RESEARCH_PY" -c "import gpt_researcher; print('ok')"
if [ ! -f "$CONFIG_DIR/.env.example" ]; then
  cat > "$CONFIG_DIR/.env.example" <<'EOF'
# Copy to .env and fill in your provider.
# The skill still works with your host's web tools if these stay empty.
OPENAI_API_KEY=
TAVILY_API_KEY=
# Optional:
# RETRIEVER=tavily
# FAST_LLM=openai:gpt-4o-mini
EOF
fi
note "Research Python: $RESEARCH_PY"
note "API key template: $CONFIG_DIR/.env.example"

log "Bootstrap finished"
echo "Next: python3 scripts/blender_bridge.py ping"
