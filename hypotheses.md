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

---

# Phase 4 – Hypothesenfamilien (registriert 2026-12-02, vor jeder Berechnung der Hüllkurven)

## Gemeinsames Protokoll für H-010 bis H-017 (Familien „Transformation eines natürlichen Klartexts“)

**Vorbehalt (offen gelegt):** Die Voynich-Werte von h2, Wiederholungs- und Nachbarschafts-z auf dem
Explorationsteil sind aus Phase 3 bekannt. Nicht bekannt sind die Hüllkurven der Familien, die hier
erst festgelegt und dann berechnet werden. Ein Ausschluss gilt deshalb nur dann als bestätigt, wenn er
auch auf dem **Holdout** gilt (Validierung am Projektende).

- **Instanzen je Familie:** Generator × Klartext × Seed. Klartexte: alle 8 Korpora (lat, lat_abbr, ita,
  pro, gmh, ces_old, heb, ara), jeweils die ersten 28.566 Wörter; Seeds 1 und 2. Familienspezifische
  Parameter wie unten angegeben. Umbruch in Pseudo-Zeilen und Seiten wie in Phase 3.
- **Kennzahlen** (`src/metrics.py`; Permutation innerhalb der Seite, 200 Ziehungen):
  - **h2** (bedingte Entropie mit Wortgrenze, bit)
  - **Δrep** = Rate direkt wiederholter Wörter − Nullmittel
  - **Δed** = mittlere normierte Editierdistanz benachbarter Wörter − Nullmittel; negativ heißt,
    Nachbarn sind ähnlicher als zufällig
  - **sd_len** (Standardabweichung der Wortlänge in Einheiten)
- **Hüllkurve** E_f(m) = [min, max] über alle Instanzen der Familie f.
- **Streuung des Voynich-Werts:** σ_m per Seiten-Bootstrap (100 Wiederholungen, je 30 Permutationen),
  getrennt für jede Tokenisierungsvariante.
- **Voynich-Varianten:** Tokenisierung EVA, GLYPH_V1 und GLYPH_V2 (= V1 plus `eee`, `ee`, `qo` als
  Einheiten), jeweils mit `,` als Wortgrenze und mit `,` verbunden; zusammen 6 Varianten. h2 und
  sd_len hängen von der Tokenisierung ab, Δrep und Δed nur von der Komma-Regel.
- **Ausschlussregel:** Familie f gilt für Kennzahl m als ausgeschlossen, wenn der Voynich-Wert **in
  allen 6 Varianten** mehr als 3·σ_m außerhalb von E_f(m) liegt. Die Familie ist falsifiziert, wenn das
  für mindestens eine ihrer **entscheidenden Kennzahlen** gilt (je Familie festgelegt). Erfüllt keine
  entscheidende Kennzahl die Regel, ist die Familie „nicht ausgeschlossen“. Das ist keine Bestätigung.

## H-010: Natürliche Sprache, buchstabenweise in einer unbekannten Schrift notiert (1 Glyphe ≈ 1 Laut/Buchstabe)
- Annahme: Die Glyphen-Einheiten entsprechen Buchstaben einer der Referenzsprachen oder einer
  ähnlich gebauten; keine Verschlüsselung.
- Instanzen: die 8 Klartexte selbst (je 1 Seed, weil deterministisch).
- Vorhersage: h2, Δrep und Δed liegen in der Hülle natürlicher Sprachen.
- Entscheidende Kennzahlen: h2, Δrep, Δed.
- Freiheitsgrade: Sprachwahl (8), Tokenisierung (3).

## H-011: Einfache (monoalphabetische) Substitution eines Klartexts
- Instanzen: Substitution der 8 Klartexte. Statistisch ist das identisch mit H-010, die
  Registrierung erfolgt der Vollständigkeit halber.
- Entscheidend: h2, Δrep, Δed.

## H-012: Natürliche Sprache mit mittelalterlichem Abkürzungssystem
- Instanzen: lat_abbr (echte Handschriften, CREMMA) sowie `abbreviated` (regelbasiert) aus lat und ita.
- Vorhersage: Abkürzungen ändern die Zeichenstatistik, aber nicht die Wortfolge. Δrep und Δed bleiben
  in der natürlichen Hülle.
- Entscheidend: Δrep, Δed. h2 wird nur berichtet.

## H-013: Homophone Substitution
- Instanzen: 8 Klartexte × Homophon-Faktor {1,5; 2; 3} × 2 Seeds.
- Entscheidend: h2, Δrep, Δed.

## H-014: Verbose Cipher (Buchstabe → feste Glyphenfolge aus 1–3 Einheiten)
- Instanzen: 8 Klartexte × 2 Seeds. Die Zuordnung ist frequenzrang-gekoppelt wie in Phase 3; Seed 2
  verwendet eine zufällige Zuordnung der 26 Voynich-Cluster.
- Entscheidend: Δrep, Δed, sd_len.

## H-015: Naibbe-artige Chiffre (Greshko 2025; 1–2-Buchstaben-Stücke → Chiffrewort, Tabellenwahl per Karte)
- Instanzen: 8 Klartexte × Deck {52, 78} × 2 Seeds (Spacing „Standard“).
- Entscheidend: Δrep, Δed.
- Freiheitsgrade: 6 Alphabete × 23 Buchstaben × Präfix/Suffix (Greshkos Tabellen), Deck, Spacing.
- **Abweichung (2026-12-02, beim ersten Lauf bemerkt, vor jedem Ergebnis):** Greshkos Tabellen kodieren
  nur das lateinische 23-Buchstaben-Alphabet. Hebräisch und Arabisch ergäben leeren Chiffretext; eine
  Umschrift wäre ein zusätzlicher, nicht registrierter Freiheitsgrad. Instanzen deshalb nur für die
  6 Klartexte in lateinischer Schrift: 6 × 2 Decks × 2 Seeds = 24.

## H-016: Anagramm-Chiffre (Buchstaben innerhalb jedes Worts umgestellt)
- Instanzen: 8 Klartexte × {zufällige Permutation je Token, feste alphabetische Sortierung} × 2 Seeds.
- Entscheidend: Δrep, Δed.

## H-017: Nomenklator / Codebuch (jedes Klartextwort → Codewort)
- Instanzen: 8 Klartexte × 2 Seeds. Die Codewörter sind die Voynich-Wortformen des Explorationsteils,
  nach Häufigkeitsrang zugeordnet: das häufigste Klartextwort erhält das häufigste Voynich-Wort. Das
  ist die für die Familie günstigste Wahl. Seed 2 ordnet innerhalb von Rangblöcken der Größe 10
  zufällig zu.
- Entscheidend: Δrep. Δed wird nur berichtet, weil es vom Codebuch-Entwurf abhängt.

## H-040: Labels sind im selben System geschrieben wie der Fließtext (nur anderes Vokabular)
- Vorhersage: Slot-Anteil (Zattera) und Positionsstarrheit der Label-Tokens (Explorationsteil, n ≈ 940)
  liegen im 99-%-Intervall von 1.000 Zufallsstichproben aus dem Absatztext. Diese Stichproben haben
  gleiche Größe **und gleiche Wortlängenverteilung**, gezogen durch Schichtung nach Länge.
- Falsifikation: Slot-Anteil **oder** Starrheit außerhalb des 99-%-Intervalls.
- Freiheitsgrade: keine zusätzlichen.
- Ergebnis (2026-12-02, `src/test_labels.py`, `results/labels_tests.json`): 940 Label-Tokens.
  Slot-Anteil **0,576** (99-%-Intervall 0,757–0,814), Starrheit **0,148** (0,175–0,191).
  **H-040 falsifiziert:** Labels folgen nicht derselben Wortgrammatik wie der Fließtext. Ein
  anderes Vokabular allein erklärt das nicht. Prüfbare Alternativen: zusammengeschriebene Wortfolgen
  (H-044) oder ein anderes Notationssystem.

## H-041: Labeltypen tragen Kategorie-Information in der Wortform (innerhalb derselben Hand)
- Daten: Label-Loci des Explorationsteils mit ZL-Locus-Typ. Drei Vergleiche, jeweils innerhalb einer Hand:
  Hand 4 {Lz, Ls, La, L0 auf Astro/Kosmo-Seiten}, Hand 2 {Ln, Lt}, Hand 1 {Lc, Lf}.
  Typen mit weniger als 10 Tokens entfallen.
- Statistiken: gegenseitige Information zwischen Typ und (i) erster Glyphen-Einheit bzw. (ii)
  Längenklasse (≤4, 5–6, ≥7).
- Nullmodell: Typen innerhalb der Seite permutiert, wo eine Seite mehrere Typen hat, sonst innerhalb
  von (Hand, Sektion); 10.000 Permutationen.
- Vorhersage: MI(i) oder MI(ii) liegt in mindestens einem Vergleich über der Null, Holm über 6 Tests,
  p < 0,05, und der MI-Überschuss beträgt mindestens 0,05 bit.
- Falsifikation: kein Test erfüllt das.
- Hinweis: Ein positives Ergebnis kann auch eine Schreibkonvention sein (z. B. `ot-` bei Sternen). Es
  ist eine notwendige, keine hinreichende Voraussetzung für Cribs.
- Ergebnis (2026-12-02): Hand 1, Lc gegen Lf, Längenklasse: Überschuss 0,051 bit, p_Holm = 0,003 → erfüllt.
  Hand 4, erste Einheit: Überschuss 0,021 bit, p_Holm = 0,022 → signifikant, aber unter der Schwelle.
  Alle übrigen Tests liegen nahe null. **H-041 knapp nicht falsifiziert**, und zwar allein durch die
  Länge der Gefäß- gegenüber den Fragment-Labels (Hand 1). Das ist ein schwacher Beleg: Die Länge kann
  auch das Layout widerspiegeln, denn Gefäß-Labels stehen im Kopf der Gefäße.

## H-042: Wiederkehrende Label-Wörter sind an einen Illustrationstyp gebunden
- Daten: Label-Wortformen mit ≥ 2 Vorkommen im Explorationsteil.
- Statistik: Anteil dieser Wortformen, deren Vorkommen alle denselben Locus-Typ haben (Reinheit).
- Nullmodell: Locus-Typen über alle Label-Loci derselben Hand permutiert, 10.000 Ziehungen.
- Vorhersage: Reinheit größer als im Nullmodell, p < 0,05 (einseitig).
- Falsifikation: p ≥ 0,05. Ist die Hand mit dem Typ fast deckungsgleich, ist der Test nur innerhalb
  der Hand aussagekräftig. Dann wird je Hand berichtet und nach Holm korrigiert.
- Ergebnis (2026-12-02): Hand 4: 73 wiederkehrende Formen, Reinheit 0,53 gegen Null 0,33,
  p_Holm = 0,0006. Hand 1: 15 Formen, 0,80 gegen 0,51, p_Holm = 0,027. Hand 2: 6 Formen, n.s.
  **H-042 nicht falsifiziert.** **Schwäche des registrierten Nullmodells:** Es kontrolliert die Seite
  nicht. Wiederholungen auf derselben Seite, die meist nur einen Typ trägt, blähen die Reinheit auf.
  Der schärfere Test folgt als H-043.

## H-043: Wie H-042, aber nur seitenübergreifende Wiederkehr

- Registriert: 2026-12-02 nach H-042, zur Behebung von dessen Nullmodell-Schwäche.
- Daten: Label-Wortformen, die auf ≥ 2 verschiedenen Seiten derselben Hand vorkommen. Jede
  (Form, Seite)-Kombination zählt einmal, mit dem Locus-Typ ihres ersten Vorkommens auf der Seite.
- Statistik: Reinheit wie in H-042, über diese Formen.
- Nullmodell: Typen über die deduplizierten (Form, Seite)-Einträge derselben Hand permutiert,
  10.000 Ziehungen; Holm über die Hände mit ≥ 5 Formen.
- Vorhersage: Reinheit größer als im Nullmodell mit p_Holm < 0,05 in mindestens einer Hand.
- Falsifikation: in keiner Hand.
- Ergebnis (2026-12-02, `results/labels_followup.json`): Hand 4: 63 Formen, Reinheit 0,46 gegen 0,46
  (p = 0,55). Hand 1: 10 Formen, 0,70 gegen 0,72. Hand 2: 5 Formen, 0,20 gegen 0,33.
  **H-043 falsifiziert.** Seitenübergreifend sind wiederkehrende Label-Wörter nicht an den Bildtyp
  gebunden. Der positive H-042-Befund war ein Seiteneffekt. Damit liefern die Label-Wortformen keinen
  belegbaren Einstieg für Cribs über Bildtypen.

## H-044: Labels sind zusammengeschriebene Wortfolgen (deshalb nicht slot-konform)

- Registriert: 2026-12-02 nach H-040.
- Definition „trennbar“: Ein nicht slot-konformes Wort (Zattera-Alphabet) lässt sich an einer Stelle
  in zwei Teile von je ≥ 2 Zeichen zerlegen, die beide slot-konform sind.
- Vergleich: Anteil trennbarer Wörter unter den nicht konformen Label-Tokens gegen denselben Anteil
  unter nicht konformen Absatz-Tokens **gleicher Längenverteilung** (1.000 längengeschichtete
  Stichproben).
- Vorhersage: Der Label-Anteil liegt über dem 95-%-Quantil der Stichproben.
- Falsifikation: Er liegt nicht darüber. Dann reicht „zusammengeschrieben“ als Erklärung für H-040
  nicht aus.
- Ergebnis (2026-12-02): 384 nicht konforme Labels, davon trennbar **0,826**. Absatz-Stichproben:
  Mittel 0,854, 95-%-Quantil 0,880. **H-044 falsifiziert.** Labels sind nicht häufiger
  zusammengeschrieben als Fließtextwörter. Warum Labels von der Wortgrammatik abweichen, ist
  weiter offen.

## R-1: Robustheit der Wortfolge-Ausschlüsse gegen Positionseffekte (zu H-010…H-017)

- Registriert: 2026-12-02, **nach** dem Ergebnis von H-010…H-017 (siehe unten), **vor** dieser Prüfung.
- Bedenken: Voynich-Wörter am Zeilenanfang und -ende unterscheiden sich stark von anderen (Phase 3:
  KL 0,55 bzw. 0,30). Das Seiten-Nullmodell paart nach Permutation Rand- mit Mittelwörtern. Das allein
  kann Zufallspaare unähnlicher machen und ein negatives Δed bzw. ein positives Δrep vortäuschen.
  Den Vergleichstexten in Pseudo-Zeilen fehlt dieser Effekt.
- Prüfung: Δrep und Δed nur über benachbarte Paare **innerhalb einer Zeile**, deren beide Wörter
  **weder erstes noch letztes Wort der Zeile** sind (Zeilen mit ≥ 4 Wörtern). Nullmodell: Die
  Mittelwörter einer Seite werden untereinander permutiert und in die Mittelpositionen
  zurückgesetzt; 200 Ziehungen. Dieselbe Rechnung läuft für alle Familien-Instanzen (neue Hüllen)
  und für alle 6 Voynich-Varianten. σ per Seiten-Bootstrap (100 × 30).
- Regel: Ein Wortfolge-Ausschluss aus H-010…H-017 bleibt nur bestehen, wenn er unter R-1 nach
  derselben 3σ-Regel ebenfalls gilt. Andernfalls wird er zurückgenommen. Die Familie bleibt dann nur
  falsifiziert, wenn eine andere entscheidende Kennzahl (h2, sd_len) sie allein trägt.

### Ergebnisse H-010…H-017 und R-1 (2026-12-02; `src/test_families.py`, `results/families_*.csv`)

**Voynich-Werte** (Exploration; Spanne über die 6 Varianten; σ per Seiten-Bootstrap):
- h2: 2,10–2,54 (σ ≈ 0,02)
- Δrep: +0,0013…+0,0017 (σ 0,0006), unter R-1 +0,0020…+0,0025
- Δed: −0,0106…−0,0169 (σ ≈ 0,0017), unter R-1 −0,0104…−0,0190
- sd_len: 1,42–1,84

**Hüllen der Familien** (alle Instanzen) und kleinster Abstand des Voynich-Werts in σ, Standard / R-1:

| Familie | Instanzen | h2-Hülle | Δrep-Hülle | Δed-Hülle | entscheidender Abstand | Urteil |
|---|---:|---|---|---|---|---|
| H-010 natürlich | 8 | 3,03–3,83 | −0,016…−0,004 | +0,002…+0,019 | h2 25σ, Δrep 8,7/6,9σ, Δed 7,4/6,0σ | **falsifiziert** |
| H-011 Substitution | 8 | wie H-010 | wie H-010 | wie H-010 | wie H-010 | **falsifiziert** |
| H-012 Abkürzungen | 3 | 3,05–3,83 | −0,016…−0,006 | +0,006…+0,018 | Δrep 12,5/9,4σ, Δed 9,7/7,6σ | **falsifiziert** |
| H-013 homophon | 48 | 4,04–5,94 | −0,004…−0,0001 | −0,0002…+0,007 | h2 75σ, Δed 6,1/4,5σ (Δrep nur 2,4/2,5σ) | **falsifiziert** |
| H-014 Verbose | 16 | 1,97–3,05 | −0,017…−0,004 | +0,005…+0,020 | Δrep 8,6/6,9σ, Δed 9,0/6,7σ, sd_len 37σ | **falsifiziert** |
| H-015 Naibbe | 24 | 2,04–2,12 | −0,003…−0,0014 | −0,002…+0,006 | Δrep 4,7/4,0σ, Δed 5,2/4,0σ | **falsifiziert** |
| H-016 Anagramm | 32 | 2,56–4,39 | −0,017…−0,001 | +0,003…+0,021 | Δrep 3,4/3,2σ, Δed 8,0/6,1σ | **falsifiziert** |
| H-017 Codebuch | 16 | 1,92–2,25 | −0,017…−0,004 | (−0,001…+0,019) | Δrep 8,7/7,0σ | **falsifiziert** |

**Bedeutung:**
- Unter den registrierten Instanzen erzeugt **keine** Transformation eines natürlichen Klartexts, ob
  Wort für Wort oder Buchstabe für Buchstabe, gleichzeitig mehr Wiederholungen als zufällig (Δrep > 0)
  und ähnlichere Nachbarwörter als zufällig (Δed < 0). Die Voynich-Folge zeigt beides. Das gilt auch,
  wenn man nur Wortpaare aus der Zeilenmitte betrachtet (R-1), Positionseffekte erklären es also
  nicht.
- Naibbe und Codebuch treffen h2, verfehlen aber die Wortfolge.

**Reichweite** (was *nicht* ausgeschlossen ist):
- Klartexte mit anderer Wortfolge-Statistik als unsere 8 Prosatexte, etwa Listen, Litaneien oder Tabellen.
- Chiffren, die die *Chiffretext*-Wortfolge selbst beeinflussen, etwa mit Zustand, Schlüsselfortschritt
  oder Kopieren aus dem vorherigen Chiffretext.
- Kunstsprachen.

**Status:** Ausschluss auf dem Explorationsteil; die Holdout-Validierung steht aus.

## H-050: Selbstzitat-Generator (Klasse „Kopieren + Abwandeln“, ohne Klartext)

- Registriert: 2026-12-02, abgeleitet aus dem Rest von H-010…H-017: Die Wortfolge verlangt einen
  Rückgriff auf den bereits geschriebenen Text.
- Implementierung: `synth.timm_like` mit Parametern. Es ist eine **eigene vereinfachte Fassung, keine
  Portierung von Timm & Schinner**. Ein Ergebnis betrifft diese Klasse, nicht deren Algorithmus.
- Parameter-Gitter (72 Punkte = Freiheitsgrade der Suche):
  - Kopierfenster W ∈ {1, 3, 10} Zeilen
  - mittlere Mutationszahl μ ∈ {0,5; 1; 1,5; 2} (Poisson)
  - Präfix-Zusatzrate a ∈ {0; 0,1; 0,2}
  - Abwurfrate d ∈ {0; 0,1}
  - Starttext: die ersten 20 Zeilen des Explorationsteils (ebenfalls ein Freiheitsgrad)
- Kennzahlen (EVA, `,` als Grenze): h2, Starrheit, sd_len, Ø Länge, MSTTR, Δrep, Δed; Werte und σ
  aus dem Seiten-Bootstrap des Voynich-Texts (100 × 30).
- Vorhersage: Mindestens ein Gitterpunkt liegt auf **allen 7 Kennzahlen** innerhalb von 3σ, und
  derselbe Punkt besteht mit einem neuen Seed erneut.
- Falsifikation: kein Gitterpunkt erfüllt das. Berichtet wird außerdem der beste Punkt (kleinster
  maximaler σ-Abstand) und die Anzahl bestehender Punkte als Maß für die Überanpassung.

## H-051: Hybrid – Naibbe-Chiffre plus Kopieren durch den Schreiber

- Registriert: 2026-12-02. Prüft, ob eine Chiffre mit natürlichem Klartext durch einen zusätzlichen
  lokalen Kopierprozess die Wortfolge erreichen kann.
- Verfahren: Der Naibbe-Chiffretext (lat bzw. ita, Deck 78) wird nachbearbeitet. Mit
  Wahrscheinlichkeit c wird ein Chiffrewort ersetzt durch eine Kopie eines der letzten k Wörter, die
  Poisson(μ) ähnliche Glyphen-Ersetzungen erhält (Tabelle `SIMILAR`).
- Gitter: c ∈ {0,1; 0,2; 0,3}, k ∈ {3, 10}, μ ∈ {0,5; 1} → 12 Punkte × 2 Klartexte = 24.
- Kennzahlen, Kriterium, Seed-Wiederholung und Falsifikation wie H-050.
- Hinweis: Ein bestehender Punkt zeigt nur, dass Chiffre plus Kopieren mit den Kennzahlen
  **vereinbar** ist. Das Kopieren macht einen Teil des Texts bedeutungslos, im Sinne von nicht
  entschlüsselbar.

### Ergebnisse H-050 und H-051 (2026-12-02; `src/test_generators.py`, `results/generators_grid.csv`)

Voynich-Referenz (EVA): h2 2,099 (σ 0,014), Starrheit 0,187 (σ 0,0016), sd_len 1,79 (0,014),
Ø Länge 5,02 (0,027), MSTTR 0,514 (0,009), Δrep +0,0013 (0,0006), Δed −0,0106 (0,0017).

- **H-050:** 0 von 72 Gitterpunkten bestehen. Bester Punkt W = 10, μ = 1, a = 0, d = 0 mit maximal
  31σ Abstand: Starrheit −31σ, MSTTR −20σ, sd_len +18σ, h2 +15σ. Mit Seed 2 sind es 28σ.
  **Falsifiziert** für diese vereinfachte Klasse. Kopieren mit Abwandeln über die
  Ersetzungstabelle zerstört die starre Wortstruktur. Über Timm & Schinners Originalverfahren sagt das
  nichts aus.
- **H-051:** 0 von 24 Gitterpunkten bestehen. Bester Punkt ita, c = 0,1, k = 10, μ = 0,5 mit maximal 8,6σ:
  h2 +1,8σ und Δed +2,9σ liegen innerhalb, Starrheit −8,6σ, Ø Länge +7,8σ, Δrep +5,5σ und sd_len −5,1σ
  liegen außerhalb. Mit Seed 2 sind es 8,6σ. **Falsifiziert** für diese Implementierung. Die Mischung
  kommt auf mehreren Kennzahlen näher als alle anderen Familien. Was scheitert, sind die Größen,
  die die Mutationstabelle beschädigt.
- **Folgerung für die nächste Iteration:** Ein Kopierprozess, der die Slot-Struktur erhält, also nur
  slot-gleiche Glyphen ersetzt statt aus der groben `SIMILAR`-Tabelle, ist der naheliegende nächste
  Test für beide Klassen. Er ist hier nicht registriert und nicht gerechnet.

---

# Holdout-Validierung – Durchführungsregeln (festgelegt 2026-12-02, vor dem ersten Blick auf Holdout-Werte)

- **Daten:** nur die 18 Holdout-Blätter (`data/holdout.json`), dieselben Filter wie in der Exploration.
- **H-010…H-017 und R-1:**
  - Die Familien-Instanzen sind dieselben Generatoren, Klartexte und Seeds, aber auf die
    **Wortzahl des Holdout-Absatztexts gekürzt**, weil Plug-in-Entropien längenabhängig sind.
  - Voynich-Werte und σ (Seiten-Bootstrap, 100 × 30) werden auf dem Holdout berechnet, in allen 6
    Varianten.
  - Es gilt dieselbe 3σ-Regel. Ein Ausschluss ist **bestätigt**, wenn er auf Exploration und Holdout
    gilt.
- **H-001/H-002:** dieselben Paartypen, wobei mindestens eine Seite auf einem Holdout-Blatt liegt.
  Die Nullpaare stammen aus allen Seiten derselben Schichten. Bei weniger als 8 Paaren pro Test ist das
  Ergebnis „nicht aussagekräftig“.
- **H-040:** Labels des Holdouts gegen längengeschichtete Stichproben aus dem Holdout-Absatztext,
  99-%-Intervall. **H-043:** wie registriert, falls sich mindestens 5 seitenübergreifende Formen
  ergeben, sonst nicht aussagekräftig.
- **H-050/H-051:** keine Validierung nötig, weil auf der Exploration bereits falsifiziert.

# Holdout-Validierung – Ergebnisse (2026-12-02)

Holdout: 18 Blätter, 6.297 Absatzwörter auf 40 Seiten.
Skripte: `src/test_families.py --holdout [--r1]`, `src/test_h001.py --holdout [--h002]`,
`src/test_labels.py --holdout`. Ausgaben: `results/*_holdout*`.

**Voynich-Holdout-Werte** (EVA / Glyphen / GLYPH_V2; mit `,` getrennt):
- h2: 2,14 / 2,45 / 2,53 (σ 0,03–0,04)
- Δrep: +0,0010 (σ 0,0011), unter R-1 +0,0026 (σ 0,0016)
- Δed: **−0,0023 / −0,0066 / −0,0095** (σ 0,004–0,005), unter R-1 **+0,0014 / −0,0038 / −0,0073**

| Familie | Exploration | Holdout (Standard / R-1) | Gesamturteil |
|---|---|---|---|
| H-010 natürlich | falsifiziert | h2 12,9σ; Δrep 4,4σ / 3,7σ; Δed nicht | **bestätigt ausgeschlossen** |
| H-011 Substitution | falsifiziert | wie H-010 | **bestätigt ausgeschlossen** |
| H-012 Abkürzungen | falsifiziert | Δrep 6,3σ / 5,1σ; Δed nicht | **bestätigt ausgeschlossen** |
| H-013 homophon | falsifiziert | h2 38σ; Δrep 0,9σ / 1,5σ; Δed nicht | **bestätigt ausgeschlossen (nur über h2)** |
| H-014 Verbose | falsifiziert | Δrep 4,4σ / 3,7σ; sd_len 15,5σ; Δed nicht | **bestätigt ausgeschlossen** |
| H-015 Naibbe | falsifiziert | Δrep 1,7σ / 2,1σ; Δed nicht | **nicht bestätigt → nicht ausgeschlossen** |
| H-016 Anagramm | falsifiziert | Δrep 1,6σ / 1,9σ; Δed nicht | **nicht bestätigt → nicht ausgeschlossen** |
| H-017 Codebuch | falsifiziert | Δrep 4,4σ / 3,7σ | **bestätigt ausgeschlossen** |

**Korrektur der Phase-3/4-Darstellung:** Die erhöhte **Nachbarähnlichkeit (Δed < 0) repliziert auf
dem Holdout nicht** zuverlässig. In EVA ist sie nicht von null unterscheidbar, in R-1 mit EVA ist sie
sogar positiv. Nur in Glyphen-Tokenisierung bleibt sie negativ, bei etwa 1,5–2,5σ. Möglicher Grund:
Der Holdout ist kräuterlastig, und schon auf der Exploration war der Effekt im Herbal-Teil schwach
(z = −2,6). Die Nachbarähnlichkeit wird deshalb **nicht mehr als tragender Befund** geführt. Tragend
bleibt die **erhöhte direkte Wiederholung** (Δrep > 0). Sie repliziert, ist aber klein: etwa 1–3
zusätzliche Wiederholungen je 1.000 Wortpaare.

| Hypothese | Holdout | Gesamturteil |
|---|---|---|
| H-001 Fehlbindung | (b) 31 Paare, d = 0,18, p_Holm = 0,054; Kontrolle (a) 19 Paare, d = 0,41, p_Holm = 0,018 | **nicht falsifiziert, repliziert** |
| H-002 konjugierte Öffnungen | (b1) nur **3** Paare (< 8) | **nicht aussagekräftig** → bleibt Hinweis |
| H-040 Labels gleiche Grammatik | 224 Labels: Slot 0,667 (99 %: 0,764–0,869), Starrheit 0,134 (0,173–0,208) | **Falsifikation bestätigt** |
| H-043 seitenübergreifende Typbindung | keine Hand mit ≥ 5 Formen | **nicht aussagekräftig**; Explorationsergebnis (falsifiziert) bleibt unbestätigt |

Hinweis zu H-043: `labels_holdout.json` zeigt `falsified: true` bei leerer Liste. Das ist ein
Programmierfehler, gemeint ist „nicht aussagekräftig“.

---

# Iteration 2 – aus dem Fable-Hypothesengenerator (registriert 2026-12-02)

Quelle: `results/fable_proposals/hypotheses_proposed.md`. Ein Fable-Agent hatte nur den
Explorations-Export, keinen Holdout. Er hat etwa 150 Statistiken explorativ angesehen. **Alle F-Hypothesen
sind datengeleitet und gelten nur über den Holdout.** Ihre Vorhersagen und Falsifikationskriterien
werden wörtlich übernommen. Holm wird über H-061…H-067 angewandt, Permutationen jeweils 1.000.

## R-2: Wortfolge-Ausschlüsse unter längenerhaltendem Nullmodell (aus F-01)

- Anlass: F-01 zeigt auf der Exploration, dass Δed unter einem Nullmodell, das die Längenfolge jeder
  Zeile erhält, fast verschwindet (z −6,8 → −0,2). Auf dem Holdout repliziert Δed ohnehin nicht. Offen
  ist, ob **Δrep** dasselbe Schicksal hat, denn identische Wörter haben gleiche Länge.
- Prüfung: wie R-1 (zeilenmittige Paare), aber die Mittelwörter werden **innerhalb von (Seite, Länge
  in Einheiten)** permutiert (N-page×len). Gerechnet für alle Familien-Instanzen und für Voynich in 6
  Varianten, auf Exploration und auf Holdout (mit Hüllen in Holdout-Größe). σ per Seiten-Bootstrap
  (100 × 30).
- Regel: Ein Δrep- oder Δed-Ausschluss bleibt nur bestehen, wenn er nach der 3σ-Regel auch unter R-2
  gilt, und zwar auf Exploration **und** Holdout. Sonst wird er zurückgenommen. Familien bleiben nur
  über andere entscheidende Kennzahlen (h2, sd_len) ausgeschlossen.

## H-061 (= F-02): Ähnlichkeit hat ein Maximum beim Abstand 2, nicht 1
- Metrik, Nullmodell, Vorhersage: wie F-02. ned bei Abstand k = 1…5 zwischen Mittelwörtern derselben
  Zeile (EVA); Anteil mit gleicher erster Glyphe (ohne identische Paare); Nullmodell N-page×len.
- Falsifikation (Holdout): Der Effekt bei Abstand 2 ist nicht größer als bei Abstand 1, oder er fehlt
  in Currier A oder B (|z| < 3).

## H-062 (= F-03): Letzte Glyphe eines Worts bestimmt die erste des nächsten (innerhalb der Zeile)
- Metrik: MI(letzte Glyphe von Wort i, erste Glyphe von Wort i+1), Mittelwörter derselben Zeile,
  GLYPH_V1. Nullmodell N-line.
- Falsifikation (Holdout): MI-Überschuss < 0,05 bit. Die Teilbedingung „in jeder Hand mit ≥ 4.000
  Paaren“ entfällt auf dem Holdout mangels Paaren; berichtet wird je Hand mit ≥ 500 Paaren.

## H-063 (= F-04): Diese Abhängigkeit endet am Zeilenumbruch
- Metrik: dieselbe MI über Übergänge letztes Wort Zeile n → erstes Wort Zeile n+1 (gleicher Absatz,
  aufeinanderfolgend, beide Zeilen ≥ 2 Wörter). Nullmodell: erste Wörter innerhalb der Seite
  permutiert.
- Falsifikation (Holdout): Überschuss ≥ 0,05 bit mit z ≥ 3.

## H-064 (= F-07): Ähnlichkeit zu den Zeilen darüber nimmt über etwa drei Zeilen ab
- Metrik und Nullmodell: wie F-07 (Bestwert-ned zur Zeile D = 1…4 darüber; Zeilenreihenfolge im
  Absatz permutiert).
- Falsifikation (Holdout): kein Unterschied bei D = 1 (|z| < 3), oder der Effekt bei D = 4 ist so groß
  wie bei D = 1.

## H-065 (= F-08): Wortform hängt auch abseits der Ränder von der Position in der Zeile ab
- Metrik: wie F-08 (Zeilen ≥ 8 Wörter, Drittel der Mittelwörter, MI(Drittel, erste Glyphe), Anteil
  `sh`- bzw. `d`-initial). Nullmodell N-line.
- Falsifikation (Holdout): MI-Überschuss < 0,003 bit oder `sh`-Verhältnis links/rechts < 1,2.
  Wegen der Holdout-Größe gilt das gepoolt; A und B werden nur berichtet.

## H-066 (= F-09): `p`/`f` markieren die ganze erste Absatzzeile und vertreten teilweise `k`/`t`
- Metrik: wie F-09, Teile (a), (b), (c).
- Falsifikation (Holdout): einer der drei Teile verfehlt seine Vorhersage.

## H-067 (= F-10): Das Vokabular driftet von oben nach unten auf der Seite
- Metrik: wie F-10 (Spearman zwischen Zeilenrang und Zeilenwert je Seite, gemittelt). Nullmodell:
  Zeilenränge innerhalb der Seite permutiert.
- Falsifikation (Holdout): Weniger als vier der fünf Korrelationen erfüllen beide Bedingungen. Seiten
  mit ≥ 8 Zeilen sind auf dem Holdout gering; bei weniger als 10 Seiten je Sprache gilt das Ergebnis
  als nicht aussagekräftig.

**Nicht registriert (offen für den Bericht):** F-05 braucht denselben Test auf den Vergleichskorpora,
sonst fehlt die Trennschärfe. F-06 braucht eine Kalibrierung an echten Handschriftzeilen.

## Ergebnisse Iteration 2 (2026-12-02)

### R-2 (`src/test_families.py --r2 [--holdout]`, `results/families_*_r2*`)
Voynich Δrep / Δed unter N-page×len:
- Exploration: Δrep −0,0001…+0,0014 (σ ≈ 0,0008), Δed −0,005…−0,014 (σ ≈ 0,002).
- Holdout: Δrep +0,0008…+0,0031 (σ ≈ 0,0016), Δed **+0,005…−0,007** (σ ≈ 0,006).

Exploration: Einige Ausschlüsse halten knapp (3–5,6σ). **Holdout: kein Δrep- und kein Δed-Ausschluss
hält** (maximal 2,9σ bei H-012 Δrep). **Nach der R-2-Regel werden alle Wortfolge-Ausschlüsse
zurückgenommen.** Die Wortfolge-Auffälligkeiten des Voynich-Texts erklären sich im Wesentlichen
dadurch, dass Wörter ähnlicher Länge nebeneinanderstehen (vgl. F-01). Gegen Klartext-Transformationen
taugen sie nicht als Ausschlusskriterium.

### Endstand H-010…H-017 (nur Kennzahlen, die auf Exploration **und** Holdout tragen)
| Familie | Urteil | tragend |
|---|---|---|
| H-010 natürliche Sprache (1 Glyphe ≈ 1 Buchstabe) | **ausgeschlossen** | h2 (25σ / 12,9σ) |
| H-011 einfache Substitution | **ausgeschlossen** | h2 |
| H-012 Abkürzungssystem | **nicht ausgeschlossen** | h2 nur „berichtet“ registriert; Wortfolge entfällt |
| H-013 homophone Substitution | **ausgeschlossen** | h2 (75σ / 38σ) |
| H-014 Verbose Cipher | **ausgeschlossen** | sd_len (37σ / 15,5σ) |
| H-015 Naibbe | **nicht ausgeschlossen** | – |
| H-016 Anagramm | **nicht ausgeschlossen** | – |
| H-017 Codebuch | **nicht ausgeschlossen** | – |

Anmerkung zu H-012: Die realen Abkürzungs-Handschriften liegen bei h2 3,05–3,83, Voynich bei 2,1–2,5.
Das wäre ein deutlicher Abstand. h2 war für H-012 aber nicht als entscheidend registriert und wird
deshalb nicht nachträglich zum Kriterium gemacht. Kandidat für eine neue, vorab registrierte Prüfung.

### H-061…H-067 (Holdout, `src/test_fable.py`, `results/fable_holdout.json`; Holm über 7)
| Hyp. | Holdout | Urteil |
|---|---|---|
| H-061 Ähnlichkeitsmaximum bei Abstand 2 | B: Abstand 2 Δned −0,020 (z −4,4), Abstand 1 +0,015 (z +3,5); A: Abstand 2 z −1,7 | **falsifiziert** (A zu schwach; B stützt) |
| H-062 letzte → erste Glyphe | MI-Überschuss 0,195 bit, z = 34, n = 4.055; Hände 1–3 MI 0,33–0,46 | **nicht falsifiziert (bestätigt)** |
| H-063 endet am Zeilenumbruch | Überschuss 0,015 bit, z = 0,8, n = 605 | **nicht falsifiziert (bestätigt)** |
| H-064 Ähnlichkeit zur Zeile darüber | D1: −0,022, z = −4,8; D4: −0,006, z = −0,8 | **nicht falsifiziert (bestätigt)** |
| H-065 Position in der Zeile | MI-Überschuss 0,0097 bit, z = 5,5; `sh` links/rechts 1,69; `d` 0,05 → 0,10 | **nicht falsifiziert (bestätigt)** |
| H-066 `p`/`f` in der ersten Zeile, Ersatz für `k`/`t` | (a) +0,143 (z 13), (b) −0,062 (z −2,0); (c) p→k 0,47, p→t 0,41, bester Kontrollwert „p streichen“ 0,38 | **falsifiziert** (Teil c); (a)/(b) repliziert |
| H-067 Drift oben → unten | 0 von 5 Bedingungen | **falsifiziert** |

---

# Iteration 3 (registriert 2026-12-02, vor jeder Berechnung)

## H-070: Keine Familie erzeugt die Wortgrenzen-Abhängigkeit innerhalb der Zeile (Signatur aus H-062)

- Statistik B = MI-Überschuss (bit) zwischen letzter Einheit von Wort i und erster Einheit von Wort i+1,
  Mittelwörter derselben Zeile (Zeilen ≥ 4 Wörter), gegen N-line (die ersten Einheiten der Nachfolger
  werden innerhalb der Zeile permutiert, 200 Ziehungen).
- Einheiten:
  - Voynich: EVA, GLYPH_V1, GLYPH_V2 × Komma getrennt/verbunden (6 Varianten).
  - Familien mit EVA-Ausgabe (Verbose, Naibbe, Codebuch): dieselbe Tokenisierung wie die jeweilige
    Voynich-Variante.
  - Buchstaben-Familien: Buchstaben.
  - Die Hülle wird je Tokenisierung gebildet.
- Familien und Instanzen: H-010…H-017 wie registriert (inklusive Naibbe-Abweichung). Pseudo-Zeilen wie
  bisher.
- σ per Seiten-Bootstrap (100 × 30).
- Regel: Familie f ist ausgeschlossen, wenn B(Voynich) in allen 6 Varianten mehr als 3σ **über** dem
  Hüllenmaximum liegt, auf Exploration **und** Holdout (Hüllen in Holdout-Größe).
- Freiheitsgrade: keine neuen.

## H-072: Greshkos Naibbe-Tabellen passen besser als Zufallstabellen gleicher Bauart

- Zufallstabellen (100 Stück, Seeds 1–100), Bauart wie bei Greshko: 6 Alphabete × 23 Buchstaben.
  - Je ein Unigramm-Wort: zufällige Voynich-Wortform, gewichtet nach Häufigkeit, unter den Formen mit
    ≥ 5 Vorkommen im Explorationsteil.
  - Je ein Präfix und ein Suffix: Zerlegung einer zufälligen solchen Wortform an einer zufälligen
    Glyphengrenze. Präfix = vorderer, Suffix = hinterer Teil.
- Chiffretext aus lat und ita, Deck 78, Spacing „Standard“, Länge wie der Explorationsteil.
- Maß: max |z| über h2, Starrheit, sd_len, Ø Länge und MSTTR (EVA) gegen die Voynich-Exploration
  (σ aus `results/generators_voynich.json`).
- Vorhersage: Greshkos Tabellen haben ein kleineres max |z| als 95 % der Zufallstabellen, je Klartext.
- Falsifikation: Greshkos Wert liegt nicht unter dem 5-%-Quantil. Dann erklärt der Mechanismus mit
  Voynich-Bausteinen die Nähe allein, und Greshkos Tabellen sind kein zusätzlicher Beleg.

## H-073: Die Zeilengebundenheit (H-062/H-063) gibt es in echten lateinischen Handschriftzeilen nicht

- Daten: lat_abbr mit echten Handschriftzeilen (CREMMA), Buchstaben als Einheiten.
- Statistik: B wie in H-070 (in der Zeile) und B_LB über Zeilenumbrüche (letztes Wort von Zeile n → erstes
  Wort von Zeile n+1, gleiche Handschriftseite). Nullmodell: erste Wörter innerhalb der Seite permutiert,
  je 1.000 Ziehungen.
- Vorhersage: Für lat_abbr gilt nicht zugleich „B signifikant > 0 und B_LB ≈ 0“. Konkret: Entweder
  ist B ≤ 0,02 bit, oder B_LB ist nicht kleiner als 50 % von B.
- Falsifikation: B > 0,02 bit (p < 0,01) **und** B_LB < 50 % von B. Dann ist die Zeilengebundenheit eine
  allgemeine Eigenschaft von Handschriftzeilen, etwa durch Abkürzungen am Zeilenende, und kein
  Voynich-Spezifikum.

## Ergebnisse Iteration 3 (2026-12-02)

### H-070 (`src/test_boundary.py [--holdout]`, `results/boundary_*`)
Voynich B (bit): Exploration 0,138–0,180 (σ ≈ 0,009), Holdout 0,157–0,197 (σ ≈ 0,024).

| Familie | Hüllenmax. B (Expl.) | Abstand Expl. | Abstand Holdout | Urteil |
|---|---:|---:|---:|---|
| H-010 natürlich | 0,100 | 4,6σ | 1,4σ | nicht bestätigt |
| H-011 Substitution | 0,098 | 4,8σ | 2,0σ | nicht bestätigt |
| H-012 Abkürzungen | 0,158 | −2,4σ | −0,8σ | nicht ausgeschlossen |
| H-013 homophon | 0,091 | 5,5σ | 1,8σ | nicht bestätigt |
| H-014 Verbose | 0,083–0,105 | 4,1σ | 1,5σ | nicht bestätigt |
| **H-015 Naibbe** | 0,005–0,011 | **14,5σ** | **5,6σ** | **ausgeschlossen (bestätigt)** |
| **H-016 Anagramm** | 0,063 | **8,7σ** | **4,0σ** | **ausgeschlossen (bestätigt)** |
| **H-017 Codebuch** | 0,023–0,029 | **12,7σ** | **5,5σ** | **ausgeschlossen (bestätigt)** |

Familien, die jedes Chiffrewort unabhängig vom vorigen erzeugen (Naibbe, Codebuch) oder die Buchstaben
im Wort umstellen (Anagramm), zerstören die Abhängigkeit zwischen Wortende und nächstem Wortanfang. Der
Voynich-Text hat sie stark (≈ 0,14–0,20 bit), natürliche Prosa schwächer (0,04–0,12).

### H-073 (`src/test_boundary.py --h073`, `results/h073.json`)
lat_abbr, echte Handschriftzeilen, 69 Seiten: B innerhalb der Zeile 0,148 bit (p = 0,001, 33.502
Paare), über Zeilenumbrüche 0,112 bit (4.624 Übergänge) = **75 %**. **H-073 nicht falsifiziert:** In
echten lateinischen Handschriften läuft die Abhängigkeit über den Umbruch weiter. Im Voynich-Text
(H-063) bricht sie ab (Holdout 0,015 bit gegen 0,195, ≈ 8 %). Die Zeilengebundenheit ist ein
**Voynich-Spezifikum**.

### Endstand der Klartext-Familien nach Iteration 3
- Bestätigt ausgeschlossen: H-010, H-011, H-013 (h2); H-014 (sd_len); **H-015, H-016, H-017 (B)**.
- Nicht ausgeschlossen: **H-012 Abkürzungssystem**. Hinweise dagegen, die nicht als
  Kriterium registriert waren: h2 (3,05–3,83 gegenüber 2,1–2,5) und die fehlende Zeilengebundenheit
  in echten Abkürzungs-Handschriften (H-073).

### H-072 (`src/test_naibbe_random.py`, `results/h072.json`)
100 Zufallstabellen gleicher Bauart aus Voynich-Wortbausteinen, je Klartext:
- **ita:** Greshko max |z| **7,4** gegen Zufall: Minimum 18,5, 5-%-Quantil 21,1, Median 30,0.
- **lat:** Greshko max |z| **10,8** gegen Zufall: Minimum 17,3, 5-%-Quantil 20,2, Median 30,7.
- Keine Zufallstabelle passt besser.

**H-072 nicht falsifiziert:** Greshkos Tabellen passen deutlich besser als Zufallstabellen derselben
Bauart. Die Nähe von Naibbe zu den Zeichenkennzahlen stammt also wesentlich aus dem gezielten
Tabellen-Entwurf, nicht aus dem Mechanismus. Auch Greshkos Tabellen bleiben 7–11σ von Voynich entfernt
(Starrheit, sd_len, Ø Länge, MSTTR). Für das Urteil über die Familie ist das ohne Folgen, sie ist über
H-070 bereits ausgeschlossen.

---

# Iteration 4 (registriert 2026-12-02, vor Beschaffung und Berechnung der neuen Korpora)

**Gemeinsame Größe:**
- B_in = MI-Überschuss letzte → erste Einheit über Mittelwort-Paare derselben Zeile (wie H-070).
- B_lb = derselbe Überschuss über Zeilenumbrüche: letztes Wort von Zeile n → erstes Wort von Zeile n+1,
  innerhalb derselben Seite bzw. desselben Abschnitts; Nullmodell: erste Wörter innerhalb der Seite
  permutiert.
- **R = B_lb / B_in**, nur definiert, wenn B_in ≥ 0,02 bit.
- Voynich: 6 Varianten, σ(R) per Seiten-Bootstrap (100 × 30), Exploration und Holdout.

**Bekannt vor der Registrierung:**
- Voynich-Holdout B_in 0,195 und B_lb 0,015 (H-063); Exploration B_lb ≈ 0,003 (F-04).
- lat_abbr R = 0,75 (H-073).
- Diese Werte sind nicht blind.

## H-080: Keine wortinterne Transformation fortlaufender Prosa in Handschriftzeilen erreicht Voynichs R
- **Familie:** Prosa, fortlaufend geschrieben in echten Handschriftzeilen (Zeilenumbruch = Platzende,
  nicht Sinneinheit), danach wortintern transformiert:
  - identisch (natürlich, auch mit Abkürzungen)
  - einfache Substitution
  - Homophonie (Faktor 2)
  - randerhaltendes Anagramm (H-083)
- **Instanzen:** Alle Korpora mit echten Handschriftzeilen und Seitenzuordnung: lat_abbr sowie
  mindestens ein zweites, in Iteration 4 beschafftes diplomatisches Prosakorpus. Je
  Transformation 2 Seeds.
- **Regel:** Die Familie ist ausgeschlossen, wenn Voynich-R in allen 6 Varianten mehr als 3σ **unter**
  dem Hüllenminimum liegt, auf Exploration **und** Holdout.
- **Bedeutung bei Ausschluss:** Ein Klartext in fortlaufender Prosa ist mit wortinterner Kodierung
  nicht vereinbar, auch nicht als Abkürzungssystem (H-012).
- **Reichweite:** Klartexte in Listen-, Eintrags- oder Versform sind davon nicht betroffen (→ H-081).
  Ebenso wenig Chiffren mit zeilenweisem Zustand.

## H-081: Texte, deren Zeile eine Sinneinheit ist (Vers, Glossar- bzw. Listeneintrag), erreichen Voynichs niedriges R
- **Instanzen:** mindestens ein Verstext und ein Glossar oder eine Liste, je eine Einheit pro Zeile, als
  natürlicher Text sowie unter einfacher Substitution.
- **Vorhersage:** Mindestens ein solcher Text hat R ≤ 0,30 bei B_in ≥ 0,02.
- **Falsifikation:** Kein Text erreicht R ≤ 0,30. Dann erklärt auch eine Sprache in Eintragsform die
  Zeilengebundenheit nicht. Gestärkt wären in diesem Fall zeilenweise erzeugte Texte, also
  Generatoren oder Zustand mit Rücksetzung je Zeile.
- **Hinweis:** Ein Bestehen zeigt nur Vereinbarkeit. Zugleich müssen h2, Starrheit und sd_len passen,
  das wird berichtet.

## H-082: Der h2-Ausschluss natürlicher Sprache (H-010) gilt auch für eine Sprache mit kleinem Lautinventar
- **Instanz:** Hawaiianisch, Prosa, ≥ 28.566 Wörter, Buchstaben als Einheiten. Okina und Kahakō
  bleiben erhalten, wie sie im Text stehen. Falls die Vorlage sie nicht kennt, wird berichtet.
- **Falsifikation:** h2(Hawaiianisch, gleiche Wortzahl) ≤ 2,54 + 3 · 0,02 (= Voynich-Maximum der 6
  Varianten plus 3σ). Dann reicht h2 allein nicht, um natürliche Sprache auszuschließen.
- **Berichtet werden zusätzlich:** Starrheit, sd_len, B_in und R in Pseudo-Zeilen.

## H-083: Randerhaltendes Anagramm (erster und letzter Buchstabe fest, Inneres zufällig umgestellt)
- **Instanzen:** alle 8 bisherigen Klartexte × 2 Seeds, Pseudo-Zeilen.
- **Regel:** wie H-070 (B). Außerdem geht die Familie in H-080 ein (R auf echten Handschriftzeilen).

## Ergebnisse Iteration 4 (2026-12-02; `src/test_linebreak.py`, `results/linebreak_*`, `h080_*`, `h081_*`, `h083*`, `iter4_corpora.json`)

**Voynich R** (B_lb / B_in):
- Exploration 0,063–0,078 (σ 0,04–0,07)
- Holdout 0,064–0,200 (σ 0,12–0,18; 719 Übergänge)

**H-080 – nicht bestätigt.**
- Hülle (lat_abbr und fro_abbr × natürlich / Substitution / Homophonie / randerhaltendes
  Anagramm): R = 0,33–2,60. Das Minimum stammt von Homophonie auf lat_abbr; natürlich, Substitution
  und Anagramm liegen bei ≥ 0,75.
- Voynich liegt auf der Exploration 3,85σ unter dem Minimum, auf dem Holdout nur 0,71σ.
- Nachträglich und nur beschreibend: Ohne Homophonie wären es 10,2σ bzw. 3,0σ, also auch knapp nicht
  über der Schwelle.
- Nebenbefund: fro_abbr hat R = 2,6. Am Zeilenende getrennte Wörter (ohne Trennstrich, nicht
  wieder zusammengefügt) tragen die Abhängigkeit über den Umbruch.

**H-081 – nicht falsifiziert.**
- lat_verse (Macer Floridus, ein Hexameter pro Zeile): R = 0,040–0,044 bei B_in = 0,143.
- lat_gloss (Sinonoma Bartholomei, ein Eintrag pro Zeile): R = 0,24–0,27 bei B_in = 0,039.
- Texte, deren Zeile eine Einheit ist, erreichen Voynichs Zeilengebundenheit. Beim Vers ist der
  Grund vermutlich prosodisch: Hiat-Vermeidung und Elision gelten nur innerhalb des Verses.
- In den übrigen Kennzahlen bleiben beide Texte weit von Voynich entfernt: h2 3,30 / 3,37,
  Starrheit 0,054 / 0,051, sd_len 2,23 / 2,76.

**H-082 – falsifiziert.**
- Hawaiianisch (Baibala 1868, 28.566 Wörter, ohne ʻokina und kahakō): **h2 = 2,588 ≤ 2,60.**
- Der h2-Ausschluss aus H-010 **gilt nicht** für Sprachen mit sehr kleinem Lautinventar und strenger
  Silbenstruktur.
- Übrige Kennzahlen von Hawaiianisch: Starrheit 0,111 (Voynich 0,19), sd_len 2,14 (Voynich 1,4–1,8),
  Ø Länge 3,12. In Pseudo-Zeilen B_in = 0,069 (Voynich 0,14–0,20) und R = 1,07 (Pseudo-Zeilen; ohne
  Aussage).

**H-083:** B auf der Exploration 4,97σ über der Hülle, auf dem Holdout 1,45σ → **nicht bestätigt
ausgeschlossen.** Auch über R (H-080) nicht bestätigt.

**Folgen:**
1. Die Reichweite von H-010 und H-011 wird eingeschränkt: Ausgeschlossen sind Sprachen mit
   Lautinventar und Silbenbau ähnlich den 8 getesteten, nicht natürliche Sprache allgemein.
2. Die Zeilengebundenheit ist mit Sprache in Vers- oder Eintragsform vereinbar.
3. Ein Text, der **alle** Voynich-Kennzahlen zugleich trifft, ist weiterhin nicht gefunden:
   - niedrige Entropie (wie Hawaiianisch)
   - Zeilengebundenheit (wie Vers)
   - hohe Positionsstarrheit (0,19; keine natürliche Sprache über 0,11)
   - schmale Längenverteilung
   - starke Wortgrenzen-Abhängigkeit innerhalb der Zeile

---

# Iteration 5 (registriert 2026-12-02, vor Beschaffung der Korpora und vor jeder Berechnung)

Begründung: Herkunftsindizien (Pergament 1404–1438; Bildstil „alpin“, Norditalien/Süddeutschland;
Randnotiz f116v Pseudo-Latein + Deutsch). Kandidaten sind deshalb regionale Sprachen, Mischsprachen
und Vorgängerformen. H-082 hat gezeigt, dass h2 einen **Sprachtyp** misst.

## H-090: Regionale Sprachen und Mischsprachen des 15. Jh. bleiben in Buchstabenschreibung ausgeschlossen
- **Instanzen**, neu zu beschaffen, je ≥ 10.000 Wörter, so nah wie möglich an 1400–1450 und am
  Alpenraum:
  (a) makkaronischer lateinisch-deutscher Medizin- oder Rezepttext;
  (b) Jüdisch-Deutsch (Altjiddisch) in hebräischer Schrift;
  (c) norditalienische Volkssprache (venezianisch/lombardisch), möglichst Kräuter- oder Rezepttext;
  (d) bairisch-österreichisches oder alemannisches Deutsch des frühen 15. Jh.
  Jeweils der natürliche Text und dessen einfache Substitution. Pseudo-Zeilen.
- **Kriterium (wie H-010):** h2 mit Wortgrenze, Buchstaben als Einheiten, gemessen auf gleicher
  Wortzahl N = min(Korpus, Voynich-Teil).
  - Voynich wird in 6 Varianten auf die ersten N Wörter gekürzt; σ per Seiten-Bootstrap (100) bei
    gleicher Größe.
  - Ein Text gilt als ausgeschlossen, wenn Voynich in allen 6 Varianten mehr als 3σ unter seinem h2
    liegt, auf Exploration **und** Holdout.
  - Beim Holdout gilt N = min(Korpus, Holdout).
- **Vorhersage:** Alle Instanzen sind ausgeschlossen.
- **Falsifikation:** Mindestens eine Instanz ist nicht ausgeschlossen.
- **Berichtet werden auch:** Starrheit, sd_len, B_in.

## H-091: Eine Silbennotation erreicht die Voynich-Kennzahlen zugleich
- **Verfahren:**
  - Klartext-Wörter werden orthographisch in Silben zerlegt. Silbenkern ist eine Vokalfolge. Zwischen
    zwei Kernen geht der letzte Konsonant in den Anlaut, die übrigen in den Auslaut. Konsonanten am
    Wortende gehören zur letzten Silbe.
  - Jede Silbentype erhält eine **feste Glyphengruppe**, und das Wort ist die Verkettung dieser
    Gruppen.
  - Gruppen-Inventar: alle Folgen aus 1–3 GLYPH_V1-Einheiten innerhalb von Voynich-Wörtern des
    Explorationsteils, nach Häufigkeit geordnet.
  - **T1 (Rang):** häufigste Silbe → häufigste Gruppe usw.
  - **T2 (Zufall, Kalibrierung):** Zuordnung zufällig aus dem Inventar, gewichtet nach Häufigkeit,
    100 Seeds.
- **Klartexte:** alle Texte mit Vokalschrift: lat, ita, pro, gmh, ces_old, lat_verse, haw sowie die
  neuen (a), (c) und (d). Ausgenommen sind Texte ohne Vokalschrift (heb, ara, Altjiddisch).
- **Kennzahlen (EVA):** h2, Starrheit, sd_len, Ø Länge, B_in. σ aus dem Seiten-Bootstrap des
  Voynich-Explorationsteils.
- **Vorhersage:** Mindestens eine T1-Instanz liegt auf **allen 5** Kennzahlen innerhalb von 3σ.
- **Falsifikation:** keine T1-Instanz.
- **Wenn die Vorhersage hält**, wird zusätzlich geprüft:
  1. ob die Instanz gegen den Voynich-Holdout ebenfalls besteht (σ dort);
  2. ob T1 besser ist als 95 % der T2-Tabellen desselben Klartexts (sonst ist die Nähe Mechanismus +
     Voynich-Bausteine, nicht Zuordnung).
- **Berichtet wird zusätzlich:** R für lat_verse in Silbennotation (echte Verszeilen).
- **Freiheitsgrade:** Silbenregel (1), Gruppen-Inventar (1), Rangkopplung (1) sowie die Wahl des
  Klartexts (≥ 10).

## H-092: „Silbe = Wort“ – jede Klartextsilbe wird ein Voynich-Wort (registriert vor der Berechnung)

- **Anlass:** Die Starrheit verlangt schablonenhafte *Wörter*. H-091 klebt Gruppen zu Wörtern und
  verliert sie, Naibbe (1–2 Buchstaben je Wort) behält sie. Eine **feste** Zuordnung Silbe → Wort
  überträgt die starke Silbenabfolge innerhalb von Klartextwörtern auf benachbarte Chiffrewörter.
  Das könnte die Wortgrenzen-Abhängigkeit (B) erzeugen, die Naibbe und Codebuch fehlt.
- **Verfahren:** Silbenzerlegung wie H-091. Jede Silbe des Texts ergibt ein Chiffrewort, die
  Klartext-Wortgrenzen entfallen. Chiffre-Wortschatz: Voynich-Wortformen des Explorationsteils.
  - **T1:** Die häufigste Silbe wird das häufigste Voynich-Wort usw.
  - **T2:** zufällige injektive Zuordnung, gewichtet nach Wortformhäufigkeit, 100 Seeds je Klartext.
  - Länge: die ersten 28.566 Chiffrewörter.
- **Klartexte, Kennzahlen und σ:** wie H-091.
- **Vorhersage:** Mindestens eine T1-Instanz liegt auf allen 5 Kennzahlen innerhalb von 3σ.
- **Falsifikation:** keine T1-Instanz.
- **Wenn die Vorhersage hält:** Holdout-Prüfung und Vergleich mit T2 wie in H-091.
- **Freiheitsgrade:** wie H-091, **zusätzlich die Übernahme des Voynich-Wortschatzes** (sehr groß;
  Starrheit und Wortlängen sind dadurch weitgehend eingebaut). Aussagekräftig ist hier vor allem
  **B_in** sowie der Vergleich T1 gegen T2.

---

## Ergebnisse Iteration 5 (2026-12-02; `src/test_h090.py`, `src/test_syllabic.py`, `results/h090.json`, `h091*`, `h092*`)

Korpora (Abweichungen von der Registrierung beim Beschaffen festgehalten in `data/corpora/SOURCES.json`, vor der Berechnung):
- (a) `lat_ger_mac`: Erlauer Spiele (lateinisch-deutsches Spiel, nicht Rezepttext), OCR, 22.217 Wörter.
- (b) `yid_old`: Altjiddisch, überwiegend Druck von 1697 statt 15. Jh., 10.027 Wörter.
- (c) `ita_north`: venezianisches Kochbuch, 13.215 Wörter.
- (d) `bar_early`: Schiltberger (bairisch, frühes 15. Jh.), 37.297 Wörter, gekürzt auf 28.566.

### H-090 – Vorhersage hält: alle vier ausgeschlossen

| Korpus | h2 | Starrheit | sd_len | B_in | Abstand Exploration | Abstand Holdout |
|---|---:|---:|---:|---:|---:|---:|
| lat_ger_mac | 3,24 | 0,065 | 2,03 | 0,031 | 31,7σ | 18,2σ |
| yid_old | 3,09 | 0,139 | 1,34 | 0,050 | 25,7σ | 15,1σ |
| ita_north | 2,98 | 0,109 | 2,29 | 0,138 | 16,6σ | 10,7σ |
| bar_early | 3,08 | 0,068 | 2,13 | 0,091 | 27,9σ | 12,0σ |
| Voynich (EVA … GLYPH_V2) | 2,14–2,55 | 0,19 | 1,79 | 0,17 | | |

(Abstand = kleinster Abstand über die 6 Varianten, Voynich unter dem Korpus-h2. Die einfache
Substitution ist in allen Kennzahlen identisch mit dem Klartext.)

- Mischsprache und regionale Schreibung verschieben h2 nicht in Richtung Voynich. Alle liegen im Band
  der acht Prosasprachen (2,98–3,24 gegen 3,03–3,83).
- Am nächsten kommt das Venezianische (2,98). Es hat auch die höchste Wortgrenzen-Abhängigkeit
  (B_in 0,14, Voynich 0,17), vermutlich durch die vokalischen Auslaute.
- Altjiddisch in hebräischer Schrift (ohne volle Vokalisierung) hat die schmalste Längenverteilung
  (sd_len 1,34) und die höchste Starrheit (0,14) aller natürlichen Texte. Bei h2 liegt es aber 26σ
  daneben.
- **Einschränkung:** (a) ist OCR, (b) stammt aus dem Jahr 1697. Das schwächt die Aussage zu
  „Sprache des 15. Jh.“, nicht die zum Sprachtyp.

### H-091 – falsifiziert (keine T1-Instanz besteht)

- T1 (Rang): max|z| 76–111 bei allen zehn Klartexten.
- Das Muster ist überall gleich:
  - h2 zu hoch (+31…+62σ);
  - Starrheit viel zu niedrig (0,04–0,09 gegen 0,19);
  - Wörter zu lang und zu breit gestreut (sd_len 2,3–3,3);
  - B_in zu niedrig (−8…−18σ).
- T2 (Zufall) ist nicht besser: bestes Seed 56–98σ, kein Seed besteht.
- Hawaiianisch kommt bei h2 am nächsten (2,55), verliert aber bei der Wortlänge.
- lat_verse in Silbennotation: B_in und B_lb negativ, R also nicht definiert. Die Silbennotation
  zerstört die Wortgrenzen-Abhängigkeit, auch die der echten Verse.
- **Lesart:** Feste Silbengruppen aneinanderzukleben ergibt keine Voynich-Wörter. Die Wörter werden
  lang und uneinheitlich, und die Slot-Ordnung geht verloren.

### H-092 – falsifiziert (keine T1-Instanz besteht)

- T1 (Rang): max|z| 17–66.
  - h2 zu niedrig (1,41–1,97).
  - Starrheit zu hoch (0,21–0,30), weil die häufigsten Voynich-Wörter überrepräsentiert sind.
- T2 (Zufall) liegt näher: bestes Seed 11,6–15,7σ, Median 15–21σ, kein Seed besteht.
- Bei T2 treffen die ersten vier Kennzahlen fast (Median aller Klartexte):

  | | h2 | Starrheit | sd_len | Ø Länge |
  |---|---:|---:|---:|---:|
  | T2 | 2,01–2,22 | 0,17–0,19 | 1,71–1,79 | 5,1–5,4 |
  | Voynich | 2,10 | 0,19 | 1,79 | 5,02 |

  Das ist wie registriert eingebaut, weil der Voynich-Wortschatz übernommen wird.
- **Entscheidend ist B_in:** T1 0,008–0,029, T2 0,008–0,043, Voynich 0,17. Das sind −15 bis −17σ in
  **jeder** Instanz, unabhängig vom Klartext. Die feste Silbe→Wort-Zuordnung überträgt die
  Silbenabfolge nicht auf Endglyphe→Anfangsglyphe.
- Rang-Kopplung (T1) ist schlechter als Zufall (T2): Die Frequenzangleichung hilft nicht.

### Gemeinsame Lesart (nicht registriert, Idee für eine nächste Iteration)

- Willkürliche Codes erzeugen die Wortgrenzen-Abhängigkeit nicht, ganz gleich auf welcher Ebene
  (Buchstabe: Naibbe; Wort: Codebuch; Silbe: H-091/092). Sie entsteht nur, wenn **Endglyphe und
  nächste Anfangsglyphe selbst die Klartext-Einheiten tragen**, die aneinanderstoßen. In natürlicher
  Sprache sind das Laute (Sandhi, Elision, Vokalfolgen). Das Venezianische mit dem höchsten
  natürlichen B_in passt dazu.
- **Folge für den Hypothesenraum:** Wenn Voynich überhaupt Sprache trägt, dann wahrscheinlich in
  einer Notation, in der die Wortränder **lautnah** sind, also kein Code mit beliebiger
  Zuordnungstabelle. Diese Lesart ist eine Deutung von drei Fehlschlägen und kein Test. Sie müsste
  als eigene Hypothese registriert werden. Ein möglicher Prüfweg: B_in eines Klartexts unter
  Zuordnungen, die Ränder lautgetreu lassen und das Wortinnere beliebig verschlüsseln.

---

# Iteration 6 (registriert 2026-12-02, vor Beschaffung des Sanskrit-Korpus und vor jeder Berechnung)

**Anlass:** Iteration 5 legt nahe, dass Voynichs Wortgrenzen-Abhängigkeit (B_in 0,17) nur entsteht,
wenn die Wortränder **lautgetreu** sind. Vorab bekannt aus H-070/H-090: Natürliche Texte erreichen in
Buchstaben nur B_in 0,04–0,14 (Höchstwert Altvenezianisch). Eine Abbildung der Ränder kann das MI
nicht wesentlich über den Klartextwert heben (Datenverarbeitungs-Ungleichung; die Nullkorrektur
ändert das nur geringfügig). Deshalb braucht der Test eine Sprache, deren **Schrift** Lautverschmelzungen
an der Wortgrenze festhält: Sanskrit mit geschriebenem Sandhi. Wie Hawaiianisch (H-082) ist das ein
**Vergleich des Mechanismus**, keine Herkunftsbehauptung.

## H-100: Lautgetreue Wortränder plus Voynich-Wortinneres treffen alle fünf Kennzahlen zugleich
- **Verfahren** (`synth.edge_faithful`):
  - Voynich-Wörter des Explorationsteils (EVA, Komma als Wortgrenze) mit mindestens 2 Zeichen werden
    in Anfangszeichen, Inneres (Zeichenfolge dazwischen, auch leer) und Endzeichen zerlegt. Daraus
    entstehen drei Inventare, nach Häufigkeit geordnet.
  - Jedes Klartext-Wort (Buchstaben) wird zu A(erster Buchstabe) + I(Inneres als Typ) + E(letzter
    Buchstabe). Ein einbuchstabiges Wort x wird zu A(x) + E(x).
  - **T1 (Rang):** Alle drei Tabellen nach Rang. Gibt es mehr Klartext-Einheiten als
    Inventareinträge, wird zyklisch zugeordnet; mehrere Klartext-Einheiten fallen dann zusammen.
  - **T2 (Zufall):** Für A und E je eine zufällige Permutation über dieselben Rangplätze, für I eine
    zufällige Zuordnung, gewichtet nach Inventarhäufigkeit. 100 Seeds je Klartext.
  - **K (Kontrolle, willkürliche Ränder):** Anfangs- und Endzeichen hängen nicht vom Buchstaben,
    sondern vom Klartext-**Worttyp** ab. Sie werden je Typ fest gezogen, gewichtet nach
    Inventarhäufigkeit. Das Innere wird wie bei T1 gebildet. 20 Seeds je Klartext.
- **Klartexte:** alle Buchstabenkorpora (lat, ita, pro, gmh, ces_old, heb, ara, lat_verse, haw,
  lat_ger_mac, yid_old, ita_north, bar_early) sowie `san_verse` (H-101). Länge: die ersten 28.566
  Wörter oder der ganze Text. Pseudo-Zeilen wie in H-091.
- **Kennzahlen und σ:** wie H-091 (EVA; h2, Starrheit, sd_len, Ø Länge, B_in; Voynich-Explorationsteil).
- **Vorhersage:** Mindestens eine T1-Instanz liegt auf allen 5 Kennzahlen innerhalb von 3σ.
- **Falsifikation:** keine T1-Instanz.
- **Erwartung vorab:** Ohne Sanskrit ist die Vorhersage wegen B_in voraussichtlich falsch. Der Test
  sagt dann vor allem etwas über die übrigen vier Kennzahlen und über den Abstand von T1 zu K.
- **Wenn die Vorhersage hält:**
  - Prüfung gegen den Voynich-Holdout (Punkt und σ aus `boundary_voynich_holdout.csv` bzw. dem
    Holdout-Bootstrap);
  - B_in(T1) muss über dem 95. Perzentil von K liegen (sonst kommt B nicht von den lautgetreuen
    Rändern).
- **Berichtet wird zusätzlich:** B_in des Klartexts in Buchstaben, damit sichtbar wird, wie viel die
  Abbildung erhält.

## H-101: Geschriebenes Sandhi erreicht Voynichs Wortgrenzen-Abhängigkeit
- **Korpus `san_verse`:**
  - Sanskrit-Verstext in IAST, **mit angewandtem Sandhi** (Saṃhitā-Form, keine aufgelöste
    Padapāṭha-Fassung), mindestens 10.000 Wörter, aus GRETIL.
  - Bevorzugt Bhagavadgītā und weitere Kapitel aus dem Mahābhārata oder Rāmāyaṇa.
  - Eine Zeile entspricht einem Halbvers, wie ihn die Edition setzt. Kapitel bilden die Seiten.
  - Versnummern, Daṇḍas und Satzzeichen werden entfernt; Normalisierung mit `synth.normalise_word`
    (der Avagraha fällt dabei weg).
- **Kennzahl:** B_in in Buchstaben, Unicode-Buchstaben als Einheiten, auf den echten Zeilen (wie
  H-081). Schwelle aus dem Voynich-Explorationsteil (EVA, Komma als Wortgrenze): B = 0,1735,
  σ = 0,0097.
- **Vorhersage:** B_in(san_verse) ≥ B_voy − 3σ = 0,144.
- **Falsifikation:** B_in < 0,144.
- **Wenn die Vorhersage hält:** dieselbe Prüfung gegen den Voynich-Holdout-Wert (B − 3σ des Holdouts).
- **Nur berichtet, kein Kriterium:**
  - B_in mit IAST-Digraphen als einer Einheit (kh gh ch jh ṭh ḍh th dh ph bh ai au);
  - h2, Starrheit, sd_len, Ø Länge;
  - B_in nach Umbruch in Pseudo-Zeilen.

## H-102: Sandhi-Verse zeigen die Voynich-Signatur aus H-062/H-063
- **Begründung:** Am Ende eines Halbverses wird Sandhi in Editionen meist nicht angewandt. Das
  ergäbe eine starke Wortgrenzen-Abhängigkeit, die am Zeilenumbruch endet. Allein zeigt ein niedriges
  R nichts, denn lateinische Verse ohne Sandhi haben ebenfalls R = 0,04 (H-081). Aussagekräftig ist
  erst die **Kombination**.
- **Kennzahl:** R = B_lb / B_in auf `san_verse` (Halbvers-Zeilen, Kapitel als Seiten;
  `test_linebreak.ratio`).
- **Vorhersage:** B_in ≥ 0,144 (H-101) **und** R ≤ 0,5.
- **Falsifikation:** eine der beiden Bedingungen verfehlt.

## Ergebnisse Iteration 6 (2026-12-02; `src/test_edges.py`, `results/h100*.{csv,json}`, `results/h101.json`)

Korpus `san_verse`: Mahābhārata, Bhīṣmaparvan (Buch 6, mit Bhagavadgītā), Pune-Edition, GRETIL IAST;
62.876 Wörter, 11.199 Halbvers-Zeilen, 117 Kapitel. Nur für Forschung (BORI ©).

### H-101 – Vorhersage hält, auch gegen den Holdout
- B_in(san_verse), Buchstaben auf echten Halbvers-Zeilen: **0,702** (Kapitel-Bootstrap σ 0,007).
  Schwelle Exploration 0,144, Holdout 0,126. Voynich: 0,17 (Exploration), 0,19 (Holdout).
- Mit IAST-Digraphen als Einheit 0,712; auf Pseudo-Zeilen 0,56 (10 Umbrüche: 0,558–0,569).
- Geschriebenes Sandhi erzeugt also eine Wortgrenzen-Abhängigkeit, die **viermal stärker** ist als
  Voynichs. Voynichs Wert ist für eine Schrift mit Sandhi eher klein.
- Die anderen Kennzahlen sind weit von Voynich entfernt (Pseudo-Zeilen, erste 28.566 Wörter): h2 3,38,
  Starrheit 0,06, sd_len 3,73, Ø Länge 7,2.

### H-102 – Vorhersage hält
- R = B_lb / B_in = **0,0003** (B_lb 0,0002 über 11.082 Halbvers-Übergänge).
- Die Abhängigkeit endet am Halbvers-Umbruch **vollständig**, schärfer als bei Voynich (R 0,06–0,08).
- Damit ist die Signatur aus H-062/H-063 – starke Wortgrenzen-Abhängigkeit innerhalb der Zeile, die am
  Zeilenumbruch abreißt – erstmals in einem **natürlichen** Text reproduziert, und zwar durch einen
  bekannten Mechanismus: Lautverschmelzung über die Wortgrenze, die die Schrift festhält, und keine
  Verschmelzung am Versende.

### H-100 – falsifiziert (keine T1-Instanz besteht)
- T1 max|z| 47–80 über alle 14 Klartexte. T2 ist nicht besser: bestes Seed 11,7σ (Hawaiianisch),
  kein Seed besteht.
- **Was die Konstruktion erhält – wie beabsichtigt:**
  - B_in(T1) ≈ B_in(Klartext), zum Beispiel ita_north 0,158 gegen 0,170, lat_verse 0,142 gegen
    0,142, san_verse 0,543 gegen 0,558.
  - Die Kontrolle K (Ränder je Worttyp, nicht je Buchstabe) fällt auf 0,000–0,035. T1 liegt bei
    jedem Klartext über dem 95. Perzentil von K.
  - **Damit ist belegt:** Die Wortgrenzen-Abhängigkeit kommt von den lautgetreuen Rändern und
    verschwindet bei jeder Zuordnung je Wort.
- **Woran sie scheitert:**
  - h2 ist zu hoch (2,44–3,24 gegen 2,10; +24…+80σ), weil die Innentabelle je Typ Voynichs
    Glyphenfolgen-Regeln über die Ränder hinweg bricht.
  - Die Starrheit ist zu niedrig (0,09–0,17 gegen 0,19). Einzige Ausnahme ist Hawaiianisch mit 0,23.
- B_in allein trifft bei ita_north (z −1,6) und knapp nicht bei lat_verse (−3,2).

### Korrektur einer Vorab-Angabe (Regel 3: kein Einzelsample)
- Die Registrierung nannte als bekannt „natürliche Texte in Buchstaben B_in 0,04–0,14“. Das waren
  Einzelwerte aus je einem Pseudo-Zeilen-Umbruch.
- Über 10 Umbrüche (post hoc, nur beschreibend):

  | Text | B_in min | Median | max |
  |---|---:|---:|---:|
  | ita_north | 0,139 | 0,157 | 0,170 |
  | lat_verse | 0,136 | 0,140 | 0,147 |
  | pro | 0,092 | 0,097 | 0,101 |

- Altvenezianisch erreicht Voynichs B_in also schon ohne Sandhi-Schrift annähernd (−1,6σ im Median).
  Die Aussage „Voynichs Wortgrenzen-Abhängigkeit liegt über jeder natürlichen Buchstabenschrift“ wäre
  falsch gewesen.

### Gemeinsame Lesart (nicht registriert)
- Die Wortgrenzen-Abhängigkeit aus Iteration 3 ist **kein** Argument gegen Sprache.
  - Natürliche Sprache mit vokalischen Auslauten (Venezianisch) erreicht sie in der Stärke.
  - Sandhi-Schrift mit Versen erreicht sie in Stärke **und** Zeilengebundenheit, sogar übertroffen.
- Verschlüsselungen mit Tabelle je Wort (Naibbe, Codebuch, Silbe = Wort) bleiben ausgeschlossen, weil
  sie sie zerstören.
- Was keine getestete Sprache und keine Notation zugleich trifft: **h2 ≈ 2,1 zusammen mit Starrheit
  ≈ 0,19**. Das ist jetzt der härteste offene Befund. Die Wortränder sehen nach Lauten aus, das
  Wortinnere ist regelhafter, als es eine Sprache in Buchstaben je zeigt.

---

# Iteration 7 (registriert 2026-12-02, vor jeder Berechnung)

**Voraussetzung (analytisch, keine Hypothese):**
- h2 und die Positionsstarrheit sind invariant unter jeder umkehrbar eindeutigen Umbenennung der
  Einheiten. Eine Schrift mit einer Glyphe je Buchstabe behält deshalb das h2 ihres Klartexts, bei
  allen getesteten Texten 2,44–3,38.
- Voynichs h2 von 2,10 ist nur auf drei Wegen erreichbar:
  1. ein Klartext, der schon in seinen eigenen Einheiten ein niedrigeres h2 hat;
  2. eine **verlustbehaftete Schrift**, die mehrere Laute auf eine Glyphe legt;
  3. Expansion in Glyphengruppen mit fester innerer Ordnung.
- Weg 3 ist in zwei Formen gescheitert: H-014 an sd_len, H-091 am zu hohen h2 beliebiger Gruppen.
- Iteration 7 prüft **Weg 2**, kombiniert mit **Positionsformen**, die die Starrheit erhöhen. Die
  Positionsformen haben historische Vorbilder in Final- und Initialformen semitischer Schriften und
  mittelalterlicher Buchschriften. Die Wortränder bleiben dabei lautgetreu, die Klassen nur vergröbert.

## H-110: Reduzierte Lautschrift mit Positionsformen erreicht h2 und Starrheit zugleich
- **Generator** `synth.reduced_positional(words, k, mode, seed)`:
  - Die Buchstaben des Klartexts werden nach Häufigkeit geordnet. Ihre Klasse ist
    Rang mod k (**T1**) oder eine zufällige Zerlegung in k nichtleere Klassen (**T2**).
  - Klasse c wird geschrieben als:
    - A[c] am Wortanfang,
    - M[c] im Wortinneren,
    - E[c] am Wortende,
    - E[c] bei einbuchstabigen Wörtern.
  - A, M und E sind die Voynich-Einheiten (EVA, Komma als Wortgrenze, Explorationsteil) an
    Anfangs-, Innen- und Endposition. Grundlage sind Wörter mit mindestens 2 bzw. 3 Einheiten, nach
    Häufigkeit geordnet. Ist k größer als ein Inventar, wird zyklisch zugeordnet.
  - Wortlängen bleiben unverändert.
- **Raster:** k ∈ {6, 8, 10, 12, 14, 16, 18, 20, 24, ∞}. Bei ∞ gibt es keine Vergröberung, nur
  Positionsformen.
- **Klartexte:** alle 14 (lat, ita, pro, gmh, ces_old, heb, ara, lat_verse, haw, lat_ger_mac, yid_old,
  ita_north, bar_early, san_verse), je die ersten 28.566 Wörter. Pseudo-Zeilen wie H-091.
- **Stufe 1:** 140 T1-Instanzen, 5 Kennzahlen (EVA) gegen den Voynich-Explorationspunkt, σ wie H-091.
- **Vorhersage P1 (Kern):** Mindestens eine T1-Instanz hat |z_h2| ≤ 3 **und** |z_Starrheit| ≤ 3.
- **Vorhersage P2:** Mindestens eine T1-Instanz liegt auf allen 5 Kennzahlen innerhalb von 3σ.
- **Falsifikation:** keine solche Instanz, für P1 und P2 getrennt.
- **Stufe 2 (Kalibrierung):**
  - Für die beste T1-Instanz je Klartext (kleinstes max(|z_h2|, |z_Starrheit|)) werden 50 T2-Zerlegungen
    bei gleichem k gerechnet.
  - Berichtet wird der Anteil der T2-Zerlegungen, die P1 erfüllen.
  - „Die Zuordnung zählt“ gilt nur, wenn T1 besser ist als 95 % von T2.
- **Validierung:**
  - Jede Instanz, die P1 oder P2 erfüllt, wird mit neuem Umbruch-Seed gegen den
    **Voynich-Holdout** gerechnet.
  - Holdout-Punkt und σ entstehen per Seiten-Bootstrap (100) mit derselben Messfunktion wie
    `generators_voynich.json`.
  - P1/P2 gelten als bestätigt nur, wenn sie auch dort halten.
- **Freiheitsgrade:**
  - 140 Versuche auf 2 Kennzahlen; σ_Starrheit = 0,0016 ist sehr eng. Ein Zufallstreffer bei P1
    ist möglich, deshalb T2 und Holdout.
  - Inventar-Reihenfolge und Zyklik sind fest gewählt.
- **Berichtet wird zusätzlich:**
  - der Verlauf von h2(k) und Starrheit(k) je Klartext;
  - B_in bei vergröberter Schrift, besonders für san_verse: bleibt die Sandhi-Abhängigkeit
    oberhalb von 0,144, wenn h2 auf Voynich-Niveau sinkt?

## Ergebnisse Iteration 7 (2026-12-02; `src/test_reduced.py`, `results/h110_instances.csv`, `results/h110.json`)

### H-110 – falsifiziert (P1 und P2)
- Keine der 140 T1-Instanzen erfüllt P1. Der kleinste Abstand max(|z_h2|, |z_Starrheit|) beträgt
  33,7σ (Hawaiianisch, k = 14), sonst 38–60σ. Auch von den 700 T2-Zerlegungen erfüllt keine P1.
  T1 ist nirgends besser als 95 % von T2.
- Die Holdout-Validierung entfällt, weil keine Instanz P1 oder P2 erfüllt.
- **Das Muster ist bei allen 14 Klartexten gleich:** Mit kleinerem k sinkt h2, aber die Starrheit
  steigt zugleich, über Voynichs Wert hinaus. Beispiel Latein:

  | k | h2 | Starrheit |
  |---:|---:|---:|
  | ∞ | 3,34 | 0,10 |
  | 10 | 3,01 | 0,18 |
  | 8 | 2,81 | 0,23 |
  | 6 | 2,46 | 0,30 |

  Hawaiianisch bei k = 6: 2,24 / 0,36.
- **Lesart:** Jede Kurve läuft an Voynich (2,10 / 0,19) vorbei. Wo die Starrheit stimmt, ist h2 um
  0,8–1,0 bit zu hoch.
- **Sandhi unter Vergröberung:** san_verse fällt von B_in 0,51 (k = ∞) auf 0,12 (k = 8). Sobald die
  Schrift grob genug ist, um h2 zu senken, geht die Sandhi-Abhängigkeit verloren.

### Beschreibend, nach dem Ergebnis gerechnet (nicht registriert): woher Voynichs niedriges h2 kommt
- Gemessen wird h1 (Zeichenvorrat), h2 und h2 nach Mischen der Einheiten **innerhalb** jedes Worts
  (5 Durchläufe). Der „Reihenfolge-Gewinn“ ist h2_gemischt − h2.

  | Text | h1 | h2 | h2 gemischt | Reihenfolge-Gewinn |
  |---|---:|---:|---:|---:|
  | Voynich (EVA) | 3,87 | 2,10 | 3,62 | **1,52** |
  | lat | 4,02 | 3,24 | 3,89 | 0,65 |
  | ita | 3,99 | 3,03 | 3,80 | 0,77 |
  | gmh | 4,14 | 3,08 | 3,93 | 0,84 |
  | haw | 3,33 | 2,59 | 3,12 | 0,53 |
  | ita_north | 3,98 | 2,98 | 3,74 | 0,77 |
  | san_verse | 4,41 | 3,38 | 4,33 | 0,96 |
  | heb | 4,12 | 3,56 | 3,98 | 0,42 |

- **Voynichs Zeichenvorrat ist nicht klein:** h1 = 3,87, fast so viel wie Latein. Das niedrige h2 kommt
  fast vollständig aus der **Reihenfolge im Wort**. Der Reihenfolge-Gewinn ist 1,6- bis 3,6-mal so
  groß wie in jeder getesteten Sprache.
- Das erklärt, warum Weg 2 scheitert: Vergröberung senkt h1, das bei Voynich gar nicht niedrig ist.
- Übrig bleibt eine **Reihenfolge-Regel innerhalb des Worts**, die strenger ist als jede getestete
  Phonotaktik. Sie passt zur bekannten Slot-Grammatik (Zattera). Eine Schrift oder ein Verfahren
  müsste Glyphen in **feste Reihenfolge-Klassen** schreiben, ohne den Zeichenvorrat zu verkleinern.

---

# Iteration 8 (registriert 2026-12-02, vor jeder Berechnung)

**Anlass:** Iteration 7 zeigt, dass Voynichs niedriges h2 aus der Reihenfolge im Wort stammt
(Reihenfolge-Gewinn 1,52 bit), nicht aus einem kleinen Zeichenvorrat. Geprüft wird deshalb Weg 3 in
**geordneter** Form: eine Silbenschrift, die Anlaut, Kern und Auslaut in fester Slot-Ordnung schreibt.
H-091 hatte beliebige Gruppen verkettet, H-092 ganze Silben beliebigen Wörtern zugeordnet. Hier
bleiben die Wortränder lautgetreu, weil Anlaut und Auslaut eigene Zeichen tragen.

## H-120: Silbenschrift in Slot-Ordnung (Anlaut · Kern · Auslaut)
- **Voynich-Inventare:**
  - Wörter des Explorationsteils (EVA, Komma als Wortgrenze), die Zatteras Slot-Modell erfüllen
    (82,5 % der Tokens), werden im Slot-Alphabet in drei Zonen zerlegt:
    - Zone P: Slots 1–5, `[qsd]?[oy]?[lr]?[kptf]?[SC]?`
    - Zone K: Slots 6–9, `[KPTF]?[eEB]?[sd]?[oa]?`
    - Zone S: Slots 10–12, `[iJU]?[dlrmn]?y?`
  - Die Zerlegung folgt dem gierigen Regex in dieser Reihenfolge.
  - Je Zone entsteht ein Inventar der vorkommenden Zeichenfolgen, auch der leeren, nach Häufigkeit
    geordnet. In Zone K wird die leere Folge gestrichen, damit kein leeres Wort entsteht.
- **Klartext:**
  - Silbenzerlegung wie H-091. Die Vokalmenge wird um ā ī ū ṛ ṝ ḷ ē ō für Sanskrit erweitert.
  - Jede Silbe wird in Anlaut (Konsonanten vor dem Kern), Kern (Vokalfolge) und Auslaut zerlegt.
    Silben ohne Vokal haben den ganzen Inhalt als Anlaut und einen eigenen Kern-Typ „leer“.
  - **Jede Silbe wird ein Chiffrewort** P(Anlaut) + K(Kern) + S(Auslaut), zurückgeschrieben in EVA.
    Die Klartext-Wortgrenzen entfallen wie in H-092.
- **T1 (Rang):** je Zone häufigster Typ → häufigste Zeichenfolge. Gibt es mehr Typen als
  Inventareinträge, wird zyklisch zugeordnet.
- **T2 (Zufall):** je Zone zufällige injektive Zuordnung, gewichtet nach Inventarhäufigkeit,
  100 Seeds je Klartext.
- **Kontrolle:** H-092 (ganze Silbe → beliebiges Voynich-Wort; B_in dort 0,01–0,04).
- **Klartexte:** die 11 Texte mit Vokalschrift (lat, ita, pro, gmh, ces_old, lat_verse, haw,
  lat_ger_mac, ita_north, bar_early, san_verse). Länge: die ersten 28.566 Chiffrewörter.
  Pseudo-Zeilen wie H-091.
- **Kennzahlen und σ:** wie H-091 (h2, Starrheit, sd_len, Ø Länge, B_in; EVA; Explorationsteil).
- **Vorhersage P1:** Mindestens eine T1-Instanz liegt auf allen 5 Kennzahlen innerhalb von 3σ.
- **Vorhersage P2 (Ränder):** Mindestens eine T1-Instanz hat B_in ≥ 0,144.
- **Falsifikation:** keine solche Instanz, für P1 und P2 getrennt.
- **Wenn eine Vorhersage hält:**
  - Prüfung gegen den Voynich-Holdout (Punkt und σ wie in H-110 festgelegt, neuer Umbruch-Seed);
  - T1 muss besser sein als 95 % der T2-Zuordnungen, sonst zählt die Zuordnung nicht.
- **Freiheitsgrade:**
  - Die Zoneneinteilung ist eine feste Wahl.
  - Die Zonen-Inventare stammen aus Voynich. h2, Starrheit und Wortlängen sind dadurch teilweise
    eingebaut. Unabhängig prüfen vor allem **B_in** und der Vergleich von T1 mit T2.
- **Berichtet wird zusätzlich:** der Reihenfolge-Gewinn (h2 nach Mischen im Wort − h2) der besten
  Instanz je Klartext.

## Ergebnisse Iteration 8 (2026-12-02; `src/test_slot.py`, `results/h120_instances.csv`, `results/h120.json`, `h120_holdout.csv`)

### H-120 P1 – falsifiziert (keine T1-Instanz trifft alle fünf Kennzahlen)
- T1 max|z|: 12,6 (lat_ger_mac) und 12,9 (gmh) im besten Fall, sonst 17–90.
- T2: Das beste von 1.100 Zufalls-Seeds liegt bei 3,8σ (lat_verse); keines besteht. T1 ist nur bei
  lat_ger_mac besser als 95 % von T2. Die Rangzuordnung zählt also nicht.
- **Was trifft** (T1; Voynich in Klammern):
  - h2: 2,03–2,22 bei 9 von 11 Klartexten (2,10). Innerhalb von 3σ liegen san_verse (−0,3),
    pro (−1,1), ces_old (−1,3), lat_verse (−1,8) und bar_early (+2,9).
  - Reihenfolge-Gewinn: 1,37–1,50 bit (1,52). Bei keiner früheren Familie lag er über 1,0.
  - Starrheit: gmh 0,185 und lat_ger_mac 0,185 innerhalb von 3σ (0,187); sonst 0,20–0,25, zu hoch.
- **Was nicht trifft:**
  - Wortlängen: sd_len 1,19–1,72 (1,79), Ø Länge 4,4–5,0 (5,02). Die Chiffrewörter sind zu
    einheitlich. Nur gmh liegt bei der Ø Länge richtig.
  - Hawaiianisch fällt ganz heraus (h2 1,39, B_in 0,000): Ohne Auslaute bleibt Zone S konstant.
- Diese Kennzahlen sind teilweise **eingebaut**, weil die Zonen-Inventare aus Voynich stammen
  (wie registriert). Unabhängig ist B_in.

### H-120 P2 – hält, auch gegen den Holdout; aber die Zuordnung zählt nicht
- ita: B_in 0,163 (z −1,0); mit neuem Umbruch gegen den Holdout 0,161 (z −1,5).
- Weitere T1-Werte: san_verse 0,123, ita_north 0,122, lat 0,108, lat_verse 0,104; die übrigen
  0,04–0,06.
- T2 erreicht dasselbe: Median 0,144 bei ita, 49 % der Zufallstabellen erfüllen P2. Höchstwerte
  0,24 (ita), 0,20 (san_verse), 0,19 (ita_north).
- B_in ist damit eine Eigenschaft des **Mechanismus** (Auslaut und nächster Anlaut tragen eigene
  Zeichen), nicht der Rangzuordnung. Genau das sollte P2 prüfen.
- Vergleich mit der Kontrolle H-092 (ganze Silbe → beliebiges Wort): dort 0,01–0,04.

### Lesart
- Die Slot-Silbenschrift ist die erste Konstruktion, die **zugleich** Voynichs h2, den
  Reihenfolge-Gewinn und – je nach Klartext – eine Wortgrenzen-Abhängigkeit in Voynich-Stärke liefert.
- Sie besteht das Kriterium trotzdem nicht: Kein Klartext trifft alle fünf, und die Wortlängen sind
  durchweg zu schmal.
- **Vorbehalt:** Drei der fünf Kennzahlen sind über die Voynich-Inventare eingebaut. Der Befund sagt
  „dieser Bauplan ist mit den Daten verträglicher als alle bisherigen“, nicht „so wurde geschrieben“.
  Eine Zuordnung Laut → Zeichen ist damit nicht gefunden; T1 ist nicht besser als Zufall.

---

# Iteration 9 (registriert 2026-12-02, vor jeder Berechnung)

**Anlass:** H-120 trifft h2, Reihenfolge-Gewinn und teils B_in, aber drei Kennzahlen sind über die
Voynich-Inventare eingebaut. Geprüft werden deshalb zwei Befunde, die **nicht** eingebaut sind und
die das Verfahren nur über den Klartext erreichen kann: die Zeilengebundenheit (H-063) und die
Ähnlichkeit zur Zeile darüber (H-064).

**Nicht getestet (bewusst):** eine Variante mit mehrsilbigen Wörtern für die Wortlängen. Ich habe
keine Regel gefunden, die ohne zusätzliche frei wählbare Stellgröße auskommt. Eine solche Variante
wäre Anpassung an sd_len, kein Test.

## H-130: Slot-Silbenschrift auf Verstexten zeigt Voynichs Zeilengebundenheit
- **Klartexte:** `lat_verse` (ein Hexameter je Zeile) und `san_verse` (ein Halbvers je Zeile), mit
  ihren echten Zeilen und Kapiteln als Seiten.
- **Verfahren:** `synth.slot_syllabary` wie H-120, T1 (Rang) über den ganzen Text. Jede Klartextzeile
  wird zur Chiffrezeile ihrer Silbenwörter. Dazu 20 T2-Tabellen je Text als Kalibrierung.
- **Kennzahl:** R = B_lb / B_in (`test_linebreak.ratio`, 200 Permutationen), EVA-Einheiten.
  Voynich: R = 0,06 (σ 0,04), B_in = 0,17.
- **Vorhersage P1:** R ≤ 0,30 bei B_in ≥ 0,02 für beide Texte (Schwelle wie H-081).
- **Vorhersage P2:** Mindestens ein Text hat zusätzlich B_in ≥ 0,144.
- **Falsifikation:** P1 bzw. P2 verfehlt.
- **Berichtet wird zusätzlich:** R und B_in des Klartexts in Buchstaben; Anteil der T2-Tabellen, die
  P1 erfüllen.

## H-131: Dieselben Texte zeigen die Ähnlichkeit zur Zeile darüber (H-064)
- **Metrik wie H-064:** Für jedes mittlere Wort einer Zeile die kleinste normierte Editierdistanz zu
  den mittleren Wörtern der Zeile D = 1 darüber, gemittelt. Nullmodell: Zeilenreihenfolge innerhalb
  des Kapitels permutiert (50 Permutationen). Kapitel treten an die Stelle der Absätze; die erste
  Zeile jedes Kapitels entfällt.
- **Umfang:** lat_verse ganz (2.269 Zeilen), san_verse die ersten 3.000 Zeilen (Rechenzeit).
- **Instanzen:** T1-Chiffretext aus H-130 und der Klartext in Buchstaben.
- **Vorhersage:** Mindestens ein Chiffretext zeigt einen Effekt mit z ≤ −3 (ähnlicher als zufällig).
  Voynich-Holdout: Effekt −0,022, z = −4,8.
- **Falsifikation:** kein Chiffretext mit z ≤ −3.
- **Lesart vorab:** Hält H-130, aber H-131 nicht, dann erklärt „Verse in Slot-Silbenschrift“ die
  Zeilengrenze, aber nicht die Ähnlichkeit benachbarter Zeilen. Dafür bräuchte es einen Klartext mit
  Wiederholung von Zeile zu Zeile (Liste, Formel, Litanei) oder einen Schreibprozess.

## Ergebnisse Iteration 9 (2026-12-02; `src/test_slot_lines.py`, `results/h130.json`)

### H-130 P1 – hält; P2 – knapp falsifiziert
| Text | Fassung | B_in | B_lb | R |
|---|---|---:|---:|---:|
| lat_verse | Klartext (Buchstaben) | 0,143 | 0,006 | 0,044 |
| lat_verse | Slot-Silbenschrift T1 | 0,124 | 0,003 | 0,024 |
| san_verse | Klartext (Buchstaben) | 0,702 | 0,000 | 0,000 |
| san_verse | Slot-Silbenschrift T1 | 0,142 | 0,002 | 0,012 |
| Voynich (EVA) | | 0,173 | 0,011 | 0,063 |

- **P1 hält** für beide Texte (R ≤ 0,30 bei B_in ≥ 0,02). Alle 40 T2-Tabellen erfüllen P1 ebenfalls
  (R 0,00–0,09). Die Zeilengebundenheit ist also eine Eigenschaft von Verstext und Bauplan, nicht der
  Zuordnung.
- **P2 ist falsifiziert, knapp:** san_verse erreicht B_in 0,1422 gegen die Schwelle 0,144. Die
  T2-Tabellen streuen um diese Schwelle (san_verse 0,10–0,19, Median 0,15; lat_verse 0,08–0,20,
  Median 0,14). Das Ergebnis ist ein Grenzfall, kein klarer Fehlschlag, bleibt aber nach der
  registrierten Regel falsifiziert.
- Die Silbenschrift senkt die Sandhi-Abhängigkeit des Sanskrit von 0,70 auf Voynich-Niveau.

### H-131 – hält (Sanskrit), nicht für Latein
| Text | Fassung | Effekt D = 1 | z |
|---|---|---:|---:|
| lat_verse | Klartext | −0,002 | −1,5 |
| lat_verse | Slot-Silbenschrift T1 | −0,001 | −1,4 |
| san_verse | Klartext | −0,024 | −15,4 |
| san_verse | Slot-Silbenschrift T1 | −0,011 | −14,2 |
| Voynich (Holdout) | | −0,022 | −4,8 |

- Sanskrit-Epik zeigt die Ähnlichkeit zur Zeile darüber schon im Klartext, in der Stärke des
  Voynich-Effekts. Die Silbenschrift erhält sie abgeschwächt. Ursache sind vermutlich die
  Formelsprache und die Parallelismen der Epik (nicht geprüft).
- Lateinische Lehrverse zeigen sie nicht. Der Effekt hängt also an der **Textsorte**, nicht am
  Bauplan.
- Die z-Werte sind nicht direkt vergleichbar: 3.000 Zeilen gegen den kleinen Voynich-Holdout.

### Lesart
- Ein formelhafter Verstext in Slot-Silbenschrift reproduziert jetzt vier Voynich-Befunde zugleich,
  von denen zwei nicht eingebaut sind: h2 und Reihenfolge-Gewinn (eingebaut), dazu die
  Zeilengebundenheit und die Ähnlichkeit zur Zeile darüber (nicht eingebaut). B_in liegt an der
  Schwelle.
- Offen bleiben die Wortlängen (zu schmal), die Starrheit (meist zu hoch) und die Label-Grammatik
  (H-040, nicht geprüft).
- Vorbehalte wie bei H-120: Inventare aus Voynich, Zuordnung nicht besser als Zufall, Sanskrit nur
  als Vergleich des Mechanismus. Der Befund lautet: **Die Voynich-Signaturen sind mit formelhaftem
  Verstext in einer Silbenschrift mit fester Zeichenreihenfolge verträglich.** Ein Beleg dafür, dass
  es so ist, ist das nicht.

---

# Iteration 10 (registriert 2026-12-03, vor Beschaffung der Korpora und vor jeder Berechnung)

**Anlass:** H-131 hält bisher nur für Sanskrit-Epik. Geprüft wird, ob ein **europäischer formelhafter
Text** aus dem zeitlichen und räumlichen Umfeld der Handschrift dieselben nicht eingebauten Befunde
zeigt.

## H-140: Europäischer formelhafter Text in Slot-Silbenschrift zeigt Zeilengebundenheit und Ähnlichkeit zur Zeile darüber
- **Korpora** (neu zu beschaffen, je mindestens 8.000 Wörter, möglichst 14.–15. Jh., Latein oder
  Volkssprache aus dem Raum Süddeutschland / Alpen / Norditalien):
  - `lat_form`: lateinischer formelhafter Text mit einer Einheit je Zeile (Litanei, Benediktionen,
    Segens- oder Beschwörungsformeln, Hymnen- oder Sequenzverse);
  - `ger_form`: deutscher formelhafter Text mit einer Einheit je Zeile (Segen, Reimgebete,
    gereimte Rezepte oder Merkverse).
  - Eine Zeile ist die Einheit, die die Edition setzt (Vers, Anrufung, Eintrag). Abschnitte der
    Edition bilden die Seiten; gibt es keine, Blöcke zu 30 Zeilen.
  - Fortlaufende Prosa, die erst künstlich umbrochen werden müsste, ist nicht zulässig.
- **Verfahren:** `synth.slot_syllabary`, T1, wie H-130; dazu der Klartext in Buchstaben.
- **Kennzahlen:**
  - R = B_lb / B_in (wie H-130);
  - Ähnlichkeit zur Zeile darüber, D = 1 (wie H-131, 50 Permutationen, höchstens 3.000 Zeilen).
- **Vorhersage:** Mindestens ein Text zeigt in der Silbenschrift **zugleich** R ≤ 0,30 (bei
  B_in ≥ 0,02) und einen Zeile-darüber-Effekt mit z ≤ −3.
- **Falsifikation:** kein Text erfüllt beides.
- **Berichtet wird zusätzlich:** B_in gegen die Schwelle 0,144; die fünf Kennzahlen aus H-120 auf
  Pseudo-Zeilen; dieselben Größen für den Klartext.
- **Vorbehalt vorab:** Litaneien wiederholen ganze Wörter von Zeile zu Zeile („ora pro nobis“). Ein
  starker Effekt dort zeigt Verträglichkeit mit einer Textsorte, nicht mehr. Die Wiederholungsrate
  identischer Wörter wird deshalb mitberichtet und mit Voynich verglichen (Voynich-Wert aus dem
  Explorationsteil).

## Ergebnisse Iteration 10 (2026-12-03; `src/test_form.py`, `results/h140.json`)

**Korpora und Abweichungen** (vor der Berechnung bekannt, Details in `data/corpora/SOURCES.json`):
- `lat_form`: *Psalterium majus B. M. V.* (Bonaventura zugeschrieben), 13. Jh. statt 14.–15. Jh.,
  Herkunft ungesichert; Gebetsverse in Psalterform, keine Litanei. 9.405 Wörter, 804 Zeilen,
  150 Abschnitte zu 5–6 Zeilen.
- `ger_form`: Liederbuch der Clara Hätzlerin (Augsburg 1471, Auswahl der Bibliotheca Augustana),
  Lieder, Reimpaarreden und Spruchlisten statt Segen. 15.503 Wörter, 2.912 Verse, 74 Abschnitte.

### H-140 – Vorhersage hält (über `ger_form`), mit deutlichen Einschränkungen
| Text | Fassung | B_in | R | Zeile darüber: Effekt | z | identische Wörter zur Zeile darüber |
|---|---|---:|---:|---:|---:|---:|
| ger_form | Klartext | 0,035 | 0,28 | −0,011 | −4,8 | 6,2 % |
| ger_form | Slot-Silbenschrift T1 | 0,034 | 0,24 | −0,008 | −5,6 | 7,5 % |
| lat_form | Klartext | 0,039 | (B_lb negativ) | −0,021 | −3,1 | 11,4 % |
| lat_form | Slot-Silbenschrift T1 | 0,054 | 0,00 | −0,007 | −1,5 | 19,1 % |
| Voynich | | 0,173 | 0,063 | −0,022 (Holdout) | −4,8 | 6,6 % |

- **ger_form erfüllt beide Bedingungen** (R ≤ 0,30 bei B_in ≥ 0,02; z ≤ −3). Die Ähnlichkeit zur
  Zeile darüber ist damit nicht an Sanskrit gebunden. Sie tritt auch in einem deutschen
  Verstext von 1471 aus Augsburg auf.
  - *Korrektur 2026-12-03:* Die erste Fassung vermutete hier den Paarreim. Das ist unplausibel, weil
    die Metrik nur **mittlere** Wörter vergleicht und Reimwörter am Zeilenende ausschließt. Die
    Ursache ist ungeklärt (Formeln, Themenwörter, Parallelismus).
- Der Anteil identischer Wörter zur Zeile darüber liegt bei ger_form (6,2–7,5 %) nahe am
  Voynich-Wert (6,6 %). Der Effekt beruht dort also nicht auf litaneiartiger Wortwiederholung.
- **Einschränkungen:**
  - Die Wortgrenzen-Abhängigkeit ist bei beiden Texten schwach (0,03–0,05 gegen 0,17). Mit so
    kleinem B_in ist R = 0,24 wenig aussagekräftig und weit von Voynichs 0,06 entfernt.
  - Der Effekt zur Zeile darüber ist bei ger_form nur ein Drittel so groß wie bei Voynich.
  - lat_form ist für die Zeile-darüber-Prüfung **nicht aussagekräftig**: Nur 4 der 150 Abschnitte
    sind lang genug für die Metrik.
  - Fünf Kennzahlen auf Pseudo-Zeilen (T1): ger_form max|z| 14,2 (B_in), lat_form 28,1 (sd_len).
- **Lesart:** Kein einzelner europäischer Text zeigt alles zugleich. Die Bausteine verteilen sich:
  Zeile-darüber-Ähnlichkeit bei Reimversen (ger_form), Wortgrenzen-Abhängigkeit in Voynich-Stärke bei
  vokalisch auslautenden Sprachen (ita, ita_north), beides zusammen bisher nur bei Sanskrit.

---

# Iteration 11 (registriert 2026-12-03, vor Beschaffung des Korpus und vor jeder Berechnung)

Arbeitsmodus ab hier: selbstständig, ohne Zwischenfreigabe (Auftrag vom 2026-12-03, Budget 40 US-$
API-Äquivalent). Registrierung, Holdout-Regel und Commits gelten unverändert.

## H-150: Italienische Reimverse verbinden Wortgrenzen-Abhängigkeit und Ähnlichkeit zur Zeile darüber
- **Korpus `ita_verse`:** italienische (toskanische oder norditalienische) Verse des 14./15. Jh., ein
  Vers je Zeile, mindestens 10.000 Wörter, bevorzugt formelhaft (Lauden, Cantari, Lehrgedicht).
  Abschnitte der Edition als Seiten.
- **Verfahren und Kennzahlen:** wie H-140 (Slot-Silbenschrift T1; R, B_in, Zeile darüber D = 1).
- **Vorhersage:** In der Silbenschrift gilt zugleich B_in ≥ 0,144, R ≤ 0,30 und Zeile-darüber-Effekt
  mit z ≤ −3.
- **Falsifikation:** eine der drei Bedingungen verfehlt.

## H-160: Voynichs Drei-Zonen-Profil liegt in der Hülle natürlicher Silbenstruktur
- **Idee:** Entropien und Transinformationen sind invariant unter jeder umkehrbaren Umbenennung. Ob
  Voynich-Wörter Silben aus Anlaut · Kern · Auslaut sein können, lässt sich deshalb **ohne jede
  Zuordnung** prüfen: Die Zonen P, K, S (Definition wie H-120) müssten sich statistisch so verhalten
  wie die Silbenteile irgendeiner Sprache. Das prüft den Bauplan selbst, nicht eingebaute Inventare.
- **Voynich:** Wörter des Explorationsteils (EVA, Komma als Wortgrenze), die das Slot-Modell erfüllen,
  zerlegt in (P, K, S); leere Zonen sind eigene Typen. Nachbarpaare: aufeinanderfolgende solche
  Wörter derselben Zeile.
- **Sprachen:** die 11 Texte mit Vokalschrift; Silbenteile (Anlaut, Kern, Auslaut) nach
  `synth._syllable_parts`, Pseudo-Zeilen wie bisher, Nachbarpaare = aufeinanderfolgende Silben einer
  Zeile. Alle Texte auf dieselbe Zahl N von Einheiten gekürzt (N = Zahl der Voynich-Wörter im Modell).
- **Profil (7 Größen, in bit):**
  - H(P), H(K), H(S);
  - I(P;K), I(K;S), I(P;S) innerhalb der Einheit;
  - I(S; P der nächsten Einheit).
  Alle I als Überschuss über den Mittelwert von 20 Permutationen.
- **Zuordnungen:** alle 6 Zuordnungen von (Anlaut, Kern, Auslaut) zu (P, K, S).
- **σ:** Seiten-Bootstrap des Voynich-Profils (100).
- **Vorhersage:** Für mindestens eine Zuordnung liegt Voynich auf allen 7 Größen innerhalb der
  Sprachen-Hülle [min − 3σ, max + 3σ].
- **Falsifikation:** für keine Zuordnung. Dann ist die Lesart „ein Voynich-Wort = eine Silbe aus drei
  Zonen dieser Einteilung“ für Sprachen dieses Typs ausgeschlossen.
- **Wenn die Vorhersage hält:** Wiederholung auf dem Voynich-Holdout (Sprachen auf dessen N gekürzt).
- **Berichtet wird zusätzlich:** Anteil leerer Zonen bzw. Silbenteile; die Größe mit dem größten
  Abstand je Zuordnung.
- **Freiheitsgrade:** Zoneneinteilung (fest, aus H-120), Silbenregel (fest), 6 Zuordnungen,
  11 Sprachen als Hülle. Eine Hülle über 11 Sprachen ist großzügig; ein Ausschluss ist deshalb
  aussagekräftiger als ein Bestehen.

## Ergebnis H-160 (2026-12-03; `src/test_zones.py`, `results/h160.json`) – falsifiziert
- Für **keine** der 6 Zuordnungen liegt Voynich in der Hülle der 11 Sprachen. Die Holdout-Prüfung
  entfällt deshalb.
- Natürliche Zuordnung (P = Anlaut, K = Kern, S = Auslaut), Voynich gegen Hülle:

  | Größe | Voynich | Sprachen (min–max) | Abstand |
  |---|---:|---:|---:|
  | H(P) | 5,04 | 2,98–4,84 | 7,2σ |
  | H(K) | 3,61 | 2,73–3,52 | 2,8σ |
  | H(S) | 2,88 | 0,00–4,32 | innerhalb |
  | I(P;K) | 0,77 | 0,24–0,81 | innerhalb |
  | **I(K;S)** | **1,20** | 0,00–0,83 | **33,7σ** |
  | I(P;S) | 0,40 | 0,00–0,88 | innerhalb |
  | I(S; nächstes P) | 0,19 | 0,00–0,62 | innerhalb |

- Die anderen Zuordnungen scheitern noch deutlicher (schlechteste Größe 29–54σ).
- **Woran es liegt:** Zone K und Zone S hängen in Voynich mit 1,20 bit zusammen. Das ist weit mehr, als
  Kern und Auslaut einer Silbe in irgendeiner der Sprachen zusammenhängen (höchstens 0,83, im
  Mittelhochdeutschen). Außerdem ist Zone K in 15,5 % der Wörter leer; ein Silbenkern fehlt in
  Sprachen praktisch nie (0–2,8 %).
- **Folge:** Die Lesart aus H-120 – ein Voynich-Wort ist eine Silbe aus Anlaut · Kern · Auslaut in
  dieser Zoneneinteilung – ist für Sprachen dieses Typs ausgeschlossen. Die Treffer von H-120 bei h2
  und Reihenfolge-Gewinn kamen aus den übernommenen Inventaren, wie dort als Vorbehalt notiert.
- Bemerkenswert: I(S; nächstes P) liegt mit 0,19 **innerhalb** der Sprachen-Hülle, am unteren Rand.
  Die Wortgrenzen-Abhängigkeit ist für Silbenfolgen eher schwach als stark.
- Anmerkung: ita_north hat nur 23.431 Silben statt N = 23.568.

## H-161: Irgendeine Dreiteilung der Slot-Folge verhält sich wie Silbenteile (registriert nach H-160, vor der Berechnung)
- **Anlass:** Die Zonengrenzen von H-120/H-160 (nach Slot 5 und Slot 9) waren eine feste Wahl. Der
  Ausschluss könnte an dieser Wahl hängen.
- **Verfahren:** Alle 55 Dreiteilungen der 12 Slots durch zwei Schnitte (nach Slot a und Slot b,
  1 ≤ a < b ≤ 11). Für jede Teilung das Profil aus H-160 und der Vergleich mit der Sprachen-Hülle
  unter allen 6 Zuordnungen. Sprachen-Profile und σ-Verfahren wie H-160; σ je Teilung aus 30
  Bootstraps.
- **Vorhersage:** Mindestens eine Teilung ist unter mindestens einer Zuordnung verträglich (alle
  7 Größen innerhalb der Hülle ± 3σ).
- **Falsifikation:** keine der 330 Kombinationen. Dann ist „Voynich-Wort = eine Silbe, in
  Slot-Reihenfolge geschrieben“ unabhängig von der Zonenwahl ausgeschlossen (für Sprachen dieses Typs).
- **Wenn die Vorhersage hält:** jede verträgliche Kombination auf dem Holdout wiederholen; gewertet
  wird nur, was dort ebenfalls verträglich ist. Bei 330 Versuchen ist ein Zufallstreffer auf der
  Exploration möglich.

## Ergebnis H-161 (2026-12-03; `src/test_zones_all.py`, `results/h161.json`) – Vorhersage hält
- 4 der 55 Dreiteilungen sind auf der Exploration verträglich, 51 nicht.

  | Schnitte nach Slot | Zuordnung (P, K, S) | Exploration | Holdout |
  |---|---|---|---|
  | 4 und 7 | Anlaut, Kern, Auslaut | verträglich | verträglich, gleiche Zuordnung |
  | 4 und 8 | Anlaut, Kern, Auslaut | verträglich | verträglich, gleiche Zuordnung |
  | 3 und 7 | Kern, Anlaut, Auslaut | verträglich | verträglich nur unter anderer Zuordnung |
  | 3 und 8 | Kern, Anlaut, Auslaut | verträglich | verträglich nur unter anderer Zuordnung |

- **Gewertet** werden nach der Regel nur 4|7 und 4|8 (gleiche Zuordnung auf dem Holdout). Für 3|7 und
  3|8 hat das Skript auf dem Holdout nur die beste Zuordnung festgehalten; ob die ursprüngliche dort
  besteht, ist nicht belegt.
- **Die verträgliche Einteilung in der natürlichen Lesart:**
  - Anlaut = Slots 1–4: `[qsd][oy][lr][kptf]` (z. B. `qok`, `ot`, `d`, `ol`)
  - Kern = Slots 5–7 bzw. 5–8: `[ch/sh][ckh…][e/ee/eee]` (z. B. `che`, `ee`, `ckh`)
  - Auslaut = Slots 8–12 bzw. 9–12: `[sd][oa][i/ii/iii][dlrmn]y` (z. B. `dy`, `aiin`, `ol`, `y`)
- Profil bei 4|7: H(P) 4,07, H(K) 2,82, H(S) 4,02, I(P;K) 0,51, I(K;S) 0,62, I(P;S) 0,42,
  I(S; nächstes P) 0,22 – alle in der Sprachen-Hülle.
- **Einordnung:**
  - Der Ausschluss aus H-160 hing an der Zonenwahl von H-120 und gilt nicht allgemein. „Ein Wort =
    eine Silbe in Slot-Reihenfolge“ ist **nicht** ausgeschlossen.
  - Das ist Verträglichkeit, kein Beleg: Die Hülle über 11 Sprachen ist weit (sie reicht durch
    Hawaiianisch bis 0), und 330 Kombinationen wurden probiert. Für die Verträglichkeit spricht, dass
    die zwei gewerteten Teilungen benachbart sind und auf dem Holdout halten.
  - Ungewöhnlich für einen „Auslaut“: Zone S hat H = 4,0 bit und enthält die Vokalzeichen `o`, `a`,
    `i`. Unter den Sprachen erreichen das nur die deutschen Texte (gmh 4,32, bar_early 4,08).

## H-162: Slot-Silbenschrift mit den verträglichen Zonen (4|7 und 4|8) – registriert vor der Berechnung
- **Verfahren:** `synth.slot_syllabary` wie H-120, aber mit den Zonen der Teilungen 4|7 und 4|8.
  Sonst unverändert (T1, 100 T2 je Klartext, 11 Klartexte, fünf Kennzahlen, σ wie H-091).
- **Vorhersage P1:** Mindestens eine T1-Instanz liegt auf allen 5 Kennzahlen innerhalb von 3σ.
- **Vorhersage P2:** Mindestens eine T1-Instanz hat B_in ≥ 0,144.
- **Vorhersage P3 (Vergleich mit H-120):** Der Median von max|z| über die 11 T1-Instanzen ist für
  mindestens eine der beiden Teilungen kleiner als bei H-120 (dort 29,3).
- **Falsifikation:** je Vorhersage getrennt.
- **Wenn P1 oder P2 hält:** Holdout-Prüfung wie in H-120.

## Ergebnis H-162 (2026-12-03; `src/test_slot.py --cut=4,7` / `--cut=4,8`, `results/h162_*`)
- **P1 falsifiziert:** keine T1-Instanz trifft alle fünf (bestes 19,5σ bei 4|7, 23,0σ bei 4|8).
- **P2 hält**, auch gegen den Holdout: san_verse B_in 0,178 (4|7; Holdout 0,176, z −0,8) und 0,154
  (4|8); ita 0,153 (4|8; Holdout 0,146, z −2,1). Wie bei H-120 erreichen Zufallstabellen dasselbe
  (30–52 % bei ita, ita_north, san_verse).
- **P3 falsifiziert:** Der Median von max|z| ist 32,6 (4|7) und 33,1 (4|8), schlechter als bei H-120
  (29,3).
- **Woran es liegt:** Mit den verträglichen Zonen wird h2 zu niedrig (1,55–1,96 gegen 2,10) und der
  Reihenfolge-Gewinn zu groß (1,58–1,81 gegen 1,52). Die Wörter werden zu lang (Ø 5,1–6,2).
- **Lesart:** Die Zonen, die sich in Voynich wie Silbenteile verhalten, ergeben als Schreibregel für
  die getesteten Sprachen **keinen** besseren Voynich-Nachbau. Verträglichkeit des Profils (H-161)
  und Nachbaubarkeit (H-162) fallen auseinander. Die Rangzuordnung nach Häufigkeit ist offenbar zu
  grob: Sie legt häufige Silbenteile auf häufige Zeichenfolgen, ohne deren Kombinationsregeln zu
  treffen.

## Ergebnisse Iteration 11, H-150 (2026-12-03; `src/test_form.py ita_verse`, `results/h150.json`)

**Korpus `ita_verse`:** neun Florentiner Cantari in Ottaverime, 14. Jh. (Levi, *Fiore di leggende*,
1914; it.wikisource), 36.549 Wörter, 5.768 Verse, 14 Abschnitte. Abweichungen: normalisierte
Editionsschreibung; erzählende Cantari statt Lauden; Abschnitte sehr lang (320–568 Zeilen).

| Fassung | B_in | R | Zeile darüber: Effekt | z | identische Wörter zur Zeile darüber |
|---|---:|---:|---:|---:|---:|
| Klartext | 0,080 | 0,02 | −0,012 | −7,1 | 5,1 % |
| Slot-Silbenschrift T1 | 0,138 | 0,00 | −0,007 | −7,9 | 11,6 % |
| Voynich | 0,173 | 0,063 | −0,022 (Holdout) | −4,8 | 6,6 % |

- **H-150 ist knapp falsifiziert:** R und Zeile-darüber-Effekt erfüllen die Bedingungen, B_in liegt mit
  0,138 unter der Schwelle 0,144.
- Das ist der zweite Grenzfall nach H-130 (0,142). Zusammen zeigen sie: Verse in vokalreichen Sprachen
  kommen in der Silbenschrift auf B_in 0,14, also etwa 80 % des Voynich-Werts, und alle anderen
  nicht eingebauten Befunde stimmen qualitativ.
- **Vorbehalte:**
  - Der Zeile-darüber-Effekt ist ein Drittel bis halb so groß wie bei Voynich.
  - Das Nullmodell mischt Zeilen innerhalb ganzer Cantari (320+ Zeilen). Erzählerische Nähe (Namen,
    Schauplätze) erzeugt dabei von selbst Ähnlichkeit benachbarter Zeilen. Bei Voynich sind die
    Absätze kurz, das Nullmodell dort also strenger.
  - Fünf Kennzahlen auf Pseudo-Zeilen: max|z| 36,4 (sd_len), wie bei H-120.

---

# Iteration 12 (registriert 2026-12-03, vor jeder Berechnung)

## H-170: Voynich-Wörter häufen sich im Text wie Silben, nicht wie Wörter
- **Anlass:** Die Lesart „ein Voynich-Wort = eine Silbe“ (H-120, H-161) lässt sich an einer Größe
  prüfen, die von keiner Zuordnung abhängt: der **Ballung** von Typen im Textverlauf. Inhaltswörter
  ballen sich dort, wo ihr Thema behandelt wird. Silben verteilen sich gleichmäßiger, weil sie in
  vielen Wörtern vorkommen. Jede umkehrbare Zuordnung Silbe → Chiffrewort erhält diese Verteilung.
- **Kennzahl (nach Montemurro & Zanette):**
  - Der Text aus N Tokens wird in 30 gleich große, aufeinanderfolgende Blöcke geteilt.
  - Für jeden Typ w mit Häufigkeit ≥ 10: H(w) = Entropie seiner Verteilung über die Blöcke.
  - ΔI = Σ_w p(w) · [H_gemischt(w) − H(w)], wobei H_gemischt der Mittelwert über 10 zufällige
    Permutationen aller Tokens ist. p(w) ist der Anteil des Typs an allen gewerteten Tokens.
  - ΔI ist in bit je Token und 0 für einen thematisch strukturlosen Text.
- **Texte:**
  - Voynich: Explorationsteil, EVA, Komma als Wortgrenze, Seiten in Folio-Reihenfolge, N = 28.566.
  - Sprachen als **Wörter** und als **Silben** (`synth._syllable_parts`, Silbe als Typ), je die
    ersten N Einheiten. Texte mit Vokalschrift und genug Umfang: lat, ita, pro, gmh, ces_old,
    bar_early, san_verse, ita_verse (Wörter); für Silben zusätzlich lat_verse, haw, lat_ger_mac,
    ita_north, ger_form, sofern sie N Silben erreichen.
- **σ:** Jackknife über die 30 Blöcke (jeweils einen Block weglassen) für den Voynich-Wert.
- **Vorhersage:** Voynichs ΔI liegt in der Silben-Hülle [min − 3σ, max + 3σ].
- **Falsifikation:** Voynich liegt außerhalb der Silben-Hülle. Liegt es zugleich in der Wort-Hülle,
  dann verhalten sich Voynich-Wörter in ihrer Verteilung wie Wörter, und die Silbenlesart ist auf
  einer nicht eingebauten Größe ausgeschlossen.
- **Wenn die Vorhersage hält:** Wiederholung auf dem Holdout ist hier nicht sinnvoll, weil der Holdout
  aus verstreuten Blättern besteht und keinen Textverlauf hat. Stattdessen wird die Robustheit über
  15 und 60 Blöcke berichtet; gewertet wird nur ein Ergebnis, das bei allen drei Blockzahlen gleich
  ausfällt. Dasselbe gilt für eine Falsifikation.
- **Vorbehalte vorab:**
  - Voynich ist eine Sammlung mehrerer Abschnitte (Kräuter, Sterne, Bäder, Rezepte) und zwei
    „Sprachen“ (Currier A/B). Das erhöht ΔI gegenüber einem einheitlichen Werk. Deshalb wird
    zusätzlich **innerhalb** des größten einheitlichen Abschnitts gerechnet (10 Blöcke, Vergleichstexte
    auf dieselbe Länge gekürzt); dieser Teil ist nur berichtet.
  - Die Seitenreihenfolge ist durch Fehlbindung gestört (H-001). Das senkt ΔI eher, als es zu heben.

## Ergebnis H-170 (2026-12-03; `src/test_burst.py`, `results/h170.json`) – nicht entscheidbar
| Blöcke | Voynich ΔI | Wort-Hülle | Silben-Hülle | in Silben-Hülle (± 3σ) | in Wort-Hülle |
|---:|---:|---:|---:|---|---|
| 30 | 0,419 | 0,181–0,456 | 0,044–0,334 | nein (knapp: Grenze 0,416) | ja |
| 15 | 0,375 | 0,140–0,442 | 0,033–0,297 | ja | ja |
| 60 | 0,419 | 0,201–0,458 | 0,048–0,352 | ja | ja |

(σ aus dem Jackknife: 0,027.)

- Nach der registrierten Regel zählt nur, was bei allen drei Blockzahlen gleich ausfällt. Das ist hier
  **weder** für das Bestehen **noch** für die Falsifikation der Fall. H-170 bleibt unentschieden.
- Beschreibend: Voynichs Ballung liegt über **jedem** Silbenwert und im oberen Bereich der Wortwerte.
  Die Hüllen überlappen aber stark (deutsche Silben 0,32–0,33, weil dort Silbe und Wort oft
  zusammenfallen), und die Toleranz von 3σ schließt die Lücke.
- Innerhalb des Abschnitts Rezepte/Currier B (9.416 Wörter, 10 Blöcke): Voynich 0,224, Wörter
  0,06–0,32, Silben 0,02–0,30. Kein Unterschied.
- **Folge:** Diese Kennzahl trennt Silben- und Wortlesart mit den vorhandenen Texten nicht. Der
  Anteil des Sammelcharakters der Handschrift an ΔI ist nicht abtrennbar.

---

# Iteration 13 (registriert 2026-12-03, vor Beschaffung der Korpora und vor jeder Berechnung)

## H-180: Eine einsilbige Tonsprache in Lautschrift ist nicht über h2 ausgeschlossen und zeigt hohe Starrheit und hohen Reihenfolge-Gewinn
- **Anlass:** Die Voraussetzung von Iteration 7 nennt als Weg 1 einen Klartext, der schon in seinen
  eigenen Einheiten ein niedriges h2 hat. In einsilbigen Sprachen mit Lautschrift ist **jedes
  geschriebene Wort eine Silbe** mit fester innerer Ordnung (Anlaut · Kern · Auslaut · Ton). Das ist
  die Silbenlesart ohne jede Chiffre (bekannt als Vorschlag von J. Stolfi). h2, Starrheit und
  Reihenfolge-Gewinn sind unter Umbenennung invariant und lassen sich deshalb direkt am Klartext
  messen. Wie Hawaiianisch und Sanskrit ist das ein Vergleich des Mechanismus, keine
  Herkunftsbehauptung.
- **Korpora:**
  - `vie_verse`: Nguyễn Du, *Truyện Kiều* (Vietnamesisch in Lateinschrift, ein Vers je Zeile), von
    vi.wikisource;
  - `cmn_pinyin`: ein klassischer chinesischer Prosatext (zh.wikisource), mit `pypinyin` in Pinyin mit
    Tonziffer umgeschrieben, ein Wort je Schriftzeichen. Mindestens 10.000 Silben je Text.
- **Einheiten (zwei Varianten je Text, beide werden gewertet):**
  - (a) Buchstaben, wie sie stehen (Vietnamesisch: vorgefertigte Zeichen, NFC; Pinyin: Buchstaben
    plus Tonziffer);
  - (b) zerlegt: Grundbuchstabe, Vokalzeichen und Tonzeichen als eigene Einheiten in dieser
    Reihenfolge (Vietnamesisch: NFD; Pinyin: wie (a), dort fällt (b) mit (a) zusammen).
- **Vorhersage P1 (h2):** Mindestens eine Text-Variante ist nach der Regel von H-010 **nicht**
  ausgeschlossen, d. h. Voynich liegt nicht in allen 6 Varianten mehr als 3σ unter ihrem h2
  (gleiche Wortzahl, wie H-090).
- **Vorhersage P2 (Starrheit):** Mindestens eine Text-Variante hat Starrheit ≥ 0,15 (bisheriger
  Höchstwert natürlicher Texte: 0,14).
- **Vorhersage P3 (Reihenfolge):** Mindestens eine Text-Variante hat einen Reihenfolge-Gewinn
  ≥ 1,2 bit (Voynich 1,52; bisheriger Höchstwert 0,96).
- **Falsifikation:** je Vorhersage getrennt.
- **Wenn P1 hält:** Wiederholung gegen den Voynich-Holdout wie in H-090.
- **Berichtet wird zusätzlich:** sd_len, Ø Länge, B_in; für `vie_verse` R und Zeile-darüber-Effekt auf
  den echten Verszeilen; die fünf Kennzahlen gegen den Voynich-Punkt.

## Ergebnisse Iteration 13, H-180 (2026-12-03; `src/test_mono.py`, `results/h180.json`)

**Korpora:** `vie_verse` (Truyện Kiều, 22.778 Silbenwörter, 3.254 Verse; Blöcke zu 30 Zeilen als
Seiten) und `cmn_pinyin` (Sanguo yanyi Kap. 1–6 in Pinyin mit Tonziffer, 23.725 Silbenwörter;
moderne Mandarin-Lesungen). Beide nur als Vergleich des Mechanismus.

| Text / Einheiten | h1 | h2 | Reihenfolge-Gewinn | Starrheit | sd_len | Ø Länge | B_in |
|---|---:|---:|---:|---:|---:|---:|---:|
| Vietnamesisch, Buchstaben (NFC) | 4,75 | 3,03 | 1,24 | 0,13 | 0,93 | 3,41 | 0,013 |
| Vietnamesisch, zerlegt (NFD) | 4,37 | 2,70 | 1,42 | 0,14 | 1,33 | 4,64 | 0,006 |
| Mandarin, Pinyin + Tonziffer | 4,22 | **2,17** | **1,72** | **0,31** | 0,90 | 4,09 | 0,003 |
| Voynich (EVA) | 3,87 | 2,10 | 1,52 | 0,19 | 1,79 | 5,02 | 0,173 |

- **P1 hält, auch gegen den Holdout:** Pinyin ist nach der h2-Regel **nicht** ausgeschlossen. Sein h2
  liegt sogar unter einigen Voynich-Varianten (Exploration −19,6σ, Holdout −11,2σ im Sinn der Regel;
  negativ heißt: Voynich liegt nicht darunter). Vietnamesisch ist ausgeschlossen (8,0σ zerlegt,
  22,3σ in Buchstaben).
- **P2 hält:** Pinyin hat Starrheit 0,31, mehr als Voynich. Vietnamesisch bleibt mit 0,13–0,14 knapp
  unter der Schwelle.
- **P3 hält:** Reihenfolge-Gewinn 1,72 (Pinyin), 1,42 (Vietnamesisch zerlegt), 1,24 (Buchstaben).
  Alle drei liegen über jedem bisherigen natürlichen Text (höchstens 0,96).
- **Damit ist Weg 1 belegt:** Eine einsilbige Sprache in Lautschrift erreicht Voynichs h2 und seinen
  Reihenfolge-Gewinn **ohne Chiffre**. Die Aussage „keine natürliche Sprache in Buchstabenschrift hat
  h2 ≈ 2,1“ (H-010) gilt für diesen Sprachtyp nicht.
- **Was fehlt, und zwar vollständig:**
  - **Wortgrenzen-Abhängigkeit:** B_in 0,003–0,013 gegen 0,17 (−17σ). Zwischen aufeinanderfolgenden
    Silbenwörtern einer einsilbigen Sprache gibt es keine Lautabhängigkeit, die die Schrift zeigt.
  - **Wortlängen:** sd_len 0,90–1,33 gegen 1,79; die Silbenwörter sind viel zu einheitlich.
  - **Verszeilen (Vietnamesisch):** kein Zeile-darüber-Effekt (z −1,1 / −1,6); R nicht bestimmbar,
    weil B_in ≤ 0.
- **Lesart (nicht registriert):** Die beiden Bausteine von Voynich kommen in natürlichen Texten
  getrennt vor.
  - Strenge Reihenfolge im Wort und niedriges h2: einsilbige Sprache in Lautschrift.
  - Abhängigkeit zwischen Wortende und nächstem Wortanfang: mehrsilbige Sprache mit vokalischen
    Auslauten oder Sandhi.
  - Beides zugleich hat bisher nur die Konstruktion aus H-120/H-162 (Silben einer **mehrsilbigen**
    Sprache als getrennte Wörter): Dort stammen die Wortgrenzen-Abhängigkeiten aus dem Wortinneren
    des Klartexts. Das Kriterium auf allen fünf Kennzahlen besteht aber auch sie nicht.

---

# Iteration 14 (registriert 2026-12-03, vor jeder Berechnung)

## H-190: Die tragenden Voynich-Kennzahlen hängen nicht an der Transliteration ZL
- **Anlass:** Alle Tests liefen auf ZL (Bericht 5.4). Geprüft wird, ob die Befunde, auf denen die
  Iterationen 3–13 aufbauen, in zwei unabhängigen Transliterationen bestehen.
- **Texte:** Takahashi (IT) und Glen Claston (GC, v101 nach EVA umgerechnet), aus
  `data/lines.parquet`, nur Absatztext, ohne Holdout-Blätter; zum Vergleich ZL aus derselben Quelle
  und mit derselben Aufbereitung. Einheiten: EVA-Zeichen. Wörter mit nicht umrechenbaren oder
  unlesbaren Zeichen bleiben im Text, die Zeichen werden als `?` gezählt.
- **Vorhersage (alle Bedingungen in beiden Transliterationen):**
  - h2 ≤ 2,40 (unter jedem mehrsilbigen natürlichen Text: Minimum 2,44);
  - Reihenfolge-Gewinn ≥ 1,30 bit;
  - Starrheit ≥ 0,15;
  - B_in ≥ 0,10 und R ≤ 0,30.
- **Falsifikation:** eine Bedingung in einer der beiden Transliterationen verfehlt.
- **Berichtet wird zusätzlich:** sd_len, Ø Länge, Wortzahl; die Abweichung von ZL je Kennzahl.

## Ergebnis H-190 (2026-12-03; `src/test_translit.py`, `results/h190.json`) – Vorhersage hält
| Transliteration | Wörter | h2 | Reihenfolge-Gewinn | Starrheit | sd_len | Ø Länge | B_in | R |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ZL (Referenz) | 28.734 | 2,108 | 1,521 | 0,186 | 1,80 | 5,02 | 0,174 | 0,067 |
| IT (Takahashi) | 28.229 | 2,107 | 1,525 | 0,186 | 1,71 | 5,10 | 0,159 | 0,047 |
| GC (Claston) | 30.059 | 2,117 | 1,483 | 0,187 | 1,82 | 4,79 | 0,207 | 0,045 |

- Alle Bedingungen sind in beiden Transliterationen erfüllt. h2, Reihenfolge-Gewinn und Starrheit
  weichen um höchstens 0,04 bit bzw. 0,001 von ZL ab.
- **Empfindlich ist B_in:** 0,159 (IT) bis 0,207 (GC). Die Transkribenten setzen Wortgrenzen
  verschieden, und B_in hängt daran. Diese Spanne ist größer als das Bootstrap-σ von 0,0097.
- **Folge für frühere Grenzfälle:** Die Schwelle 0,144 stammt aus ZL. Die „knapp falsifizierten“
  Vorhersagen H-130 P2 (0,142) und H-150 (0,138) lägen gegen IT innerhalb von 3σ. Sie bleiben nach
  der registrierten Regel falsifiziert, sind aber von der Wahl der Transliteration nicht zu trennen.
  Für B_in ist die Transliterations-Unsicherheit die größere Fehlerquelle als die Stichprobe.

---

# Iteration 15 (registriert 2026-12-03, vor jeder Berechnung)

## H-200: Silben einer mehrsilbigen Sprache als getrennte Wörter, in ihren eigenen Buchstaben
- **Anlass:** H-180 zeigt: strenge Ordnung im Wort und niedriges h2 entstehen, wenn jede Silbe ein
  geschriebenes Wort ist. H-120 zeigt: Die Wortgrenzen-Abhängigkeit entsteht, wenn diese Silben aus
  mehrsilbigen Wörtern stammen. H-120 übernahm aber Voynichs Zeichenfolgen. Hier wird dasselbe
  **ohne jede Voynich-Zutat** geprüft: Der Klartext wird nur an den Silbengrenzen getrennt, die
  Buchstaben bleiben. Alle Kennzahlen sind unter Umbenennung invariant; es gibt keine Tabelle und
  keinen freien Parameter außer der Silbenregel.
- **Verfahren:** Jede Silbe (`synth._syllable_parts`) wird ein Wort aus ihren Buchstaben.
  Pseudo-Zeilen wie bisher; die ersten 28.566 Silbenwörter.
- **Klartexte:** lat, ita, pro, gmh, ces_old, lat_verse, haw, lat_ger_mac, ita_north, bar_early,
  san_verse, ita_verse, ger_form.
- **Vorhersage:** Mindestens ein Text erfüllt zugleich
  - h2 nicht ausgeschlossen nach der Regel von H-010 (Voynich nicht in allen 6 Varianten mehr als
    3σ darunter),
  - Reihenfolge-Gewinn ≥ 1,2 bit,
  - B_in ≥ 0,144.
- **Falsifikation:** kein Text erfüllt alle drei.
- **Wenn die Vorhersage hält:** h2-Regel und B_in-Schwelle gegen den Holdout.
- **Berichtet wird zusätzlich:** Starrheit, sd_len, Ø Länge, die fünf z-Werte gegen den Voynich-Punkt.

## Ergebnis H-200 (2026-12-03; `src/test_sylwords.py`, `results/h200.json`) – falsifiziert
| Text (Silben als Wörter) | h2 | Abstand h2-Regel | Reihenfolge-Gewinn | Starrheit | sd_len | Ø Länge | B_in |
|---|---:|---:|---:|---:|---:|---:|---:|
| ita_north | 2,71 | 8,8σ | 0,52 | 0,14 | 0,72 | 2,23 | 0,445 |
| ita | 2,72 | 9,5σ | 0,55 | 0,15 | 0,70 | 2,32 | 0,398 |
| ita_verse | 2,82 | 14,9σ | 0,52 | 0,13 | 0,72 | 2,41 | 0,414 |
| san_verse | 2,98 | 22,8σ | 0,68 | 0,14 | 0,77 | 2,55 | 0,684 |
| lat | 2,97 | 22,4σ | 0,42 | 0,10 | 0,72 | 2,52 | 0,367 |
| gmh | 3,01 | 24,5σ | 0,66 | 0,10 | 0,94 | 3,16 | 0,301 |
| haw | 2,07 | nicht ausgeschlossen | 0,61 | 0,24 | 0,66 | 1,98 | 0,069 |
| Voynich | 2,10 | | 1,52 | 0,19 | 1,79 | 5,02 | 0,173 |

(Übrige Texte: h2 2,92–3,14, Reihenfolge-Gewinn 0,48–0,70, B_in 0,18–0,39.)

- **Kein Text erfüllt alle drei Bedingungen.** Die Holdout-Prüfung entfällt.
- Silbenwörter europäischer Sprachen in ihren eigenen Buchstaben haben:
  - eine **sehr starke** Wortgrenzen-Abhängigkeit (0,18–0,68, meist über Voynich);
  - aber **keine** strenge Ordnung im Wort (Reihenfolge-Gewinn 0,4–0,7 gegen 1,52) und ein zu hohes h2;
  - viel zu kurze Wörter (Ø 2,0–3,3 Zeichen gegen 5,0).
- Hawaiianisch ist das Gegenstück: h2 passt (2,07), die Wortgrenzen-Abhängigkeit fehlt (0,07).
- **Folge für H-120/H-162:** Dass die Slot-Silbenschrift h2 und Reihenfolge-Gewinn traf, lag an den
  übernommenen Voynich-Zeichenfolgen und nicht an der Silbenstruktur der Klartexte. Der Vorbehalt von
  dort ist damit bestätigt. Unabhängig bleibt nur, dass der Bauplan die Wortgrenzen-Abhängigkeit
  liefert.

## Gesamtbild nach Iteration 15 (Deutung, nicht registriert)
- Voynich verbindet zwei Eigenschaften, die in natürlichen Texten **getrennt** auftreten:

  | Eigenschaft | Voynich | einsilbige Sprache in Lautschrift (Pinyin) | Silben mehrsilbiger Sprachen | mehrsilbige Wörter |
  |---|---:|---:|---:|---:|
  | Reihenfolge-Gewinn im Wort | 1,52 | 1,72 | 0,4–0,7 | 0,4–1,0 |
  | h2 | 2,10 | 2,17 | 2,7–3,1 | 2,4–3,6 |
  | Wortgrenzen-Abhängigkeit B_in | 0,17 | 0,00 | 0,2–0,7 | 0,03–0,70 |
  | Wortlänge (Ø / Streuung) | 5,0 / 1,8 | 4,1 / 0,9 | 2,0–3,3 / 0,7–1,0 | 3,1–7,2 / 1,3–3,7 |

- Die strenge Ordnung im Wort hat unter den natürlichen Texten nur die Tonsprache in Lautschrift. Ihr
  fehlen die Abhängigkeit über die Wortgrenze und die Streuung der Wortlängen.
- Die Abhängigkeit über die Wortgrenze haben mehrsilbige Sprachen (stark bei vokalischen Auslauten und
  Sandhi). Ihnen fehlt die Ordnung im Wort.
- Offen ist deshalb weiterhin, **welches** System beides verbindet. Getestet und gescheitert sind:
  Rangzuordnung von Silbenteilen auf Voynich-Zonen (H-120, H-162), Silbenwörter in eigenen Buchstaben
  (H-200), vergröberte Lautschrift (H-110), lautgetreue Ränder mit Tabelle im Inneren (H-100).
- Nicht getestet: eine Lautschrift, die **mehrsilbige** Wörter in fester Zeichenordnung je Wort
  schreibt (z. B. erst alle Konsonantenzeichen, dann Vokalzeichen, dann Endzeichen), sowie
  bedeutungslose Verfahren mit Slot-Tabelle **und** zeilenweisem Zustand.

---

# Iteration 16 (registriert 2026-12-03, vor jeder Berechnung)

Geprüft werden die drei Kandidaten aus dem Gesamtbild nach Iteration 15. Gemeinsames Kriterium
(„Dreifachbedingung“), wo nichts anderes steht: h2 nach der Regel von H-010 nicht ausgeschlossen,
Reihenfolge-Gewinn ≥ 1,2 bit und B_in ≥ 0,144, gemessen wie in H-200 auf den ersten 28.566 Wörtern.

## H-210: Geordnete Lautschrift für mehrsilbige Wörter
- **Verfahren:** Die Buchstaben jedes Klartext-Worts werden nach einer festen Regel umgestellt; es
  gibt keine Tabelle und keine Voynich-Zutat.
  - `cv`: erst alle Konsonanten in ihrer Reihenfolge, dann alle Vokale in ihrer Reihenfolge;
  - `rand_cv`: erster und letzter Buchstabe bleiben, im Inneren erst Konsonanten, dann Vokale;
  - `rand_sort`: erster und letzter Buchstabe bleiben, das Innere wird nach einer festen
    Buchstabenfolge sortiert (Häufigkeitsrang im Text).
- **Klartexte:** die 13 Texte aus H-200.
- **Vorhersage:** Mindestens eine Kombination aus Text und Regel erfüllt die Dreifachbedingung.
- **Falsifikation:** keine der 39 Kombinationen.
- **Wenn die Vorhersage hält:** h2-Regel und B_in-Schwelle gegen den Holdout.

## H-211: Bedeutungsloses Kettenverfahren mit Zeilenzustand
- **Verfahren** (`synth.chain_lines`): Wörter entstehen durch Abwandeln vorhandener Wörter.
  - Das erste Wort einer Zeile ist eine Abwandlung des ersten Worts der Zeile darüber (am
    Seitenanfang: ein zufälliges Startwort).
  - Jedes weitere Wort ist mit Wahrscheinlichkeit q eine Abwandlung des **vorigen Worts derselben
    Zeile**, sonst eine Abwandlung eines zufälligen Worts der Zeile darüber (am Seitenanfang: eines
    Startworts).
  - Abwandlung: `synth.mutate` mit Rate μ auf Glyphen-Einheiten. Startwörter: Voynich-Wortformen des
    Explorationsteils, nach Häufigkeit gezogen. Zeilenlängen wie Voynich, Seiten zu 30 Zeilen.
- **Raster:** q ∈ {0,25; 0,5; 0,75} × μ ∈ {0,5; 1,0}, je 3 Seeds.
- **Vorhersage:** Mindestens ein Rasterpunkt erfüllt in allen 3 Seeds zugleich B_in ≥ 0,144,
  R ≤ 0,30 und einen Zeile-darüber-Effekt mit z ≤ −3.
- **Falsifikation:** kein Rasterpunkt.
- **Berichtet wird zusätzlich:** die fünf Kennzahlen; die Ähnlichkeit direkt benachbarter Wörter
  gegen ein Nullmodell, das Wörter gleicher Länge innerhalb der Seite mischt (bei Voynich ist dieser
  Effekt nach R-2 nicht belegt; ein Kettenverfahren müsste ihn erzeugen und wäre daran prüfbar).
- **Hinweis:** Startwörter stammen aus Voynich. h2, Starrheit und Wortlängen sind deshalb nicht
  aussagekräftig; gewertet werden nur die drei Größen der Vorhersage.

## H-212: Tonsprache in Lautschrift mit geschriebenem Ton-Sandhi
- **Verfahren:** `cmn_pinyin` neu erzeugt mit geschriebenem Ton-Sandhi (`pypinyin`,
  `tone_sandhi=True`), in zwei Schreibweisen: Tonziffer am Silbenende und Tonziffer am Silbenanfang.
- **Vorhersage:** Mindestens eine Schreibweise erfüllt die Dreifachbedingung.
- **Falsifikation:** keine.
- **Erwartung vorab:** B_in misst nur letztes Zeichen → erstes Zeichen des nächsten Worts. Ton-Sandhi
  koppelt Ton an Ton. Eine Wirkung ist deshalb nur zu erwarten, wenn der Ton am Wortrand steht und der
  Nachbarton am gegenüberliegenden Rand; das ist bei keiner der beiden Schreibweisen der Fall. Die
  Vorhersage ist voraussichtlich falsch.

## Ergebnisse Iteration 16 (2026-12-03; `src/test_iter16.py`, `results/h210.json`, `h211.json`, `h212.json`)

### H-210 – falsifiziert (keine der 39 Kombinationen)
| Regel | h2 | Reihenfolge-Gewinn | B_in |
|---|---:|---:|---:|
| `cv` (Konsonanten, dann Vokale) | 2,60–3,55 | 0,52–1,01 | 0,01–0,10 |
| `rand_cv` (Ränder fest) | 2,73–3,87 | 0,36–0,70 | 0,03–0,57 |
| `rand_sort` (Ränder fest, Inneres sortiert) | 2,72–3,81 | 0,40–0,84 | 0,03–0,57 |
| Voynich | 2,10 | 1,52 | 0,17 |

- Umstellen der Buchstaben senkt h2 nicht auf Voynich-Niveau; bei festen Rändern steigt es sogar.
  Der Reihenfolge-Gewinn erreicht höchstens 1,01 (Deutsch, `cv`).
- `cv` zerstört die Wortgrenzen-Abhängigkeit (≤ 0,10), feste Ränder erhalten sie (Sanskrit 0,57,
  Venezianisch 0,14).
- **Folge:** Voynichs Ordnung im Wort ist keine bloße Sortierung eines sprachüblichen
  Buchstabenvorrats. Sie verlangt, dass **die Zeichen selbst an Positionen gebunden sind** (wie
  Anlaut-, Kern- und Tonzeichen im Pinyin), nicht dass beliebige Zeichen sortiert werden.

### H-211 – falsifiziert (kein Rasterpunkt)
- B_in liegt in allen 18 Läufen bei −0,003 bis 0,008. R ist deshalb nicht bestimmbar.
- Der Zeile-darüber-Effekt ist dagegen zehnmal zu stark (−0,15 bis −0,26 gegen −0,022), ebenso die
  Ähnlichkeit direkter Nachbarn (−0,08 bis −0,21; Voynich im Explorationsteil −0,005, z = −3,6).
- **Warum B_in fehlt:** Das Nullmodell mischt die Wortanfänge **innerhalb der Zeile**. Ein
  Kettenverfahren macht alle Wörter einer Zeile einander ähnlich; diese Zeilen-Gleichförmigkeit
  bleibt beim Mischen erhalten und zählt nicht.
- **Folge:** Voynichs Wortgrenzen-Abhängigkeit ist keine Zeilen-Gleichförmigkeit, sondern hängt an
  der **Abfolge** der Wörter. Einfaches Abwandeln des Vorgängerworts oder der Zeile darüber erzeugt sie
  nicht und erzeugt zugleich viel zu ähnliche Nachbarn. Das gilt für dieses einfache Verfahren, nicht
  für Timms Originalmethode.

### H-212 – falsifiziert, wie erwartet
- Tonziffer am Ende: h2 2,17, Reihenfolge-Gewinn 1,72, B_in 0,003. Tonziffer am Anfang: 2,14 / 1,75 /
  0,003. Geschriebenes Ton-Sandhi erzeugt keine Abhängigkeit zwischen letztem und erstem Zeichen.

### Stand nach Iteration 16
- Alle drei Kandidaten aus dem Gesamtbild sind in ihrer einfachen Form gescheitert.
- Eingegrenzt ist damit, was ein erklärendes System leisten muss:
  1. Zeichen, die an Positionen im Wort gebunden sind (nicht sortierte Buchstaben);
  2. eine Abhängigkeit vom Wortende zum nächsten Wortanfang, die an der Wortfolge hängt (nicht an
     gleichförmigen Zeilen) und am Zeilenende abbricht;
  3. Wortlängen, die breiter streuen als bei Silbenwörtern;
  4. Nachbarwörter, die einander kaum ähnlicher sind als zufällig.
- Kein getestetes System, ob sprachlich oder bedeutungslos, erfüllt 1 und 2 zugleich.

---

# Iteration 17 (registriert 2026-12-03, vor Beschaffung des Timm-Texts und vor jeder Berechnung)

## H-220: Der von Timm & Schinner veröffentlichte Beispieltext zeigt Voynichs Zeilen-Signaturen
- **Anlass:** H-050 und H-211 prüften nur eigene Vereinfachungen. Die Autoren haben einen fertig
  erzeugten Text ihres Verfahrens veröffentlicht (`executable/generate/generated_text.txt` im
  Repository `TorstenTimm/SelfCitationTextgenerator`). Er wird als Daten geprüft, ohne fremden Code
  auszuführen.
- **Aufbereitung:** Zeilen wie in der Datei; Seiten wie in der Datei, sonst Blöcke zu 30 Zeilen.
  Einheiten: EVA-Zeichen. Voynich zum Vergleich auf dieselbe Wortzahl N gekürzt.
- **Vorhersage** (wie sie die Selbstzitat-Hypothese verlangt): zugleich
  - B_in ≥ B_Voynich(N) − 3σ (σ aus dem Seiten-Bootstrap bei N),
  - R ≤ 0,30,
  - Zeile-darüber-Effekt mit z ≤ −3 (Metrik wie H-131).
- **Falsifikation:** eine der drei Bedingungen verfehlt.
- **Berichtet wird zusätzlich:** h2, Reihenfolge-Gewinn, Starrheit, Wortlängen; Ähnlichkeit direkter
  Nachbarn gegen das längenerhaltende Seiten-Nullmodell, im Vergleich zu Voynich.
- **Vorbehalt:** Es ist **ein** Beispieltext mit den Parametern der Autoren, etwa 10.000 Wörter. Ein
  Fehlschlag gilt für diesen Text, nicht für jede Parametrisierung.

## H-221: Voynichs Wortgrenzen-Abhängigkeit ist eine Rand-Anpassung, keine Wortwahl
- **Idee:** Eine Abhängigkeit zwischen Wortende und nächstem Wortanfang kann zwei Ursachen haben.
  - **Rand-Anpassung:** Dasselbe Wort bekommt je nach Nachbar ein anderes Endzeichen (wie Sandhi)
    oder Anfangszeichen.
  - **Wortwahl:** Bestimmte Wörter folgen bevorzugt aufeinander (Syntax, Formeln); die Ränder sind
    nur Mitläufer.
  Unterscheiden lässt sich das, indem man den Rest des Worts festhält.
- **Kennzahlen** (mittlere Wortpaare innerhalb der Zeile, wie bei B_in):
  - B_tot = I(letztes Zeichen; erstes Zeichen des Folgeworts), Überschuss über das Zeilen-Nullmodell.
  - B_end = I(letztes Zeichen; erstes Zeichen des Folgeworts | **Stamm**), Stamm = Wort ohne letztes
    Zeichen. Nullmodell: das erste Zeichen des Folgeworts wird unter den Paaren mit gleichem Stamm
    permutiert (200 Permutationen).
  - B_start = I(erstes Zeichen des Folgeworts; letztes Zeichen | **Rest des Folgeworts** ohne erstes
    Zeichen), Nullmodell entsprechend.
  - Anteile a_end = B_end / B_tot und a_start = B_start / B_tot.
- **Eichung (Bedingung für die Aussagekraft):** Für `san_verse` (echtes geschriebenes Sandhi) muss
  a_end ≥ 0,5 sein und über dem Wert von `lat` liegen. Sonst misst die Kennzahl nicht, was sie soll,
  und H-221 gilt als nicht aussagekräftig.
- **Vorhersage:** Für Voynich ist max(a_end, a_start) ≥ 0,5, auf Exploration und Holdout.
- **Falsifikation:** max(a_end, a_start) < 0,5 auf Exploration oder Holdout.
- **Berichtet wird zusätzlich:** dieselben Größen für ita_north, ita_verse, gmh, lat und für den
  Timm-Text.

## Ergebnisse Iteration 17 (2026-12-03; `src/test_iter17.py`, `results/h220.json`, `results/h221.json`)

### H-220 – falsifiziert (für den veröffentlichten Beispieltext)
Timm-Text: 10.832 Wörter, 1.200 Zeilen, Seiten zu 29 Zeilen (Parameter der Autoren, MIT-Lizenz).
Voynich auf dieselbe Wortzahl gekürzt.

| Kennzahl | Timm-Text | Voynich (gleiches N) | Bedingung |
|---|---:|---:|---|
| B_in | **0,011** | 0,132 | ≥ 0,101: **verfehlt** |
| R | nicht bestimmbar (B_in < 0,02) | 0,10 | **verfehlt** |
| Zeile darüber, Effekt (z) | −0,023 (−8,1) | −0,024 (−8,8) | erfüllt |
| Ähnlichkeit direkter Nachbarn (z) | −0,017 (−6,9) | −0,008 (−3,2) | nur berichtet |
| h2 | 2,02 | 2,16 | nur berichtet |
| Reihenfolge-Gewinn | 1,48 | 1,45 | nur berichtet |
| Starrheit | 0,167 | 0,185 | nur berichtet |
| Wortlänge Ø / Streuung | 4,70 / 1,56 | 4,82 / 1,76 | nur berichtet |

- Der Text der Autoren trifft die Ähnlichkeit zur Zeile darüber fast exakt und liegt bei h2,
  Reihenfolge-Gewinn und Starrheit nahe an Voynich. Das Verfahren arbeitet mit Voynichs Glyphenregeln,
  diese Nähe ist also zu erwarten.
- **Ihm fehlt die Wortgrenzen-Abhängigkeit fast vollständig** (0,011 gegen 0,132; die Schwelle liegt
  bei 0,101). Benachbarte Wörter sind dafür doppelt so ähnlich wie bei Voynich.
- Damit bestätigt der Originaltext, was H-211 für die eigene Vereinfachung zeigte: Kopieren und
  Abwandeln erzeugt Ähnlichkeit, aber keine Abhängigkeit zwischen Wortende und nächstem Wortanfang.
- **Vorbehalt:** ein Beispieltext mit einer Parametrisierung. Das Verfahren hat eine Option
  `method.canFollow`, die Folgeregeln zwischen Wörtern steuert; mit anderen Einstellungen könnte B_in
  höher ausfallen. Das ist nicht geprüft.

### H-221 – nicht aussagekräftig (Eichung verfehlt)
| Text | B_tot | B_end | B_start | a_end | a_start |
|---|---:|---:|---:|---:|---:|
| san_verse | 0,702 | 0,187 | 0,065 | 0,27 | 0,09 |
| lat | 0,049 | 0,043 | 0,033 | 0,88 | 0,66 |
| ita_north | 0,170 | 0,103 | 0,111 | 0,61 | 0,66 |
| ita_verse | 0,080 | 0,098 | 0,078 | 1,22 | 0,97 |
| gmh | 0,067 | 0,067 | 0,037 | 0,99 | 0,55 |
| Voynich (Exploration) | 0,173 | 0,059 | 0,033 | 0,34 | 0,19 |

- Die Eichbedingung ist verfehlt: Sanskrit, der Text mit echtem Sandhi, hat a_end = 0,27 und liegt
  **unter** Latein (0,88). Die Kennzahl misst also nicht „Rand-Anpassung“. Nach der registrierten
  Regel wird H-221 nicht gewertet; der Holdout wurde nicht gerechnet.
- Vermutete Ursachen (nicht geprüft): Die Anteile vergleichen zwei verschiedene Nullmodelle (Zeile
  gegen Stammgruppe), deshalb sind Werte über 1 möglich. Und im Sanskrit ändert Sandhi oft mehr als
  das letzte Zeichen, sodass der „Stamm“ nicht gleich bleibt.
- Beschreibend bleibt: Voynich verhält sich in dieser Zerlegung wie Sanskrit (kleiner bedingter
  Anteil) und anders als die vier europäischen Texte. Daraus folgt nichts, solange die Kennzahl
  nicht geeicht ist.

---

# Kurswechsel (2026-12-03): Anatomie vor Kandidaten

Begründung (mit Stephan abgestimmt):
- Das Kriterium „alle fünf Kennzahlen innerhalb von 3σ“ lehnt praktisch alles ab; Voynichs eigene
  Teile (Exploration/Holdout, Currier A/B) bestünden es gegeneinander kaum.
- Die Iterationen 5–17 haben Systeme geraten, statt die gesicherten Auffälligkeiten zu zerlegen.
- Kennzahlen wurden nicht vorab an bekannten Texten geeicht (H-170, H-221).
- Ab hier: (1) erst explorative Zerlegung auf dem Explorationsteil, klar als solche markiert;
  (2) daraus **wenige, konkrete** Hypothesen, die am Holdout bestätigt werden; (3) A und B getrennt
  berichten; (4) Kennzahlen, die zwischen Sprache und Kopierverfahren unterscheiden sollen, zuerst an
  natürlichen Texten und am Timm-Text eichen.

## Explorative Anatomie der Wortgrenzen-Abhängigkeit (kein Test; `src/anatomy_boundary.py`, `src/anatomy_q.py`, `results/anatomy_*.json`)

- **Lage in der Zeile ist keine Störgröße:** B_in bleibt bei 0,18, wenn das Nullmodell die Position in
  der Zeile erhält (gleiche Position, gleiche Seite: 0,182; vom Zeilenende gezählt: 0,182; Zeilen-Null:
  0,174).
- **Streng benachbart:** Abstand 1: 0,174; Abstand 2: −0,002; Abstand 3: −0,003.
- **A und B verschieden stark:** Currier A 0,107, Currier B 0,220. Hand 1: 0,102; Hände 2 und 3: 0,22.
  Das Muster der Zeichenpaare ist ähnlich (Korrelation der log-Verhältnisse 0,75 über 60 Paare).
- **Ein Paar trägt den größten Teil:** `-y` gefolgt von `q-` liefert 0,095 von 0,228 bit (Plug-in, GLYPH_V1),
  die zehn stärksten Paare zusammen 55 %. `q-` wird nach `-l`, `-r`, `-aiin` gemieden.
- **Gleicher Wortrest, andere Form:** Für 69 Wortstämme, die mit und ohne `q` vorkommen (`okedy`/`qokedy`
  usw.), steht die `q`-Form nach `-y` in 62,7 % der Fälle (2.132 von 3.402), sonst in 24,6 % (743 von
  3.025). Bei 39 von 40 Stämmen mit genug Belegen ist die Richtung gleich.
- **Anteil an B_in:** Ohne das Anfangs-`q` sinkt B_in von 0,173 auf 0,135 (A: 0,107 → 0,094; B: 0,220 →
  0,170). Unsichere Wortgrenzen (Komma) tragen weitere 0,035 (aus `linebreak_voynich.csv`: 0,138 ohne
  Komma-Trennung). Paare wie `s`→`aiin` (10,5-fach), `o`→`l`, `r`→`a` sehen nach getrennt
  geschriebenen Wörtern aus.
- Nicht an wenigen häufigen Wörtern gebunden: ohne die 20 häufigsten Wörter 0,121; über verschiedene
  Wortpaare (jedes einmal gezählt) 0,149.
- Methodischer Hinweis: Die Vergleiche „erstes→erstes“ und „letztes→letztes“ sind mit dem
  Zeilen-Nullmodell nicht deutbar (beim Mischen trifft ein Wort auf sich selbst).

## H-230: `q-` ist eine vom Vorgängerwort abhängige Variante `o`-anlautender Wörter (registriert vor der Holdout-Rechnung)
- **Stämme:** die 69 auf dem Explorationsteil bestimmten Wortformen W mit `o`-Anlaut, für die W und
  `q`+W vorkommen (zusammen ≥ 20 Belege). Die Liste wird nicht mehr geändert.
- **Kennzahl (Holdout, Absatztext, GLYPH_V1):** Anteil der `q`-Form unter allen Vorkommen dieser
  Stämme, getrennt danach, ob das Vorgängerwort derselben Zeile auf `y` endet.
- **Vorhersage:**
  - gepoolt: Anteil nach `-y` minus Anteil sonst ≥ 0,20;
  - unter den Stämmen mit mindestens 5 Belegen in beiden Kontexten gehen mindestens 80 % in dieselbe
    Richtung;
  - in Currier B allein ebenfalls Differenz ≥ 0,20.
- **Falsifikation:** eine Bedingung verfehlt. Currier A wird nur berichtet (wenig Material).
- **Was ein Bestehen bedeutet:** Die Wahl zwischen zwei Wortformen hängt vom Nachbarwort ab. Das kennen
  Sprachen (Anlautwechsel, Sandhi, „a/an“) und Schreibgewohnheiten gleichermaßen; es ist ein
  Mechanismus, keine Entscheidung zwischen Sprache und Nicht-Sprache.

## Ergebnis H-230 (2026-12-03; `results/h230.json`) – Vorhersage hält auf dem Holdout
| Teil | `q`-Form nach `-y` | `q`-Form sonst | Differenz | Stämme in gleicher Richtung |
|---|---:|---:|---:|---:|
| Holdout gesamt | 66,8 % (486 von 728) | 21,0 % (133 von 634) | 0,46 | 27 von 29 |
| Holdout, Currier B | 70,9 % (438 von 618) | 21,8 % (101 von 464) | 0,49 | 21 von 22 |
| Holdout, Currier A (nur berichtet) | 44,3 % (47 von 106) | 20,5 % (32 von 156) | 0,24 | 3 von 4 |
| Exploration (Fundstelle) | 62,7 % | 24,6 % | 0,38 | 39 von 40 |

- Alle drei Bedingungen sind erfüllt. Die Stammliste stammt aus dem Explorationsteil und wurde nicht
  verändert.
- **Befund:** Ob ein `o`-anlautendes Wort mit oder ohne `q` geschrieben wird, hängt stark davon ab, ob
  das Wort davor auf `y` endet. Das gilt in beiden Currier-Sprachen, in B stärker.
- **Gegenprobe am Timm-Text (nur berichtet, `results/anatomy_q_timm.json`):** siehe Zeile unten.
  - Timm & Schinners Beispieltext (37 Stämme mit beiden Formen): `q`-Form nach `-y` 31,5 % (45 von
    143), sonst 34,8 % (219 von 629). Dort gibt es den Zusammenhang **nicht**. Die Wahl der `q`-Form
    nach dem Vorgängerwort unterscheidet Voynich also vom veröffentlichten Kopierverfahren.

## Explorativ: weitere nachbarabhängige Formwechsel und „Grammatik über die Lücke“ (`src/anatomy_alternations.py`, `src/anatomy_leak.py`)

- **`q-` ist nicht der einzige Fall.** Bei gleichem Wortrest hängen viele Ein-Zeichen-Wechsel vom
  Nachbarwort ab (bedingte Transinformation über dem Nullmodell, alle z > 5):
  - Anlaut `d` (z. B. `aiin`/`daiin`): 30 % nach `-y`, 3 % nach `-s`.
  - Auslaut `l` gegen `r` (z. B. `ol`/`or`): vor `k-` zu 91 % `l`, vor `a-` nur zu 15 %.
  - Auslaut mit oder ohne `r`: vor `a-` 86 %, vor `k-` 8 %.
  - Anlaut `a` (z. B. `iin`/`aiin`): nach `-s` 79 %, nach `-y` 7 %.
- **Eichung einer neuen Kennzahl C:** gewichtete Korrelation zwischen der Vorliebe eines Zeichenpaars
  **über** die Wortlücke und der Vorliebe desselben Paars **im** Wort.

  | Text | C bei echten Wörtern | C bei Silben als Wörtern |
  |---|---:|---:|
  | lat | 0,06 | 0,36 |
  | ita | 0,02 | 0,27 |
  | gmh | 0,12 | 0,40 |
  | ces_old | 0,05 | 0,35 |
  | bar_early | 0,12 | 0,38 |
  | ita_north | −0,04 | 0,08 |
  | pro | 0,37 | 0,48 |
  | san_verse (Sandhi) | 0,50 | 0,52 |
  | Timm-Text | 0,08 | – |
  | **Voynich** (EVA / GLYPH_V1) | **0,48 / 0,45** | |
  | Voynich A / B (EVA) | 0,56 / 0,41 | |

  - Bei sechs von acht Sprachen liegt C für echte Wortgrenzen bei höchstens 0,12 und für Trennstellen
    im Wort bei mindestens 0,27. Zwei Ausnahmen: Okzitanisch liegt schon als Wort hoch, Venezianisch
    als Silbe niedrig. Sanskrit mit Sandhi liegt wie erwartet hoch. Die Eichung ist brauchbar, aber
    nicht sauber.
  - Voynich liegt mit 0,41–0,56 im Bereich „Trennstelle im Wort oder Sandhi“, der Timm-Text mit 0,08
    im Bereich echter Wortgrenzen.
- **Lesart (explorativ):** Die Lücken in Voynich verhalten sich nicht wie gewöhnliche Wortgrenzen.
  Die Zeichenregeln des Wortinneren gelten über die Lücke weiter. Ausnahme ist `-y q-`, das im
  Wortinneren nicht vorkommt und ein eigenes Grenzmuster ist.

## H-231: Die Zeichenregeln des Wortinneren gelten über die Wortlücke weiter (registriert vor der Holdout-Rechnung)
- **Kennzahl:** C wie oben (`anatomy_leak.leak`, Paare mit erwarteter Häufigkeit ≥ 5 in beiden Lagen).
- **Vorhersage (Holdout):** C ≥ 0,27 in EVA **und** in GLYPH_V1 (0,27 ist der kleinste Wert der sieben
  Silben-Texte ohne den Ausreißer; die höchsten Werte gewöhnlicher Wortgrenzen sind 0,12).
- **Falsifikation:** C < 0,27 in einer der beiden Zeichendefinitionen.
- **Berichtet:** A und B getrennt; Zahl der Paare (der Holdout ist klein).
- **Vorbehalt:** Die Eichung hat zwei Ausnahmen (pro, ita_north). Ein Bestehen heißt: Voynichs Lücken
  ähneln Trennstellen im Wort oder Sandhi-Fugen mehr als gewöhnlichen Wortgrenzen.

## Ergebnis H-231 (2026-12-03; `src/test_h231.py`, `results/h231.json`) – Vorhersage hält auf dem Holdout
| Teil | C (EVA) | C (GLYPH_V1) | Paare |
|---|---:|---:|---:|
| Holdout gesamt | 0,50 | 0,44 | 48 / 47 |
| Holdout, Currier A | 0,49 | 0,52 | 22 |
| Holdout, Currier B | 0,56 | 0,44 | 35 / 33 |
| Exploration (Fundstelle) | 0,48 | 0,45 | 80 / 101 |

- C liegt in beiden Zeichendefinitionen und in beiden Currier-Sprachen deutlich über 0,27.
- **Befund:** Die Vorlieben von Zeichenpaaren über die Wortlücke folgen den Vorlieben im Wortinneren.
  Voynichs Lücken verhalten sich wie Trennstellen innerhalb größerer Einheiten oder wie Sandhi-Fugen,
  nicht wie gewöhnliche Wortgrenzen (dort C ≤ 0,12 bei sechs von acht Sprachen) und nicht wie im
  Timm-Text (0,08).

## Zwischenstand nach dem Kurswechsel
- Die Wortgrenzen-Abhängigkeit (B_in 0,17), auf der die Iterationen 3–17 aufbauten, besteht aus
  mindestens drei Teilen:
  1. der Wahl der `q`-Form nach `-y` (bestätigt, H-230; etwa 0,04 von 0,17);
  2. unsicheren Wortgrenzen der Transliteration (etwa 0,035);
  3. Zeichenregeln des Wortinneren, die über die Lücke weitergelten (bestätigt, H-231).
- Beide bestätigten Muster fehlen im veröffentlichten Text des Kopierverfahrens.
- **Folge für frühere Arbeit:** Die Vergleiche mit Sprachen über die Summenzahl B_in (H-070 bis H-200)
  haben verschiedene Erscheinungen zusammengeworfen. Dass Sanskrit und Silbentrennung hohe Werte
  zeigten, passt zu Punkt 3; die `q`-Wahl ist etwas Eigenes.
- **Offen:** ob die Lücken überhaupt Wortgrenzen sind. Wenn nicht, sind alle wortbezogenen Kennzahlen
  (Wortlängen, Wortballung, Label-Vergleiche) neu zu bewerten.

---

## Literaturabgleich (2026-12-03; `results/literature_check.md`)
- Die Rand-Kopplung, ihr Schwerpunkt auf `y`→`q`, der Unterschied A/B, die gewöhnliche h1 bei strenger
  Ordnung im Wort, die Nähe zu tonalen Sprachen in Lateinschrift und das Versagen des Timm-Generators
  bei der Rand-Kopplung sind **publiziert** (Currier 1976; Smith & Ponzi 2019; Lindemann & Bowern
  2020; Rozanova & Temerev 2026). Dieses Projekt hat sie unabhängig repliziert, nicht entdeckt.
- Als offen gelten dort unter anderem zwei Fragen, die hier direkt prüfbar sind (H-232, H-233).

## H-232: Die `q`-Wahl nach `-y` endet am Zeilenumbruch (registriert vor der Berechnung)
- **Kennzahl:** für die 69 Stämme aus H-230: Anteil der `q`-Form beim **ersten Wort einer Zeile**,
  getrennt danach, ob das letzte Wort der Zeile darüber (gleicher Absatz) auf `y` endet.
- **Vorhersage:** Die Differenz der Anteile (nach `-y` minus sonst) ist am Zeilenanfang kleiner als
  0,10, auf Exploration und Holdout zusammen (gepoolt, wegen kleiner Fallzahl), bei mindestens 150
  Fällen. Zum Vergleich: innerhalb der Zeile 0,38 (Exploration) und 0,46 (Holdout).
- **Falsifikation:** Differenz ≥ 0,10. Dann wirkt die Kopplung über den Zeilenumbruch.
- **Berichtet:** Exploration und Holdout einzeln, mit 95-%-Intervall der Differenz (Bootstrap).

## H-233: Die Rand-Kopplung übersteht ein Nullmodell, das die Lage in der Zeile festhält (Holdout)
- **Kennzahl:** B_in (EVA) auf dem Holdout unter zwei Nullmodellen: Mischen innerhalb der Zeile, und
  Mischen unter Paaren gleicher Position in der Zeile auf derselben Seite (`anatomy_boundary.excess`).
- **Vorhersage:** B unter dem lage-erhaltenden Nullmodell ≥ 0,10 und ≥ 80 % des Werts unter dem
  Zeilen-Nullmodell.
- **Falsifikation:** eine der beiden Bedingungen verfehlt.

## Ergebnisse H-232 und H-233 (2026-12-03; `src/test_h232.py`, `results/h232.json`, `results/h233.json`)

### H-232 – Vorhersage hält
| Teil | Fälle | `q`-Form, Zeile darüber endet auf `-y` | `q`-Form sonst | Differenz (95-%-Intervall) |
|---|---:|---:|---:|---:|
| Exploration | 515 | 60,9 % | 54,7 % | 0,06 (−0,03 bis 0,15) |
| Holdout | 108 | 64,0 % | 55,2 % | 0,09 (−0,09 bis 0,27) |
| Zusammen | 623 | 61,5 % | 54,8 % | **0,07** (−0,01 bis 0,15) |
| Zum Vergleich: innerhalb der Zeile | | 63–67 % | 21–25 % | 0,38–0,46 |

- Am Zeilenanfang hängt die `q`-Wahl kaum noch vom letzten Wort der Zeile darüber ab. Die Kopplung
  ist dort höchstens ein Drittel so stark wie in der Zeile; null ist im Intervall enthalten, 0,15
  aber auch. „Viel schwächer“ ist belegt, „verschwunden“ nicht.
- **Nebenbefund (nicht registriert):** Am Zeilenanfang steht die `q`-Form in 55–62 % der Fälle, ganz
  gleich wie die Zeile darüber endet. Das ist der Wert, den sie in der Zeile nur **nach `-y`**
  erreicht. Der Zeilenanfang wirkt also wie ein Vorgänger auf `-y`, nicht wie ein neutraler Kontext.

### H-233 – Vorhersage hält
- Holdout, 4.055 Paare: B_in 0,194 unter dem Zeilen-Nullmodell, 0,204 unter dem Nullmodell mit
  festgehaltener Lage in der Zeile (Verhältnis 1,05).
- Die Rand-Kopplung ist damit keine Folge von Lagevorlieben in der Zeile. Das beantwortet die in der
  Literatur offene Frage (Feaster 2022; Rozanova & Temerev 2026) für diese Transliteration.

## Explorativ nach dem Literaturabgleich (2026-12-03; nur Explorationsteil; `src/anatomy_line.py`, `results/anatomy_line*.json`, `results/anatomy_scribes.json`)

### Ist der Zeilenanfang derselbe Kontext wie „nach `-y`“? – nur teilweise
- Verglichen wird die Verteilung der Anfangszeichen: erstes Wort einer Folgezeile gegen Wörter nach
  einem bestimmten Endzeichen. Maß ist die Jensen-Shannon-Divergenz bei gleicher Stichprobengröße
  (200, 300 Wiederholungen); der Boden für zwei Stichproben aus derselben Verteilung ist 0,027.

  | Kontext | alle | Currier A | Currier B |
  |---|---:|---:|---:|
  | nach `-y` | 0,174 | 0,141 | 0,218 |
  | nächstbester (`-m` / `-l` / `-d`) | 0,207 | 0,167 | 0,272 |
  | nach `-r` | 0,325 | 0,233 | 0,419 |
  | nach `-s` | 0,391 | 0,308 | 0,475 |

- „Nach `-y`“ ist dem Zeilenanfang in A, B und insgesamt am ähnlichsten. Der Abstand zum Boden ist
  aber groß (0,17 gegen 0,03). Der Zeilenanfang ist ein **eigener** Kontext; der Nebenbefund aus H-232
  gilt für die `q`-Wahl, nicht allgemein. Kein Holdout-Test, weil die Aussage zu schwach ist.

### Ähnlichkeit zum Wort **direkt darüber** – Kennzahl trennt nicht, kein Test
- Kennzahl: mittlere Editierdistanz zum Wort gleicher Position in der Zeile darüber, minus derselbe
  Wert bei gemischter Wortfolge der Zeile darüber.

  | Text | vom Zeilenanfang gezählt (z) | vom Zeilenende gezählt (z) |
  |---|---:|---:|
  | Voynich | −0,012 (−8,9) | −0,010 (−8,4) |
  | Timm-Text | −0,014 (−6,4) | −0,012 (−5,4) |
  | ger_form (Reimverse) | −0,021 (−14,8) | −0,037 (−25,9) |
  | vie_verse | −0,028 (−25,1) | −0,012 (−11,1) |
  | ita_verse | −0,010 (−12,4) | −0,015 (−15,9) |
  | san_verse | −0,005 (−10,2) | −0,010 (−25,2) |
  | lat_verse | −0,003 (−2,8) | −0,007 (−5,7) |

- Voynich und der Timm-Text zeigen den Effekt, natürliche Verse aber ebenso und teils stärker (Reim,
  Metrum). Nach der neuen Regel („erst eichen“) ist die Kennzahl **ungeeignet**, Kopieren von
  Sprache zu unterscheiden. Sie wird nicht als Test verwendet. Timms Hauptargument (senkrechte
  Ähnlichkeit) ist damit für sich genommen kein Beleg für ein Kopierverfahren.

### Schreiberhände (Davis) einzeln
| Hand / Abschnitt | Wörter | h2 | Reihenfolge-Gewinn | B_in | `q` nach `-y` / sonst | C |
|---|---:|---:|---:|---:|---:|---:|
| Hand 1 (= Currier A) | 8.253 | 2,12 | 1,43 | 0,10 | 54 % / 27 % | 0,60 |
| Hand 2 | 8.894 | 1,94 | 1,62 | 0,22 | 65 % / 22 % | 0,42 |
| Hand 3 | 10.614 | 2,02 | 1,60 | 0,23 | 63 % / 26 % | 0,38 |
| Hand 1, Kräuter | 6.466 | 2,11 | 1,44 | 0,10 | 56 % / 28 % | 0,58 |
| Hand 2, Kräuter | 1.860 | 2,08 | 1,47 | 0,21 | 42 % / 18 % | 0,28 |
| Hand 2, Bäder | 5.250 | 1,79 | 1,72 | 0,23 | 71 % / 22 % | 0,34 |
| Hand 3, Rezepte | 10.037 | 2,02 | 1,60 | 0,23 | 64 % / 27 % | 0,41 |

(Hände 4 und 5 haben im Explorationsteil zu wenig Absatztext.)

- Alle bestätigten Effekte treten bei den Händen 1, 2 und 3 einzeln auf.
- **Die Stärke der Rand-Kopplung folgt dem Schreiber, nicht dem Abschnitt:** Im selben Abschnitt
  (Kräuter) hat Hand 1 B_in 0,10 und Hand 2 0,21. Hand und Currier-Sprache sind allerdings nicht
  trennbar (Hand 1 schreibt A, die übrigen B).
- h2 und Reihenfolge-Gewinn schwanken zwischen Händen und Abschnitten stärker (1,79–2,12) als das
  frühere σ von 0,014. Das bestätigt, dass ein Vergleich gegen einen einzigen Voynich-Punkt
  ungeeignet war.

## Explorativ: Sind die Lücken ein fester Teil der Schreibung? (`src/anatomy_gaps.py`, `results/anatomy_gaps.json`)

- **Kennzahl „Lücken-Instabilität“:** Für Folgen aus 6 Zeichen, die mindestens zweimal vorkommen
  (Lücken ignoriert): Anteil der Fugen, an denen in manchen Vorkommen eine Lücke steht und in anderen
  nicht, bezogen auf alle Fugen mit mindestens einer Lücke.

  | Text | instabile Fugen |
  |---|---:|
  | natürliche Texte, Wörter (6 Sprachen, Editionen) | 5–9 % |
  | dieselben, Silben als Wörter | 3–8 % |
  | lat_abbr (13 echte Handschriften, diplomatisch) | 16 % |
  | **Voynich** ZL EVA / GLYPH_V1 | **41 % / 31 %** |
  | Voynich ohne unsichere Lücken (Komma) | 44 % / 33 % |
  | Voynich IT / GC (EVA) | 39 % / 42 % |
  | Timm-Text | 47 % |

- Voynichs Lücken sind zwei- bis dreimal weniger stabil als die Worttrennung echter lateinischer
  Handschriften und vier- bis achtmal weniger als in edierten Texten. Das gilt in allen drei
  Transliterationen und auch ohne die als unsicher markierten Lücken.
- **Eichung zeigt die Grenze der Kennzahl:** Der Timm-Text ist ebenso instabil, obwohl dort jedes Wort
  als Ganzes erzeugt wird. Instabilität entsteht also auch, wenn der Wortschatz so gebaut ist, dass
  zwei kurze Wörter zusammen wieder ein gültiges Wort ergeben (`ol` + `kedy` / `olkedy`). Die Kennzahl
  trennt Voynich von natürlicher Sprache, aber nicht „unzuverlässige Lücken“ von „zusammensetzbarem
  Wortschatz“.
- Häufigste instabile Fugen: `l|ch`, `l|k`, `o|l`, `l|o`, `l|d`, `y|k`, `r|o`, `l|sh`. Die Fuge `y|q`
  ist nicht darunter.
- Der Anteil der Lücken an Fugentypen mit mittlerer Lückenrate trennt nichts (natürliche Texte 0,42–0,70,
  Voynich 0,39–0,52) und wird nicht weiter verwendet.

## H-240: Voynichs Lücken sind instabiler als die Worttrennung natürlicher Texte und echter Handschriften (registriert vor der Holdout-Rechnung)
- **Kennzahl:** Lücken-Instabilität wie oben (`anatomy_gaps.stability`), GLYPH_V1 und EVA, Komma als
  Lücke.
- **Vergleich bei gleicher Größe:** Die sechs natürlichen Texte (Wörter) und lat_abbr werden auf die
  Wortzahl des Holdouts gekürzt, weil die Kennzahl von der Textmenge abhängt.
- **Vorhersage (Holdout):** In beiden Zeichendefinitionen liegt Voynich über dem höchsten Wert der
  sechs natürlichen Texte **und** über lat_abbr, jeweils um mindestens den Faktor 1,5.
- **Falsifikation:** eine der Bedingungen verfehlt.
- **Was ein Bestehen bedeutet:** Die Lücken trennen keine festen lexikalischen Einheiten in der Art
  natürlicher Texte. Ob das an unzuverlässiger Trennung oder an einem zusammensetzbaren Wortschatz
  liegt, entscheidet die Kennzahl nicht (siehe Timm-Text).

## Ergebnis H-240 (2026-12-03; `results/h240.json`) – Vorhersage hält auf dem Holdout
Alle Texte auf 6.297 Wörter gekürzt.

| Text | instabile Fugen |
|---|---:|
| Voynich Holdout, EVA / GLYPH_V1 | 33,4 % / 25,6 % |
| lat_abbr (echte Handschriften) | 13,6 % |
| natürliche Texte (6 Sprachen) | 3,1–7,0 % |

- Voynich liegt in beiden Zeichendefinitionen um mehr als den Faktor 1,5 über den Handschriften
  (Faktor 1,9–2,4) und über allen edierten Texten (Faktor 3,6–4,8).
- **Befund:** Dieselbe Zeichenfolge wird in Voynich viel häufiger einmal mit und einmal ohne Lücke
  geschrieben als in natürlichen Texten, auch als in echten mittelalterlichen Handschriften. Die
  Lücken trennen keine festen lexikalischen Einheiten nach Art natürlicher Texte.
- Offen bleibt die Ursache: unzuverlässige Trennung oder ein Wortschatz, in dem Teile frei
  zusammentreten (der Timm-Text zeigt, dass Letzteres dieselbe Kennzahl erzeugt).

---

## H-241: Die schwankenden Lücken stehen wirklich auf der Seite (registriert vor der Berechnung)
- **Verworfen vor der Rechnung:** die zunächst geplante Prüfung über Lage in der Zeile und Schreiber.
  Wortformen hängen in Voynich ohnehin von der Lage ab (H-065); beide Erklärungen der
  Lücken-Instabilität sagten deshalb eine Lageabhängigkeit vorher. Die Messung hätte nichts entschieden.
- **Stattdessen:** Drei Erklärungen der Instabilität (H-240) sind zu trennen:
  (a) die Lücken sind auf der Seite uneindeutig, und die Schwankung entsteht beim Transkribieren;
  (b) der Schreiber hat wirklich einmal mit und einmal ohne Lücke geschrieben.
  Unter (a) müssten unabhängige Transkribenten genau an den schwankenden Fugen uneinig sein.
- **Daten:** ZL als Bezug, Takahashi (IT) und Claston (GC) als unabhängige Lesungen; Absatztext,
  zeichenweise ausgerichtet wie in `src/concordance.py`; nur Fugen, deren beide Nachbarzeichen in
  beiden Lesungen gleich ausgerichtet sind.
- **Fugenklassen** (aus ZL, Explorationsteil, EVA-Zeichenpaar x|y mit mindestens 50 Vorkommen):
  „fast immer Lücke“ (Lückenrate ≥ 0,9), „wahlweise“ (0,1–0,9), „fast nie“ (< 0,1).
- **Kennzahlen:** für die wahlweisen Fugen
  - E1: Anteil der sicheren ZL-Lücken (`.`), an denen auch die andere Lesung eine Lücke hat;
  - E2: Anteil der ZL-Fugen ohne Lücke, an denen auch die andere Lesung keine hat.
- **Vorhersage (Erklärung b):** E1 ≥ 0,85 und E2 ≥ 0,90, für IT und für GC, auf Exploration und Holdout.
- **Falsifikation:** eine der acht Zahlen darunter. Dann trägt Transkriptionsunsicherheit wesentlich
  zur Instabilität bei.
- **Berichtet:** dieselben Anteile für die anderen Klassen und für die unsicheren ZL-Lücken (`,`).

## Ergebnis H-241 (2026-12-03; `src/test_h241.py`, `results/h241.json`) – formal falsifiziert, in der Sache überwiegend bestätigt
Übereinstimmung mit ZL an den 36 wahlweisen Fugentypen:

| Lesung, Teil | E1: sichere ZL-Lücke auch dort | E2: keine ZL-Lücke, auch dort keine | unsichere ZL-Lücke (`,`) auch dort |
|---|---:|---:|---:|
| IT, Exploration | 99,3 % (7.920) | 96,8 % (7.860) | 65,1 % |
| IT, Holdout | 99,2 % (1.725) | 96,2 % (1.816) | 73,5 % |
| GC, Exploration | 99,8 % (7.925) | **89,0 %** (7.834) | 90,1 % |
| GC, Holdout | 99,5 % (1.731) | **87,9 %** (1.822) | 85,9 % |

- **Formal falsifiziert:** GC liegt bei E2 mit 88–89 % unter der Schwelle von 90 %. Claston setzt an
  wahlweisen Fugen in etwa 11 % der Fälle eine Lücke, wo ZL keine hat.
- **In der Sache:** Wo ZL eine sichere Lücke liest, lesen beide anderen sie zu über 99 % ebenfalls. Wo
  ZL keine liest, stimmt Takahashi zu 96–97 % zu. Die Schwankung an diesen Fugen ist also weit
  überwiegend auf der Seite vorhanden und kein Erzeugnis des Transkribierens.
- Leseunsicherheit gibt es, sie ist aber begrenzt: 3–12 % der Fugen ohne Lücke und die als unsicher
  markierten Lücken.

### Gegenprobe (explorativ; `src/anatomy_consensus.py`, `results/anatomy_consensus.json`)
- Die Kennzahl aus H-240 reagiert empfindlich auf Lesefehler: Schon wenige Prozent Fehler je Fuge machen
  viele mehrfach belegte Folgen „gemischt“. Deshalb neu gerechnet nur mit Fugen, an denen ZL, IT und GC
  **übereinstimmen** (92,8 % aller Fugen); Folgen mit einer strittigen Fuge fallen weg.
- Instabilität: 46,5 % mit allen ZL-Fugen, **29,7 %** nur mit übereinstimmenden Fugen (Explorationsteil,
  zeilenweise aufbereitet wie in H-241).
- Etwa ein Drittel der gemessenen Instabilität geht also auf Leseunsicherheit zurück. Zwei Drittel
  bleiben und liegen weiter deutlich über echten Handschriften (16 %) und Editionen (5–9 %).
- **Stand:** Der Schreiber hat dieselbe Zeichenfolge tatsächlich einmal mit und einmal ohne Lücke
  geschrieben, und zwar häufiger, als es Worttrennung in natürlichen Texten tut. Ob das Gewohnheit beim
  Setzen der Lücken ist oder ein Wortschatz aus frei zusammentretenden Teilen, bleibt offen.
