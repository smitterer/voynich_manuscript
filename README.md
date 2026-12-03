# Voynich-Analyse-Framework

Reproduzierbares Framework zum Pre-Registrieren und Testen von Hypothesen über den Text des
Voynich-Manuskripts (Beinecke MS 408). Regeln: `CLAUDE.md`. Stand: `TASKS.md`.
Hypothesen: `hypotheses.md`. Datenquellen: `data/README.md`.

```
uv sync
uv run python -I src/extract_pages.py      # PDF -> data/pages/*.png + figures/contact/
uv run python -I src/build_folio_map.py    # -> data/folio_map.csv
```

## Öffentliche Fassung

Die öffentliche Fassung dieses Repositories enthält **kein Fremdmaterial**:

- nicht die Transliterationen des Manuskripts und nicht die übrigen Rohdaten unter `data/raw/`
  (Quellen und Prüfsummen in `data/README.md`);
- nicht die Texte der Vergleichskorpora (`data/corpora/*.txt`, `*_pages.tsv`). Ihre Lizenzen sind
  verschieden, einige erlauben keine Weitergabe. Quellen, Lizenzen und Prüfsummen stehen in
  `data/corpora/SOURCES.json`; die Skripte `src/corpora/fetch_<code>.py` laden sie neu.

Ohne diese Dateien laufen die Analysen nicht; sie müssen zuerst beschafft werden.

Die Commit-Folge ist vollständig erhalten (Reihenfolge, Zeitpunkte, Nachrichten), damit die
Anmeldung jeder Hypothese vor ihrem Test nachvollziehbar bleibt. Durch das Weglassen der Dateien haben
die Commits andere Hashes als in `hypotheses.md` zitiert; `docs/commit_map.tsv` übersetzt sie.
Erzeugt wird die Fassung mit `tools/publish_public.sh`.

Ergebnis und Einschränkungen: `results/REPORT.md`.
