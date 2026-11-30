#!/bin/bash
#SBATCH --account=def-emd
#SBATCH --job-name=english-grid
#SBATCH --time=02:00:00
#SBATCH --mem=8G
#SBATCH --cpus-per-task=1
#SBATCH --array=0-146%3
#SBATCH --output=logs/english-grid-%A_%a.out
#SBATCH --error=logs/english-grid-%A_%a.err

set -euo pipefail

cd "$HOME/projects/def-emd/falkjack/Segmentation-Research"
module load python/3.10.13
source "$HOME/Segmentation-Research/.venv/bin/activate"

segments=(gold seg rand)
contexts=(5 10 20 50 100 200 500)
dims=(5 10 20 50 100 200 500)

task_id="$SLURM_ARRAY_TASK_ID"
n_contexts=${#contexts[@]}
n_dims=${#dims[@]}
tasks_per_segment=$((n_contexts * n_dims))

segment_index=$((task_id / tasks_per_segment))
parameter_index=$((task_id % tasks_per_segment))
dim_index=$((parameter_index / n_contexts))
context_index=$((parameter_index % n_contexts))

segment="${segments[$segment_index]}"
dim="${dims[$dim_index]}"
context="${contexts[$context_index]}"

python modern/run.py Eng "$segment" \
  --contexts "$context" \
  --dims "$dim" \
  --seed 0 \
  --output "res/modern-Eng-${segment}-ctx${context}-dim${dim}.tsv"
