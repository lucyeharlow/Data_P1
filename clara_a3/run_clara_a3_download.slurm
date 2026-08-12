#!/bin/bash --login
#SBATCH --job-name=clara_a3_download
#SBATCH --ntasks=2
#SBATCH --cpus-per-task=1
#SBATCH --mem=5gb
#SBATCH --time=0-00:00:50
#SBATCH --partition=Long
#SBATCH --mail-type=START,END,FAIL
#SBATCH --mail-user=katcutain@hotmail.com
#SBATCH --output=/soge-home/users/jesu4127/Data_P1/clara_a3/logs/download_clara_A3_interim_%j.out
#SBATCH --error=/soge-home/users/jesu4127/Data_P1/clara_a3/logs/download_clara_A3_interim_%j.err

set -euo pipefail

micromamba activate /hn01-home/jesu4127/miniconda3

scripts='/soge-home/users/jesu4127/Data_P1/clara_a3'
logdir='/soge-home/users/jesu4127/Data_P1/clara_a3/logs'
outdir='/soge-home/users/jesu4127/Data_P1/clara_a3/data'

mkdir -p "$logdir"
mkdir -p "$outdir"

echo "Job started at $(date)"
echo "Output directory:out_dir"

python3 "$scripts/clara_a3_cloud_fraction_download_interim_climate_record.py"

echo "Job finished at $(date)"
