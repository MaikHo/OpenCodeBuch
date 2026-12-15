#!/usr/bin/env sh
set -eu

input=${1:-input/source.txt}
lines=${LINES_PER_CHUNK:-80}
work=${WORK_DIR:-work/run}
case "$lines" in ''|*[!0-9]*) echo "LINES_PER_CHUNK muss positiv sein." >&2; exit 1 ;; esac
[ "$lines" -gt 0 ] || { echo "LINES_PER_CHUNK muss positiv sein." >&2; exit 1; }
[ -f "$input" ] && [ -s "$input" ] || { echo "Eingabe fehlt oder ist leer: $input" >&2; exit 1; }
[ ! -e "$work" ] || { echo "Lauf existiert schon: $work. Neuen WORK_DIR wählen." >&2; exit 1; }
mkdir -p "$(dirname "$work")"
mkdir "$work"
mkdir "$work/chunks" "$work/results"
split -l "$lines" -a 5 - "$work/chunks/chunk-" <"$input"
printf 'Chunks: %s/chunks\nErgebnisse: %s/results\n' "$work" "$work"
