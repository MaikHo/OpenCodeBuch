$ErrorActionPreference = "Stop"

Write-Host "== Git-Status =="
git status --short

Write-Host "`n== Diff-Pruefung =="
git diff --check

Write-Host "`n== Diff-Statistik =="
git diff --stat
