#!/bin/sh
# Builds the public mirror of this repository and pushes it.
# The local repository stays untouched. The mirror keeps every commit (order, dates, messages) but
#  - drops third-party material: data/raw/ (transliterations, supplements, third-party source code)
#    and the comparison-corpus texts data/corpora/*.txt and *_pages.tsv (licences differ; several
#    forbid redistribution). Fetchers and data/corpora/SOURCES.json stay, so everything can be
#    downloaded again;
#  - replaces local absolute paths and the local commit e-mail.
# Commit hashes therefore differ from the local ones; docs/commit_map.tsv maps old -> new.
# Usage: tools/publish_public.sh <work dir> <remote url>
set -eu
WORK="$1"; REMOTE="$2"
SRC="$(cd "$(dirname "$0")/.." && pwd)"
rm -rf "$WORK"; git clone -q --no-local "$SRC" "$WORK"; cd "$WORK"
printf '%s\n' '.==>.' '~==>~' \
  "regex:/private/tmp/claude-[0-9]+/[^/'\"]+/[^/'\"]+/scratchpad==>/tmp/scratchpad" > ../replace.txt
uvx git-filter-repo --force \
  --invert-paths --path data/raw --path-glob 'data/corpora/*.txt' --path-glob 'data/corpora/*_pages.tsv' \
  --replace-text ../replace.txt \
  --email-callback 'return b"smitterer@users.noreply.github.com"'
mkdir -p docs
{ printf 'local_commit\tpublic_commit\n'; tail -n +2 .git/filter-repo/commit-map | tr ' ' '\t'; } > docs/commit_map.tsv
git add docs/commit_map.tsv
git -c user.name="Stephan Mitterer" -c user.email="smitterer@users.noreply.github.com" commit -q \
  -m "Zuordnung lokaler zu oeffentlichen Commit-Hashes

Die oeffentliche Fassung laesst Fremdmaterial weg; dadurch aendern sich alle Hashes. Die in
hypotheses.md zitierten Hashes sind die lokalen, diese Tabelle uebersetzt sie."
git remote add origin "$REMOTE"
git branch -M main
echo "ready in $WORK - check, then: git -C $WORK push -u origin main"
