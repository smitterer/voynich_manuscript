# Voynich-Manuskript (Beinecke MS 408) – Abschlussbericht des Analyse-Frameworks

Stand 2026-12-03, nach Iteration 10. Repository `~/dev/voynich`, nur lokal. Alle Zahlen sind reproduzierbar aus
`src/`. Die Hypothesen mit ihren Registrierungs-Commits und Ergebnissen stehen in `hypotheses.md`,
die Zwischenberichte in `results/phase1_corpus.md`, `phase2_folio_meta.md` und `baseline_report.md`.

## Kurzfassung

- **Ausgeschlossen**, bestätigt auf Exploration und Holdout:
  - ein natürlicher Text in einer der acht geprüften mittelalterlichen Sprachen, buchstabenweise notiert
    (1 Glyphe ≈ 1 Buchstabe), auch unter einfacher Substitution. **Nicht** ausgeschlossen sind
    Sprachen mit sehr kleinem Lautinventar: Hawaiianisch erreicht h2 = 2,59 (H-082);
  - homophone Substitution;
  - Verbose Cipher mit fester Buchstaben→Glyphenfolge-Zuordnung.

  Tragend sind die niedrige bedingte Entropie (h2 2,1–2,5 bit gegenüber 3,0–3,8 in allen Sprachen) bzw.
  die schmale Wortlängenverteilung.
- **Seit Iteration 3 zusätzlich ausgeschlossen**, ebenfalls bestätigt: **Naibbe-artige Chiffre, Codebuch/
  Nomenklator und Anagramm**. Der Voynich-Text hat eine starke Abhängigkeit zwischen Wortende und
  nächstem Wortanfang (0,14–0,20 bit). Familien mit unabhängig gezogenen Chiffrewörtern oder
  umgestellten Buchstaben erzeugen sie nicht (Abstand 4–14σ, H-070).
- **Iteration 4:** Die Zeilengebundenheit allein spricht nicht gegen Sprache. Lateinische Verse mit
  einem Vers pro Zeile zeigen sie ebenso (R = 0,04 gegen Voynich 0,06–0,08; H-081). Ein Ausschluss
  fortlaufender Prosa über R gelingt auf der Exploration, ist auf dem Holdout aber nicht bestätigt
  (H-080).
- **Iteration 5 (Herkunft, Mischsprachen, Silben):**
  - Regionale Sprachen und Mischsprachen aus dem Umfeld der vermuteten Herkunft fallen genauso über h2
    wie die acht Prosasprachen: lateinisch-deutsch (Kärnten), Altjiddisch, Altvenezianisch und
    Bairisch des frühen 15. Jh. (10,7–31,7σ, H-090).
  - Zwei Silbennotationen scheitern (H-091, H-092): feste Glyphengruppe je Silbe, und eine Silbe pro
    Voynich-Wort.
  - Selbst wenn h2, Starrheit und Wortlängen über den Voynich-Wortschatz eingebaut sind, fehlt die
    Wortgrenzen-Abhängigkeit vollständig (B_in 0,01–0,04 gegen 0,17, −15σ).
  - Willkürliche Codes erzeugen sie auf keiner Ebene: Buchstabe, Silbe, Wort.
- **Iteration 6 (lautgetreue Wortränder, Sandhi):**
  - **Die Wortgrenzen-Abhängigkeit ist kein Argument gegen Sprache.** Sanskrit mit geschriebenem
    Sandhi zeigt sie viermal stärker als Voynich (B_in 0,70) und reißt am Halbvers-Umbruch vollständig
    ab (R = 0,0003; Voynich 0,06–0,08; H-101/H-102, auch gegen den Holdout).
  - Altvenezianisch erreicht Voynichs Stärke annähernd, auch ohne Sandhi-Schrift (Median 0,157 über
    10 Umbrüche).
  - Eine Notation mit lautgetreuen Rändern erhält die Abhängigkeit, Zuordnungen je Wort zerstören sie
    (H-100, Kontrolle K). Alle fünf Kennzahlen zugleich trifft sie trotzdem nicht: h2 und Starrheit
    bleiben weit weg.
  - **Härtester offener Befund:** Kein Text und keine Notation erreicht zugleich h2 ≈ 2,1 und
    Positionsstarrheit ≈ 0,19.
- **Iteration 7 (verlustbehaftete Schrift):**
  - Eine vergröberte Lautschrift mit Positionsformen erreicht h2 und Starrheit nicht zugleich: bestenfalls
    33,7σ daneben, 14 Klartexte, k = 6…∞ (H-110).
  - Vergröberung senkt h2 nur zusammen mit dem Zeichenvorrat. Voynichs Zeichenvorrat ist aber nicht
    klein (h1 3,87, Latein 4,02).
  - Das niedrige h2 kommt aus der **Reihenfolge im Wort**: Das Mischen der Glyphen im Wort hebt h2 um
    1,52 bit, in allen Sprachen nur um 0,42–0,96 (beschreibend).
- **Iteration 8 (Silbenschrift in Slot-Ordnung, H-120):**
  - Jede Silbe wird als Anlaut · Kern · Auslaut in Voynichs Slot-Zonen geschrieben. Das ist die erste
    Konstruktion, die zugleich h2 (2,03–2,22), den Reihenfolge-Gewinn (1,37–1,50 bit) und eine
    Wortgrenzen-Abhängigkeit bis 0,16 liefert (Italienisch; auch gegen den Holdout).
  - Das Kriterium besteht sie nicht: Kein Klartext trifft alle fünf Kennzahlen (bestes 12,6σ), die
    Wortlängen sind zu schmal.
  - h2, Starrheit und Längen sind über die Voynich-Inventare teilweise eingebaut, und die
    Rangzuordnung ist nicht besser als Zufall. Der Befund betrifft den Bauplan, keine Lesung.
- **Iteration 9 (nicht eingebaute Befunde, H-130/H-131):**
  - Verse in Slot-Silbenschrift zeigen die Zeilengebundenheit (R 0,01–0,02; Voynich 0,06).
  - Sanskrit-Epik zeigt auch die Ähnlichkeit zur Zeile darüber, im Klartext so stark wie Voynich
    (Effekt −0,024 gegen −0,022) und in der Silbenschrift abgeschwächt (−0,011, z = −14). Lateinische
    Lehrverse zeigen sie nicht; der Effekt hängt an der Textsorte.
  - Die Wortgrenzen-Abhängigkeit verfehlt die Schwelle knapp (0,142 gegen 0,144).
  - **Stand:** Formelhafter Verstext in einer Silbenschrift mit fester Zeichenreihenfolge ist mit vier
    Voynich-Befunden zugleich verträglich. Wortlängen, Starrheit und Label-Grammatik passen nicht
    oder sind ungeprüft. Eine Zuordnung Laut → Zeichen gibt es nicht.
- **Iteration 10 (europäischer Formeltext, H-140):**
  - Ein deutscher Verstext von 1471 (Liederbuch der Hätzlerin) zeigt in der Slot-Silbenschrift die
    Ähnlichkeit zur Zeile darüber (z = −5,6) bei einem Voynich-ähnlichen Anteil identischer Wörter
    (7,5 % gegen 6,6 %). Der Befund ist also nicht an Sanskrit gebunden.
  - Seine Wortgrenzen-Abhängigkeit ist aber schwach (0,03 gegen 0,17), der Effekt nur ein Drittel so
    groß. Kein europäischer Text zeigt bisher alle Bausteine zugleich.
- **Nicht ausgeschlossen:**
  - eine **unbekannte Sprache mit kleinem Lautinventar, in Vers- oder Eintragsform**, buchstaben- oder
    lautweise notiert. Kein getesteter Text trifft aber alle Kennzahlen zugleich; die Positionsstarrheit
    (0,19 gegen höchstens 0,11) passt zu keiner natürlichen Sprache.
  - Abkürzungssystem. Es ist die einzige getestete Klartext-Transformation, die nicht fällt. Zwei
    Hinweise dagegen waren nicht als Kriterium registriert.
  - Kunstsprache
  - zustandsbehaftete Chiffren
  - bedeutungslose Generatoren anderer Bauart als die getesteten
- **Bestätigte Strukturbefunde** (neu oder neu quantifiziert, mit Nullmodell, Holdout-repliziert):
  1. Labels folgen **nicht** der Wortgrammatik des Fließtexts. Ein anderes Vokabular oder
     Zusammenschreibung erklären das nicht.
  2. Die letzte Glyphe eines Worts bestimmt stark die erste des nächsten (0,19 bit Überschuss).
     Diese Abhängigkeit **endet am Zeilenumbruch**. In echten lateinischen Handschriftzeilen läuft sie
     dagegen zu 75 % weiter (H-073). Gegenüber lateinischer Prosa ist das spezifisch; Sanskrit-Verse
     mit Sandhi zeigen dasselbe Muster noch ausgeprägter (H-102).
  3. Wörter ähneln denen der Zeile direkt darüber, abklingend über etwa drei Zeilen.
  4. Die Wortform hängt auch in der Zeilenmitte von der Position ab (`sh`- links, `d`- rechts häufiger).
  5. Die erste Absatzzeile ist durchgehend `p`/`f`-reich und `k`/`t`-arm.
- **Zurückgenommen:** Die zunächst stärksten „Wortfolge“-Befunde (ähnlichere Nachbarwörter, mehr
  direkte Wiederholungen) sind im Kern ein Wortlängen-Effekt. Sie replizieren auf dem Holdout nicht,
  sobald das Nullmodell die Längenfolge erhält.
- **Keine Entschlüsselung**, und kein Ansatz für eine: Der stärkste Hebel für bekannte Klartextstücke
  (Label-Wörter, die an Bildtypen gebunden sind) ist in den Daten **nicht vorhanden**. Die scheinbare
  Bindung war ein Seiteneffekt.

## 1. Datengrundlage und Vorgehen

- **Text:** ZL3b-n (Zandbergen-Landini, 13.05.2025), eigener IVTFF-Parser. 39.026 Wörter, 227 Seiten,
  101 Blätter, mit Sektion, Currier-Sprache, Hand (Davis; 19/19 überprüfbare Aussagen bestätigt) und
  Locus-Typ.
- **Holdout:** 18 Blätter (17 % der Wörter), geschichtet, committet vor jeder Kennzahl (`cb024ac`).
  Nur zur Validierung verwendet.
- **Transliterationsunsicherheit:** sechs weitere Transliterationen, auf EVA umgerechnet.
  - Zeichenfehlerrate 1,5–3,8 % gegen ZL.
  - Unsichere Wortgrenzen werden nur zu 47–63 % von anderen Transkribenten bestätigt.
- **Bilddaten:** Haiku hat 204 Seitenbilder beschrieben. Die Sektion stimmt in 93,9 % mit ZL überein.
  Eine Zeilenprüfung Bild gegen Text ist mit KI nicht belastbar:
  - Haiku erkennt 0 % eingeschleuster Fehler.
  - Opus liest blind 19 % Zeichen falsch, gegenüber 1–2 % zwischen menschlichen Transkribenten.
- **Vergleichskorpora:** acht mittelalterliche Prosatexte, Latein mit Kräuter- und Medizinbezug, dazu
  ein lateinisches Korpus mit echten Handschrift-Abkürzungen. Dazu 15 synthetische Texte.
- **Hypothesen:** 44 registriert (H-001/002, H-010…017, H-040…044, H-050/051, H-061…067, H-070,
  H-072, H-073, H-080…083, H-090…092, H-100…102, H-110, H-120, H-130, H-131, H-140, R-1, R-2),
  jede vor ihrem Test committet. Ausschluss nur, wenn der Voynich-Wert in **allen 6
  Tokenisierungs- und Komma-Varianten** mehr als 3σ außerhalb der Familienhülle liegt, auf Exploration
  **und** Holdout.

## 2. Was ausgeschlossen ist – mit Evidenz

| Familie | Kriterium | Exploration | Holdout |
|---|---|---|---|
| Natürliche Sprache, buchstabenweise (8 Sprachen) | h2 | Voynich 2,10–2,54 gegen Hülle 3,03–3,83: 25σ | 12,9σ |
| Einfache Substitution | h2 | identisch mit Klartext, 25σ | 12,9σ |
| Homophone Substitution (Faktor 1,5–3) | h2 | Hülle 4,04–5,94: 75σ | 38σ |
| Verbose Cipher (fest, 1–3 Glyphen/Buchstabe) | sd_len | Hülle 2,35–5,85 gegen Voynich 1,42–1,84: 37σ | 15,5σ |
| Naibbe (Greshko-Tabellen, 6 Klartexte, 2 Decks) | Wortgrenzen-MI B | Hülle ≤ 0,011 gegen Voynich 0,14–0,18: 14,5σ | 5,6σ |
| Codebuch (Voynich-Wörter nach Rang) | B | Hülle ≤ 0,029: 12,7σ | 5,5σ |
| Anagramm (zufällig/sortiert) | B | Hülle ≤ 0,063: 8,7σ | 4,0σ |
| Regionale/Misch-Sprachen 15. Jh., buchstabenweise (4 Texte, H-090) | h2 | 2,98–3,24: 16,6–31,7σ | 10,7–18,2σ |
| Silbennotation, Glyphengruppe je Silbe (10 Klartexte, H-091) | 5 Kennzahlen zugleich | bestes 56σ | – (Vorhersage schon auf Exploration falsch) |
| Silbe = Voynich-Wort (10 Klartexte, H-092) | 5 Kennzahlen zugleich, tragend B_in | bestes 11,6σ | – |
| Lautgetreue Ränder + Voynich-Inneres (14 Klartexte, H-100) | 5 Kennzahlen zugleich, tragend h2 | bestes 11,7σ | – |
| Vergröberte Lautschrift + Positionsformen (14 Klartexte × 10 k, H-110) | h2 und Starrheit zugleich | bestes 33,7σ | – |
| Silbenschrift in Slot-Ordnung, Rangzuordnung (11 Klartexte, H-120 P1) | 5 Kennzahlen zugleich, tragend sd_len | bestes 12,6σ | – |

**Reichweite:**
- Die Aussage gilt für die acht getesteten Sprachen und für Sprachen mit ähnlicher Buchstabenstatistik.
  **Sie gilt nicht für Sprachen mit sehr kleinem Lautinventar und strenger Silbenstruktur** (H-082:
  Hawaiianisch h2 = 2,59, innerhalb von 3σ des Voynich-Bereichs).
- Sie setzt voraus, dass eine der drei geprüften Glyphendefinitionen (EVA, GLYPH_V1, GLYPH_V2) den
  Schriftzeichen nahekommt. Ein Schriftsystem, in dem *mehrere* EVA-Einheiten einen Laut bilden, ist
  ein Grenzfall zwischen H-010 und H-014. Die Glyphendefinitionen decken ihn nur teilweise ab.
- Lässt man die Glyphendefinition frei wählen, steigt die Anpassungsfähigkeit. Diese Freiheitsgrade
  sind nicht gegen eine Zufallszuordnung kalibriert.

Außerdem ausgeschlossen, aber nur für unsere vereinfachten Implementierungen und deshalb nicht für
die Originalverfahren:
- ein Selbstzitat-Generator (H-050, bestenfalls 28–31σ daneben);
- Naibbe mit Kopieren durch den Schreiber (H-051, bestenfalls 8,6σ).

## 3. Was offen bleibt

| Familie | Stand | Warum offen |
|---|---|---|
| Abkürzungssystem | Wortgrenzen-MI in echten Handschriften bis 0,16, also innerhalb | Hinweise dagegen nicht registriert: h2 3,05–3,83 gegenüber 2,1–2,5; keine Zeilengebundenheit (H-073). Eine neue, blinde Prüfung bräuchte einen **zweiten, ungesehenen** Abkürzungskorpus |
| Kunstsprache | nicht getestet | keine Generatorvorstellung mit wenigen Freiheitsgraden |
| Syllabische Notation | vier Varianten als Ganzes falsifiziert (H-091/092/100/120) | Die Slot-Variante H-120 trifft h2, Reihenfolge-Gewinn und teils B_in, verfehlt die Wortlängen. Der Bauplan bleibt offen, eine Zuordnung ist nicht gefunden |
| Zustandsbehaftete Chiffre | nicht getestet | – |
| Bedeutungsloser Text anderer Bauart | nicht ausgeschlossen | getestete Generatoren zu einfach |
| Mischform (Labels anders notiert) | **gestützt** durch H-040 | Mechanismus unbekannt |

**Kodikologie:**
- H-001 (Fehlbindung, Davis & Layfield 2026) ist nicht falsifiziert und auf dem Holdout repliziert.
- H-002 (konjugierte Öffnungen tragen die Restähnlichkeit, d = 0,77) bleibt ein Hinweis, weil der
  Holdout nur 3 solche Paare hat.

## 4. Was das Framework als Nächstes testen würde

1. **Abkürzungssystem blind prüfen:** Ein **zweiter, bisher ungesehener** Korpus mit erhaltenen
   Abkürzungen, etwa eine andere HTR-Ground-Truth-Sammlung oder eine andere Sprache, mit h2 und
   Zeilengebundenheit als vorab registrierten Kriterien. Das ist der einzige verbliebene Klartext-Kandidat.
2. *(erledigt, H-072)* Naibbe gegen Zufallstabellen: Greshkos Tabellen passen besser als alle 100
   Zufallstabellen. Die Nähe ist Entwurf, nicht Mechanismus.
3. *(erledigt, H-070)* Wortgrenzen-Signatur gegen alle Familien: schließt Naibbe, Codebuch und
   Anagramm aus.
4. **Zeile als Einheit** *(teilweise erledigt, H-080/H-081)*: Vers und Glossar erzeugen die Zeilen-
   gebundenheit, fortlaufende Prosa nicht. Offen ist, ob ein Text **zugleich** zeilengebunden,
   entropiearm, positionsstarr und längenschmal sein kann. Nächster Test: Verse oder Listen in einer
   Sprache mit kleinem Lautinventar (z. B. hawaiianische Mele, ein Text pro Zeile), und die Frage,
   welche Notation die Starrheit 0,19 erzeugt. Welche Erzeugungsweise produziert eine
   Wortgrenzen-Abhängigkeit, die *nur innerhalb* der Zeile gilt? Kandidaten sind Generatoren, die Zeile für Zeile arbeiten (Tabelle oder
   Gitter je Zeile), Chiffren mit Zustand, der am Zeilenanfang zurückgesetzt wird, und
   Notationssysteme, bei denen die Wortgrenze innerhalb der Zeile keine Sprachgrenze ist. Ein solcher
   Test muss die Zeilenrücksetzung **und** h2, Starrheit sowie sd_len zugleich treffen.
   *(Gegenprobe H-073 erledigt: Echte Handschriftzeilen zeigen keine Zeilengebundenheit.)*
5. *(erledigt, H-100–H-102)* **Lautnahe Wortränder:** bestätigt als Quelle der Wortgrenzen-
   Abhängigkeit, Sandhi-Verse reproduzieren auch die Zeilengebundenheit.
   *(Iteration 7, H-110)* Vergröberung mit Positionsformen scheitert.
   **Nächster Schritt:** Woher stammt der Reihenfolge-Gewinn von 1,52 bit? Gesucht ist eine Notation,
   die Glyphen in **feste Reihenfolge-Klassen** (Slots) schreibt, ohne den Zeichenvorrat zu
   verkleinern. Ein Beispiel wäre eine Silbe aus Anlaut, Kern und Auslaut, geschrieben in Slot-Ordnung
   mit Voynichs Slot-Inventaren. Dazu lautgetreue Ränder, gegen dieselben fünf Kennzahlen, mit
   Zufallskalibrierung.
   *(Iteration 8, H-120)* Das trifft h2, Reihenfolge-Gewinn und teils B_in, verfehlt aber die
   Wortlängen. **Nächster Schritt:** prüfen, ob der Treffer mehr ist als das eingebaute Inventar.
   Dazu dieselbe Konstruktion mit einem Slot-Inventar aus dem **Explorationsteil** gegen Kennzahlen,
   die nicht eingebaut sind: Zeilengebundenheit R mit Versen, Label-Grammatik, Ähnlichkeit zur Zeile
   darüber. Außerdem Wortlängen über mehrsilbige Wörter (nicht jede Silbe ein Wort).
   *(Iteration 9, H-130/H-131)* Zeilengebundenheit und Ähnlichkeit zur Zeile darüber sind mit
   formelhaftem Verstext verträglich. **Nächste Schritte:**
   - Label-Grammatik (H-040) am selben Bauplan prüfen;
   - *(erledigt, H-140)* europäischer Formeltext: deutsche Reimverse zeigen die Zeile-darüber-
     Ähnlichkeit, aber kaum Wortgrenzen-Abhängigkeit. Offen: **italienische Reimverse des 14./15. Jh.**
     (vokalische Auslaute plus Reim), die beides verbinden könnten;
   - eine Wortlängen-Regel nur testen, wenn sie ohne freie Stellgröße auskommt.
6. **F-05 und F-06** (Fable): Wortfolge-Asymmetrie gegen Vergleichskorpora und Zeilenumbruch ohne
   Wortumbruch-Logik, kalibriert an echten Handschriftzeilen.
7. **Slot-erhaltendes Kopieren** (Nachfolger von H-050/H-051).
8. **Mehr Holdout-Kraft:** Der Holdout ist für Teilfragen zu klein (H-002, H-043, Currier-A-Teile von
   H-061). Weitere Validierung ist nur mit einer neuen, unabhängigen Transliteration möglich, oder mit
   dem Eingeständnis, dass manche Fragen nicht entscheidbar sind.

## 5. Wo wir uns selbst getäuscht haben könnten

### 5.1 Was tatsächlich passiert ist (dokumentierte Selbstkorrekturen)

| Wo | Was zunächst aussah wie … | … und was es war |
|---|---|---|
| Phase 3/4 | stärkster Befund: Nachbarwörter ähnlicher als zufällig (z bis −15) | Wortlängen-Autokorrelation. Auf dem Holdout nicht repliziert; unter längenerhaltendem Nullmodell weg (F-01, R-2) |
| Phase 4 | direkte Wiederholung erhöht, schließt 6 Familien aus | unter R-2 auf dem Holdout ≤ 2,9σ → zurückgenommen |
| H-042 | Label-Wörter an Bildtyp gebunden (p = 0,0006) | Seiteneffekt; seitenübergreifend Reinheit = Null (H-043) |
| Phase 3 | Teilkorpora A, Herbal, Hand 1 mit identischen Werten | Kürzung auf die ersten N Wörter ließ überlappende Teile gleich starten |
| Phase 3 | Zeileneffekte z = 319 gegen ≈ 0 in Vergleichstexten | Vergleichstexte künstlich umbrochen. Echte Handschriftzeilen zeigen auch Effekte; Voynich ist 3–4-mal stärker |
| Phase 2 | KI-Prüfung „keine Abweichung“ in der Transliteration | Haiku erkennt 0 % eingeschleuster Fehler. Ohne Positivkontrolle hätte das wie eine Bestätigung ausgesehen |
| Phase 2 | Opus-Köderprüfung 3/5 | Kontrollaufbau ließ den Originalwortlaut über Kontextzeilen durchsickern; Anker-Effekt beim Lesen |
| Phase 2 | Haiku-Batch b16 | Beschreibungen um ein Bild verschoben; entdeckt über Folionummer und Seitenverhältnis |
| Holdout-Design v1 | – | hätte einzigartige Schichten (Rosetten) komplett entzogen; vor jeder Kennzahl korrigiert |
| H-010 (Reichweite) | „natürliche Sprache ausgeschlossen“ über h2 | gilt nicht für Sprachen mit kleinem Lautinventar (Hawaiianisch h2 2,59, H-082) |
| Iteration 3/4 | Zeilengebundenheit als Argument gegen Sprache | Verse zeigen sie ebenso (H-081) |
| H-090/Iteration 6 | „Natürliche Texte erreichen in Buchstaben höchstens B_in 0,14“ (Vorab-Angabe der Registrierung) | Einzelwerte aus je einem Zeilenumbruch. Über 10 Umbrüche liegt Altvenezianisch bei 0,139–0,170 (Median 0,157) und damit nahe Voynich |
| Iteration 3–5 | Wortgrenzen-Abhängigkeit als Voynich-Spezifikum, das gegen Sprache spricht | Sandhi-Verse zeigen sie stärker und mit schärferem Zeilenabriss (H-101/H-102) |
| H-092 | Silbe = Wort trifft h2, Starrheit, Wortlänge fast (T2-Median 2,1 / 0,18 / 5,3) | eingebaut über den übernommenen Voynich-Wortschatz; der eine unabhängige Prüfwert B_in liegt −15σ daneben |

**Muster:** Jeder große Effekt, der nur gegen ein naives Permutations-Nullmodell stand, ist bei einem
strengeren Nullmodell oder auf dem Holdout geschrumpft oder verschwunden. Bestanden haben Kennzahlen
mit großen Abständen (h2, Längenstreuung) und Strukturbefunde mit z > 5 auf dem Holdout.

### 5.2 Freiheitsgrade
- **Tokenisierung:** 3 Glyphendefinitionen × 2 Komma-Regeln. Die Regel „Ausschluss in allen 6
  Varianten“ ist konservativ gegenüber dieser Wahl, aber nicht gegenüber *ungeprüften* Definitionen.
- **Generatoren:** Naibbe 276 Tabelleneinträge plus Deck und Spacing; Codebuch mit freiem
  Codewort-Inventar; H-050 72 und H-051 24 Gitterpunkte. Eine Nähe bei Familien mit vielen
  Freiheitsgraden ist kein Beleg. Das Kriterium „besser als Zufallszuordnungen gleicher
  Freiheitsgrade“ ist für keine Familie erfüllt oder auch nur geprüft (Abschnitt 4, Punkt 2).
- **Fable-Hypothesen:** etwa 150 explorative Statistiken für 10 Vorschläge. Deshalb gilt nur der Holdout,
  mit Holm über 7.

### 5.3 Mehrfachtests
- Holm wurde innerhalb jeder Hypothese korrigiert, bei mehreren Teiltests (H-001/002, H-041/042/043,
  H-061…067), nicht global über alle 26.
- Die Ausschlüsse beruhen auf σ-Abständen von 12–75σ und sind gegen globale Korrektur robust. Die
  knappen Ergebnisse (H-041 mit 0,051 bit gegen die Schwelle 0,05; H-001 mit d = 0,165 gegen 0,2)
  sind es nicht.
- Phase 3 enthält viele beschreibende z-Werte ohne Korrektur. Sie sind Beschreibung, keine Tests.

### 5.4 Transliterations-Unsicherheit
- Zeichenebene: 1,5–3,8 % Abweichung zwischen Transkribenten. Am unsichersten sind ausgerechnet die
  Endzeichen (`s`, `m`, `r`) und `a`/`o`/`e`, die die Slot-Struktur tragen.
- Unsichere Wortgrenzen (8 % aller Grenzen) sind in jedem zweiten Fall strittig. Alle
  Wort-Kennzahlen wurden mit beiden Komma-Regeln gerechnet. Die Ausschlüsse hängen nicht davon ab,
  Teilbefunde aber schon (z. B. Δrep).
- Alle Tests laufen auf ZL. Eine Wiederholung auf IT oder GC fehlt noch und wäre der direkteste Test
  der Transliterationsabhängigkeit.

### 5.5 Vergleichsbasis
- **Sprachauswahl:** acht Prosasprachen sowie Hawaiianisch, lateinische Verse und vier regionale bzw.
  Mischtexte (Iteration 5).
  - Zwei Texte sind Übersetzungen, drei liegen in normalisierter Editionsschreibung vor, zwei sind
    OCR mit Fehlern.
  - Das Altjiddische stammt überwiegend aus 1697, das lateinisch-deutsche Korpus ist ein Spiel und
    kein Rezepttext.
- **h2-Spanne:** Natürliche Sprachen mit sehr kleinem Alphabet oder sehr regelmäßiger Silbenstruktur
  könnten näher an 2,1–2,5 bit liegen. Eine Sprache dieser Art ist nicht getestet.
- **Seitengrenzen:** Die Pseudo-Seiten der Vergleichstexte haben feste 30 Zeilen. Voynich-Seiten
  variieren. Das wirkt auf seitenbasierte Nullmodelle.

## 6. Verbrauch

| Lauf | Modell | Tokens (ca.) | Kosten zum API-Preis (ca.) |
|---|---|---:|---:|
| Folio-Tagger (204 Bilder, inkl. Wiederholung b16) | Haiku 5.5 | 2,2 Mio. | < 1 US-$ |
| Zeilen-Stichprobe mit Ködern | Haiku 5.5 | 0,6 Mio. | < 0,2 US-$ |
| Köder-Nachtest | Sonnet 5.5 | 0,15 Mio. | 0,2–0,4 US-$ |
| Köder-Nachtest und Blindtranskription | Opus 5.5 | 0,72 Mio. | 3–4 US-$ |
| Hypothesengenerator | Fable 5.2 | 0,16 Mio. | 2–4 US-$ |
| Korpusbeschaffung Iteration 4 | Opus 5.5 (Subagent) | 0,25 Mio. | 1–2 US-$ |
| Iteration 3 (H-070, H-072, H-073) | lokal | – | – |
| Korpusbeschaffung, Recherche | Opus 5.5 (Subagenten) | 0,5 Mio. | 2–3 US-$ |
| Korpusbeschaffung Iteration 5 (4 Texte) | Opus 5.5 (Subagent) | nicht genau erfasst, ca. 0,1–0,2 Mio. | ca. 1–2 US-$ |
| Iteration 5 (H-090…092) | lokal | – | – |
| Iteration 6 (Sanskrit-Download, H-100…102) | lokal | – | – |
| Iteration 7 (H-110) | lokal | – | – |
| Iteration 8 (H-120) | lokal | – | – |
| Iteration 9 (H-130, H-131) | lokal | – | – |
| Korpusbeschaffung Iteration 10 (2 Texte) | Opus 5.5 (Subagent) | 0,2 Mio. | ca. 2–3 US-$ |

Rechenläufe (Permutationen, Bootstraps) liefen lokal.
