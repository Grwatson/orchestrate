#!/usr/bin/env bash
# Put the skills from this repo into ~/.claude/skills (restore, or set up a new machine).
# A live skill that differs is first copied to ~/.claude/backups/orchestrate-repo-<time>/.
set -euo pipefail
cd "$(dirname "$(realpath "$0")")"
CLAUDE="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
BACKUP="$CLAUDE/backups/orchestrate-repo-$(date +%Y-%m-%d-%H%M%S)"

mkdir -p "$CLAUDE/skills" "$CLAUDE/agents"
for src in skills/*/; do
  s="$(basename "$src")"; dest="$CLAUDE/skills/$s"
  if [[ -e "$dest" ]]; then
    if diff -rq -x __pycache__ "$src" "$dest" >/dev/null; then echo "$s: already up to date"; continue; fi
    mkdir -p "$BACKUP"; cp -a "$dest" "$BACKUP/"
    echo "$s: old version saved in $BACKUP/$s"
  fi
  mkdir -p "$dest"
  rsync -a --delete --exclude __pycache__ "$src" "$dest/"
  echo "$s: installed"
done
mkdir -p "$HOME/work/jobs" "$HOME/work/notes" "$HOME/projects"
