#!/usr/bin/env sh
set -eu

work=${WORK_DIR:-work/run}
output=${OUTPUT_FILE:-output/final.md}
count=0
for chunk in "$work"/chunks/chunk-*; do
    [ -f "$chunk" ] || continue
    count=$((count + 1))
    result="$work/results/${chunk##*/}.md"
    [ -f "$result" ] && [ -s "$result" ] || { echo "Fehlendes Ergebnis: $result" >&2; exit 1; }
done
[ "$count" -gt 0 ] || { echo "Keine erwarteten Chunks in $work." >&2; exit 1; }
mkdir -p "$(dirname "$output")"
tmp=$(mktemp "$output.tmp.XXXXXXXX")
trap 'rm -f -- "$tmp"' EXIT
for chunk in "$work"/chunks/chunk-*; do
    [ -f "$chunk" ] || continue
    cat "$work/results/${chunk##*/}.md" >>"$tmp"
    printf '\n' >>"$tmp"
done
mv -f -- "$tmp" "$output"
printf 'Finalisierung erfolgreich: %s (%s Chunks)\n' "$output" "$count"
