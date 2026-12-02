# Voynich-Analyse-Framework

Reproduzierbares Framework zum Pre-Registrieren und Testen von Hypothesen über den Text des
Voynich-Manuskripts (Beinecke MS 408). Regeln: `CLAUDE.md`. Stand: `TASKS.md`.
Hypothesen: `hypotheses.md`. Datenquellen: `data/README.md`.

```
uv sync
uv run python -I src/extract_pages.py      # PDF -> data/pages/*.png + figures/contact/
uv run python -I src/build_folio_map.py    # -> data/folio_map.csv
```
