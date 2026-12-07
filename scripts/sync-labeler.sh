#!/usr/bin/env bash
# Recopy the batches from nw-mbp and rebuild the labeling page's data files.
#   scripts/sync-labeler.sh            # rsync + build
#   scripts/sync-labeler.sh --no-pull  # build from the local data/ only
# Then republish parts/labeler/site/ to the labeling page (index.html plus every file in site/data/).
# Overwrites local data/batch-*/; rerun parts/labels-merge/labels_merge.py afterwards.
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ "${1:-}" != "--no-pull" ]]; then
  mkdir -p data
  # The glob is expanded on nw-mbp; it matches batch folders only, so _work is never copied.
  rsync -a 'nw-mbp:/Users/don/ai570-export/batch-*' data/
  # Owners are not in the records; collect them from the pulls' meta.json files (read-only).
  ssh nw-mbp python3 - < scripts/owners_remote.py > data/owners.json.tmp && mv data/owners.json.tmp data/owners.json
fi
python3 -I parts/labeler/build_data.py data parts/labeler/site
