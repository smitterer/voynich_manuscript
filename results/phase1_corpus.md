# Phase 1 – Korpus

Stand 2026-12-02. Reproduzieren:

```
uv run python -I src/build_corpus.py     # data/corpus.parquet, data/lines.parquet
uv run python -I src/verify_hands.py     # results/hands_verification.md
uv run python -I src/concordance.py      # results/concordance_*.csv
```

## Korpus (`data/corpus.parquet`, Quelle ZL3b-n.txt)

39.026 Wörter, 227 Seiten, 101 physische Blätter. Eine Zeile pro Wort. Die Spalten:
- Seite, Blatt, Lage, Panel, Bifolium
- Illustrationstyp (`$I`) und daraus abgeleitete Sektion
- Currier-Sprache, Hand (Davis), Currier-Hand
- Locus-Typ (Absatz, Label, Kreis, Radial), Absatz- und Zeilenposition, Trennzeichen vor dem Wort
- Unsicherheits-Flags
- beide Tokenisierungen

| Sektion | Exploration | Holdout | gesamt |
|---|---:|---:|---:|
| Herbal | 9.466 | 2.685 | 12.151 |
| Rezepte | 10.217 | 1.431 | 11.648 |
| Balneo | 5.357 | 1.600 | 6.957 |
| Kosmo | 3.420 | 62 | 3.482 |
| Pharma | 2.020 | 569 | 2.589 |
| Astro | 1.769 | 430 | 2.199 |
| **gesamt** | **32.249** | **6.777** | **39.026** |

Locus-Typen: 35.075 Wörter im Absatztext, 2.398 im Kreis, 1.199 in Labels, 354 radial.

**Sektionsregel:** `$I` H→Herbal, A/Z→Astro, C→Kosmo, B→Balneo, P→Pharma, S→Rezepte. Die
7 reinen Textseiten (`$I=T`) erhalten die Sektion ihrer Lage: f1r und f66r Herbal, f76r Balneo,
f85r1, f86v5 und f86v6 Kosmo, f116v Rezepte. 30 Seiten ohne Currier-Sprache (Astro, f57v, f65,
f116v) laufen als `currier=none`, sie werden nicht A oder B zugeschlagen.

**Unsichere Lesungen:**
- 809 Wörter haben Alternativlesungen `[a:b]`. Die Primärlesung steht in `word`, die zweite Option in `word_alt` für Sensitivitätsläufe.
- 150 Wörter enthalten `?` (unlesbar), 158 Sonderzeichen des erweiterten EVA. Beide gelten als `clean=False`, zusammen 0,8 %.
- Ligaturklammern `{}` und Apostroph-Marken sind entfernt und als Flag festgehalten.

**Wortgrenzen:** 8,2 % aller Wortgrenzen sind unsicher (`,`). Die Konkordanz unten zeigt, dass
diese Grenzen tatsächlich wackeln. Ob `,` als Leerzeichen zählt, ist deshalb ein
Sensitivitätsparameter für jede Statistik auf Wortebene.

## Tokenisierungen (`src/voytok.py`)

- `eva`: ein Element pro EVA-Zeichen.
- `glyph` (GLYPH_V1): Diese Folgen gelten als ein Zeichen: `cth ckh cph cfh`, `ch sh` und
  i-Cluster `a?i{1,3}[nrlm]` (also `in iin ir ain aiin air …`). Beispiel: `schedaiir` →
  `s ch e d aiir`.

GLYPH_V1 ist eine vertretbare Wahl, keine Wahrheit. Alternativen (`ee` als Einheit, `qo` als
Einheit, i-Cluster ohne `a`) sind als Sensitivitätsprüfung vorgesehen.

## Holdout (`data/holdout.json`, committet in `cb024ac` vor jeder Kennzahl)

18 von 101 Blättern, 17,4 % der Wörter, Seed 20261202. Gezogen wurde systematisch über die
nach Sektion, Currier und Hand sortierten Blätter. Schichten mit weniger als 3 Blättern
bleiben in der Exploration und sind damit **nicht validierbar**:
- Herbal-B-Hand 3
- Herbal-none-3
- Kosmo-B-2 (Rosetten)
- Kosmo-none-1 und Kosmo-none-4
- Rezepte-A-3

Kosmo hat deshalb nur 62 Holdout-Wörter. Aussagen speziell über Kosmo lassen sich nicht
validieren. Der Holdout ist nur über `corpus.load(include_holdout=True)` erreichbar.

## Hände (`results/hands_verification.md`)

ZL `$H` ist laut IVTFF-Spezifikation ab Version 1.7 für die Hände nach Davis reserviert.
Geprüft habe ich das gegen Davis' Keynote (CEUR-WS Vol-3313), denn das Paper von 2020 ließ sich
nicht automatisiert abrufen. Ergebnis: **19 von 19 Aussagen bestätigt.** Das reicht bis zur
Zeile genau, etwa f115r: Zeilen 1–12 Hand 2, ab Zeile 13 Hand 3. Nicht einzeln belegt sind
die Bifolien der Lagen 1–3, 5 und 7, für die Davis nur die Mischung S1/S2 nennt.

Verteilung (Wörter): Hand 1 11.065 · Hand 2 11.302 · Hand 3 12.102 · Hand 4 3.628 · Hand 5 929.

## Konkordanz der Transliterationen (nur Exploration-Blätter)

Alle Fassungen werden auf Basis-EVA umgerechnet, mit den bitrans-Tabellen von voynich.nu.
v101 läuft dabei über STA zusammengesetzt, die Umrechnung ist ohne Mehrdeutigkeiten.
Danach wird jede Fassung Zeichen für Zeichen gegen ZL ausgerichtet.

| Fassung | Alphabet | Loci-Abdeckung | Zeichenfehlerrate | sichere Grenze `.` bestätigt | unsichere Grenze `,` bestätigt |
|---|---|---:|---:|---:|---:|
| RF | Eva | 100 % | 1,5 % | 99,9 % | 61 % |
| IT (Takahashi) | EvaT | 96 % | 2,0 % | 99,2 % | 63 % |
| VT | EvaT | 96 % | 2,0 % | 99,0 % | 63 % |
| GC (v101) | v101 | 99,6 % | 2,0 % | 99,6 % | 85 % |
| FG (FSG) | FSG | 75 % | 3,8 % | 97,3 % | 54 % |
| CD (Currier) | Currier | 40 % | 2,7 % | 97,7 % | 47 % |

Abweichungsquote pro Zeichen, gepoolt über alle sechs Fassungen. Vollständig in
`results/concordance_pooled_per_char.csv`.
- **stabil (< 1 %):** `q d n l` (0,4–0,7 %)
- **mittel (1–3 %):** `y h t k c i p e o r a`
- **wackelig:** `s` 4,2 %, `m` 4,0 %, `f` 6,2 %
- **praktisch transkribentenabhängig:** `g` 45 %, `v` 35 %, `b` 66 %, `j` 76 %. Diese Zeichen kommen je unter 650-mal vor.

**Folgerungen für Phase 3 und 4:**
1. Die meisten Unsicherheiten betreffen Zeichen am Wortende (`s`, `m`, `r`) und `a`/`o`/`e`. Genau
   diese Zeichen tragen die Slot-Grammatik. Effekte, die an ihnen hängen, müssen gegen die
   Transliterationsvariante (ZL gegen IT/GC) robust sein.
2. Die seltenen Zeichen `g b j v x` taugen nicht als Evidenz.
3. Unsichere Wortgrenzen sind in jedem zweiten bis dritten Fall strittig. Wort-Statistiken
   laufen deshalb mit `,` als Grenze und ohne.
