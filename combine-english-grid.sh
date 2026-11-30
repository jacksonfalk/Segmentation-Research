#!/bin/bash
set -euo pipefail

cd "$HOME/projects/def-emd/falkjack/Segmentation-Research"
contexts=(5 10 20 50 100 200 500)
dims=(5 10 20 50 100 200 500)

for segment in gold seg rand; do
  output="res/modern-Eng-${segment}-full-grid.tsv"
  first=1

  for dim in "${dims[@]}"; do
    for context in "${contexts[@]}"; do
      input="res/modern-Eng-${segment}-ctx${context}-dim${dim}.tsv"
      if [[ ! -s "$input" ]]; then
        echo "Missing or empty result: $input" >&2
        exit 1
      fi

      if (( first )); then
        cat "$input" > "$output"
        first=0
      else
        tail -n +2 "$input" >> "$output"
      fi
    done
  done
done
