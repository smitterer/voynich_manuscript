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
- Ergebnis (2026-12-02, `src/test_h001.py`, `results/h001.json`): 157 Seiten.
  (b) Blattübergänge: 75 Paare, Ähnlichkeit 0,394 gegen Null 0,365, **d = 0,165**, p_Holm = 0,008.
  (a) Recto/Verso: 82 Paare, 0,512 gegen 0,441, d = 0,465, p_Holm = 0,0002 → Trennschärfe belegt.
  **H-001 nicht falsifiziert:** (b) ist signifikant, verfehlt aber das registrierte Mindestmaß
  d ≥ 0,2. Sensitivität (nicht entscheidungsrelevant): Top-200 d = 0,152 (p_Holm 0,018), Top-1000
  d = 0,161 (0,008), Glyphen-Tokenisierung identisch mit EVA (gleiche Wortformen). Der kleine,
  stabile Resteffekt an Blattübergängen ist nicht null und wird in H-002 gezielt untersucht.
  Holdout-Validierung: ausstehend (gesammelt am Projektende).


## H-002: Der Resteffekt an Blattübergängen stammt aus konjugierten Öffnungen (Lagenmitte)

- Familie: Kodikologie
- Registriert: 2026-12-02, **datengeleitet** nach dem Ergebnis von H-001 → beweiskräftig nur
  die Holdout-Validierung; das Explorationsergebnis gilt als Hinweis.
- Annahme: Liegen Blatt n und n+1 auf demselben Bifolium (Lagenmitte, `$B` gleich, gleiche Lage),
  ist ihre Öffnung physisch untrennbar und bleibt bei jeder Umordnung von Bifolien erhalten. Bei
  allen anderen Übergängen kann eine Umordnung die ursprüngliche Nachbarschaft zerstört haben.
- Vorhersage: Übergänge (b) aufgeteilt in (b1) konjugiert (beide Blätter gleiche Lage und
  gleiches `$B`) und (b2) nicht konjugiert. Unter H-002: d(b1 gegen Null) ≥ 0,3 und
  d(b2 gegen Null) < 0,1.
- Test: wie H-001 (gleiches Nullmodell, gleiche Metrik Top-500 EVA, 10.000 Ziehungen), Holm über
  (b1) und (b2).
- Falsifikationskriterium: d(b2) ≥ 0,1 mit p_Holm < 0,05 **oder** d(b1) < 0,3. Bei weniger als
  8 konjugierten Paaren ist der Test nicht aussagekräftig.
- Freiheitsgrade: keine zusätzlichen gegenüber H-001 (Aufteilung durch `$B`/`$Q` festgelegt).
- Ergebnis (2026-12-02, `src/test_h001.py --h002`, `results/h002.json`):
  (b1) konjugiert: 9 Paare (f20v/21r, f28v/29r, f36v/37r, f44v/45r, f52v/53r, f88v/89r1, f94v/95r1,
  f100v/101r, f108v/111r), Ähnlichkeit 0,511 gegen Null 0,409, **d = 0,77**, p_Holm = 0,008.
  (b2) nicht konjugiert: 66 Paare, 0,378 gegen 0,359, **d = 0,10**, p_Holm = 0,075 (nicht signifikant).
  **H-002 nicht falsifiziert** (n = 9 ≥ 8). Der Resteffekt aus H-001 sitzt in den physisch
  untrennbaren Öffnungen; an umordnungsfähigen Übergängen ist kaum lexikalische Nähe übrig, wie
  bei Fehlbindung erwartet. Anmerkung: Bei f108v/f111r fehlt heute das innere Bifolium (f109/110),
  die beiden Seiten waren also ursprünglich nicht benachbart, liegen aber auf demselben Bogen.
  **Status: Hinweis, kein Befund** – datengeleitet, Holdout-Validierung ausstehend.
