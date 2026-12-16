#!/usr/bin/env bash
# Render every md_clayff/<system>/frames.lammpstrj under the current folder into ./movies/<system>.{mp4,webm,_poster.png}
# Usage: cd ~/olivine_md_v2/topic1_fm_benchmark && bash ~/movie_kit/make_movies.sh [extra render_movie.py options]
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
shopt -s nullglob
trajs=(md_clayff/*/frames.lammpstrj)
if [ ${#trajs[@]} -eq 0 ]; then echo "no md_clayff/*/frames.lammpstrj found under $(pwd)"; exit 1; fi
mkdir -p movies
for t in "${trajs[@]}"; do
  name="$(basename "$(dirname "$t")")"
  echo "=== $name"
  python "$here/render_movie.py" "$t" --out "movies/$name" --bonds "$@"
done
ls -lh movies
