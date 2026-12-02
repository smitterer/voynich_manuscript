# Hypothesen (pre-registriert)

Regel: Jeder Eintrag wird VOR dem Test committet. Unter "Ergebnis" wird nur nachgetragen;
Vorhersage, Test und Falsifikationskriterium werden nie nachträglich geändert. Korrekturen
erscheinen als neuer Eintrag mit Verweis.

Vorlage:

```
## H-<nr>: <Titel>
- Familie:
- Registriert: <Datum>, Commit <hash>
- Annahmen:
- Vorhersage (Metrik, Richtung, Schwelle):
- Test (Skript, Nullmodell, Teilkorpus, Tokenisierung):
- Falsifikationskriterium:
- Freiheitsgrade des Modells:
- Ergebnis: (erst nach dem Lauf)
```

## H-001: Die heutige Blattfolge trägt keine lexikalische Information über Hand/Sprache/Sektion hinaus (Fehlbindung, Davis & Layfield 2026)

- Familie: Kodikologie / Textkontinuität (Voraussetzung für alle sequenziellen Analysen)
- Registriert: 2026-12-02, vor jeder Berechnung zu dieser Frage (Commit siehe git log dieser Datei)
- Annahmen: Lexikalische Ähnlichkeit zweier Seiten (Kosinus der Worthäufigkeitsvektoren) ist
  höher, wenn die Seiten in einem Zug bzw. thematisch fortlaufend geschrieben wurden.
  Hand, Currier-Sprache und Sektion erzeugen Ähnlichkeit, ohne Reihenfolge zu belegen, und werden
  deshalb im Nullmodell konstant gehalten.
- Paartypen (nur Explorationsblätter, nur Seiten mit ≥ 50 Absatzwörtern, Tokenisierung EVA,
  Wortformen; Vektoren über die 500 häufigsten Wortformen, relative Häufigkeiten):
  (a) Recto/Verso desselben Blatts – physisch fest, von der Bindung unabhängig;
  (b) Übergang Blatt n verso → Blatt n+1 recto in heutiger Folge – von der Bindung abhängig;
  (c) Nullmodell: Zufallspaare mit gleicher Hand, gleicher Currier-Sprache und gleicher Sektion,
      die weder (a) noch (b) sind; 10.000 Ziehungen, Seed 20261202.
- Vorhersage unter H-001 (Fehlbindung): mittlere Ähnlichkeit (b) ≈ (c).
  Unter Gegenhypothese (heutige Folge ≈ ursprüngliche, fortlaufende Folge): (b) > (c).
  Kontrolle: (a) > (c) wird erwartet, wenn ein Blatt in einem Zug beschrieben wurde; ist (a) ≈ (c),
  hat die Metrik keine Trennschärfe und der Test ist **nicht aussagekräftig**.
- Test: Permutationstest für die Differenz der Mittelwerte (b) − (c) und (a) − (c), einseitig;
  Effektstärke Cohen's d; Holm-Korrektur über diese zwei Tests.
- Falsifikationskriterium für H-001: (b) − (c) > 0 mit Holm-adjustiertem p < 0.05 **und** d ≥ 0.2.
  Bestätigt (im Sinne von „nicht falsifiziert“) nur, wenn zugleich die Kontrolle (a) − (c) signifikant
  ist (Trennschärfe belegt).
- Freiheitsgrade: Wahl der Ähnlichkeitsmetrik (Kosinus, Top-500), Mindestlänge 50, Matching-
  Variablen. Sensitivität (nicht entscheidungsrelevant): Top-200/Top-1000, Glyphen-Tokenisierung.
- Validierung auf dem Holdout: dieselben Paartypen, wenn mindestens ein Blatt im Holdout liegt.
- Ergebnis: (erst nach dem Lauf)

