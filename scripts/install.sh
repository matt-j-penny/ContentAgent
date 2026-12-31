#!/bin/sh
# Links each skill folder into the app's skills folder, so a git pull updates them in place.
set -e
repo="$(cd "$(dirname "$0")/.." && pwd)"
dest="${1:-$HOME/.claude/skills}"
mkdir -p "$dest"
# Clear links to skills that were renamed or removed from this repo.
for link in "$dest"/*; do
  if [ -L "$link" ] && [ ! -e "$link/SKILL.md" ]; then
    case "$(readlink "$link")" in "$repo"/skills/*) rm "$link" ;; esac
  fi
done
for dir in "$repo"/skills/*/; do
  [ -e "$dir/SKILL.md" ] || continue
  name="$(basename "$dir")"
  target="$dest/$name"
  desired="${dir%/}"
  if [ -L "$target" ]; then
    if [ "$(readlink "$target")" != "$desired" ]; then
      echo "Skipped $name: an existing skill link points elsewhere."
      continue
    fi
  elif [ -e "$target" ]; then
    echo "Skipped $name: an existing skill is already installed."
    continue
  fi
  ln -sfn "$desired" "$target"
done
echo "ContentAgent skills linked into $dest"
