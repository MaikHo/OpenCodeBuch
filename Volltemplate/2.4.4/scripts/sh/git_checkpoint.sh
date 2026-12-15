#!/usr/bin/env sh
set -eu
printf '%s\n' '== Git-Status =='
git status --short
printf '\n%s\n' '== Diff-Pruefung =='
git diff --check
printf '\n%s\n' '== Diff-Statistik =='
git diff --stat
