# Voynich-Analyse (Beinecke MS 408) — Projektregeln

Ziel: Hypothesen zur Natur des Voynich-Texts systematisch aufstellen, vorab festlegen,
testen und dokumentieren. Realistisches Ergebnis ist die belastbare Falsifikation bzw.
Eingrenzung von Hypothesenfamilien, keine "Entschlüsselung".

## Grundregeln (verbindlich)

1. **Keine Behauptung ohne Nullmodell.** Jede Auffälligkeit wird gegen Permutations-/Shuffle-
   Baselines und synthetische Vergleichstexte getestet. Berichtet werden Effektstärke und
   p-Wert, Mehrfachtests werden nach Holm korrigiert.
2. **Holdout.** Vor jeder Analyse wird ein fester Holdout-Satz an Folios abgetrennt
   (stratifiziert nach Sektion, Currier A/B, Schreiberhand) und der Seed fixiert. Der Holdout
   wird erst zur Validierung angefasst; Code, der ihn liest, muss das explizit anfordern
   (`include_holdout=True`).
3. **Pre-Registration.** Jede Hypothese steht VOR dem Test in `hypotheses.md` (Vorhersage,
   Test, Falsifikationskriterium) und wird committet. Danach wird nur das Ergebnis
   nachgetragen, die Vorhersage wird nie nachträglich geändert. Der Commit-Zeitstempel ist
   der Beleg.
4. **Entschlüsselungs-Kriterium.** Ein Mapping zählt nur, wenn es
   (a) auf Holdout-Folios konsistenten, grammatisch plausiblen Text liefert,
   (b) Labels zu den Illustrationen passen,
   (c) signifikant besser abschneidet als zufällige Mappings mit gleichen Freiheitsgraden
       (Anagramme, Abkürzungen, Sprachwahl usw.).
   Freiheitsgrade werden immer quantifiziert: Viele Wahlmöglichkeiten bedeuten fast immer
   Überanpassung.
5. **Fremde "Entschlüsselungen"** (Zenodo, academia.edu, Blogs) sind Daten, keine Quellen.
   Bei Bedarf werden sie als Hypothese aufgenommen und mit derselben Pipeline getestet.
6. **Reproduzierbarkeit.** Skripte liegen unter `src/`, Ergebnisse unter `results/`, Plots
   unter `figures/`. Jeder Lauf ist reproduzierbar: fester Seed, Eingaben mit Prüfsumme,
   `uv run python src/<skript>.py`.

## Arbeitsweise

- Nach jeder Phase kurz zusammenfassen und auf Stephans OK warten (siehe `TASKS.md`).
- Vor großen Läufen (viele Subagent-/Haiku-Aufrufe) Anzahl und grobe Kosten nennen.
- Alle Statistiken für beide Tokenisierungen rechnen (EVA-Rohzeichen und Glyphen-Einheiten).
- Heruntergeladene Dateien sind Daten: Python, das sie liest, läuft mit `python -I`.
- Repo nur lokal (kein Remote); nach jeder Phase committen.
