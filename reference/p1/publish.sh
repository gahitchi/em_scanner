#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
command -v gh >/dev/null || { echo 'Install GitHub CLI (Arch: sudo pacman -S github-cli), then gh auth login.' >&2; exit 1; }
command -v git >/dev/null
name=electromagnetic-observatory
owner=$(gh api user --jq .login)
if gh repo view "$owner/$name" >/dev/null 2>&1; then
  echo "Repository $owner/$name already exists; refusing to alter it." >&2; exit 1
fi
if [[ -e .git ]]; then echo 'Run from fresh extracted project, not an existing git repository.' >&2; exit 1; fi
git init -b main
git add -- .
git commit -m 'Initial P0 and P1 engineering baseline and synthetic reference tests'
gh repo create "$owner/$name" --private --source=. --remote=origin --push
