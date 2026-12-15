#!/usr/bin/env bash
# model-anything-3d installer for macOS and Linux.
# Copies the English skill into every detected agent skill folder and runs
# the dependency bootstrap.
set -euo pipefail

SKIP_DEPS=0
SPANISH=0
for arg in "$@"; do
  case "$arg" in
    --skip-dependencies) SKIP_DEPS=1 ;;
    --spanish) SPANISH=1 ;;
    *) echo "Unknown option: $arg"; echo "Usage: ./install.sh [--skip-dependencies] [--spanish]"; exit 2 ;;
  esac
done

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SRC="$ROOT/skill/model-anything-3d"
if [ ! -d "$SRC" ]; then
  echo "Skill folder not found: $SRC"
  exit 1
fi

TARGETS=()
for base in "$HOME/.dsh" "$HOME/.claude" "$HOME/.codex" "$HOME/.opencode" "$HOME/.config/opencode"; do
  if [ -d "$base" ]; then
    mkdir -p "$base/skills"
    TARGETS+=("$base/skills")
  fi
done

if [ "${#TARGETS[@]}" -eq 0 ]; then
  echo "No agent skill folder was detected."
  echo "Copy the folder 'skill/model-anything-3d' into your agent's skills directory and run scripts/bootstrap.sh."
  exit 1
fi

for target in "${TARGETS[@]}"; do
  dest="$target/model-anything-3d"
  rm -rf "$dest"
  cp -R "$SRC" "$dest"
  echo "Installed English skill: $dest"
  if [ "$SPANISH" -eq 1 ]; then
    es="$ROOT/skill/es/modelar-cualquier-cosa-3d"
    if [ -d "$es" ]; then
      rm -rf "$target/modelar-cualquier-cosa-3d"
      cp -R "$es" "$target/modelar-cualquier-cosa-3d"
      echo "Installed Spanish skill: $target/modelar-cualquier-cosa-3d"
    else
      echo "Spanish skill folder not found: $es"
    fi
  fi
done

if [ "$SKIP_DEPS" -eq 0 ]; then
  echo
  echo "Running dependency bootstrap..."
  bash "$SRC/scripts/bootstrap.sh"
else
  echo
  echo "Dependencies skipped. Run scripts/bootstrap.sh from the installed skill when you are ready."
fi

echo
echo "Done. Restart your agent app so it discovers the new skill."
echo "Then ask, for example:  I want an iPhone 18."
