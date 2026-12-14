@echo off
setlocal

echo == Git-Status ==
git status --short
if errorlevel 1 exit /b %errorlevel%

echo.
echo == Diff-Pruefung ==
git diff --check
if errorlevel 1 exit /b %errorlevel%

echo.
echo == Diff-Statistik ==
git diff --stat
exit /b %errorlevel%
