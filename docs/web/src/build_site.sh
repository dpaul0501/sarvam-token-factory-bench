#!/usr/bin/env bash
# Regenerate docs/index.html from docs/ARTICLE.md. Run from the repo root:
#   bash docs/web/src/build_site.sh
set -euo pipefail
cd "$(dirname "$0")"
cp ../../ARTICLE.md article.md
python3 build.py        # markdown -> body.html
python3 figs.py         # charts F1-F5 -> figs.json
python3 fig6.py         # cross-provider chart F6 -> figs.json
python3 assemble_gh.py  # body + figures + chrome -> gh_index.html
mv gh_index.html ../../index.html
rm -f article.md body.html
echo "wrote docs/index.html"
