#!/usr/bin/env bash
# Copy the live skills and the info note into this repo.
#   ./sync.sh              copy, then show what changed (nothing is committed)
#   ./sync.sh push "text"  copy, commit with that message, and push to GitHub
set -euo pipefail
cd "$(dirname "$(realpath "$0")")"
LIVE="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/skills"
NOTE="$HOME/work/notes/orchestrate-info.md"
SKILLS=(orchestrate cleanup refrain ignore)

if [[ $# -gt 0 && ( "$1" != push || $# -ne 2 || -z "$2" ) ]]; then
  sed -n '2,4p' "$0"; exit 2
fi
# Check everything first, so a missing skill can't wipe its copy here.
for s in "${SKILLS[@]}"; do
  [[ -f "$LIVE/$s/SKILL.md" ]] || { echo "missing: $LIVE/$s/SKILL.md; nothing copied"; exit 1; }
done
for s in "${SKILLS[@]}"; do
  mkdir -p "skills/$s"
  rsync -a --delete --exclude __pycache__ "$LIVE/$s/" "skills/$s/"
done
if [[ -f "$NOTE" ]]; then cp -p "$NOTE" docs/orchestrate-info.md; fi

if [[ "${1:-}" == push ]]; then
  git add -- skills docs
  git diff --cached --quiet -- skills docs || git commit -m "$2" -- skills docs
  # Use the gh login, since plain git has none set up for GitHub.
  git -c credential.helper= -c credential.helper='!gh auth git-credential' push
else
  git status --short -- skills docs
  git --no-pager diff --stat -- skills docs
fi
