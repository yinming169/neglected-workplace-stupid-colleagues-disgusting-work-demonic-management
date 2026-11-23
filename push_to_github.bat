@echo off
chcp 65001 >nul
set DEFAULT_REPO=https://github.com/yinming169/neglected-workplace-stupid-colleagues-disgusting-work-animalistic-management.git
set /p REPO_URL=请输入 GitHub 仓库地址（直接回车使用默认 %DEFAULT_REPO%）: 
if "%REPO_URL%"=="" set REPO_URL=%DEFAULT_REPO%

if not exist .git (
  git init
  git branch -M main
)
git remote remove origin 2>nul
git remote add origin %REPO_URL%
git add .
git commit -m "refactor: v4 clean structure, fix broken imports/CLI/R10 audit and deduplicate"
echo.
echo 正在推送至 %REPO_URL% ...
git push -u origin main
if errorlevel 1 (
  echo.
  echo [提示] 如果远程仓库已有旧提交导致 non-fast-forward，可执行：
  echo        git pull origin main --allow-unrelated-histories  或  git push -u origin main --force
)
pause
