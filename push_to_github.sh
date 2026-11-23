#!/usr/bin/env bash
set -e
DEFAULT_REPO="https://github.com/yinming169/neglected-workplace-stupid-colleagues-disgusting-work-animalistic-management.git"
REPO_URL="${1:-}"
if [ -z "$REPO_URL" ]; then
  read -rp "请输入 GitHub 仓库地址（直接回车使用默认 ${DEFAULT_REPO}）: " REPO_URL
fi
REPO_URL="${REPO_URL:-$DEFAULT_REPO}"

if [ ! -d .git ]; then
  git init
  git branch -M main
fi
git remote remove origin 2>/dev/null || true
git remote add origin "$REPO_URL"
git add .
git commit -m "refactor: v4 clean structure, fix broken imports/CLI/R10 audit and deduplicate" || true
git push -u origin main
