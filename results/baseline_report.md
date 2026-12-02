# Phase 3 – Basis-Statistik

Stand 2026-12-02. Datengrundlage ist **nur der Explorationsteil**: 28.566 Wörter Absatztext,
lesbar. Holdout und Labels sind im Haupttext ausgenommen, die Labels haben einen eigenen Abschnitt.
Reproduzieren: `uv run python -I src/baseline_report.py && uv run python -I src/baseline_figures.py`.
Rohzahlen: `baseline_metrics.csv`, `baseline_subsets.csv`, `voynich_specific.json`, `h001.json`,
`h002.json`.

**Vergleichbarkeit:**
- Jeder Vergleichstext ist auf genau 28.566 Wörter gekürzt.
- Die natürlichen Texte sind in Pseudo-Zeilen mit Voynich-Zeilenlängen umbrochen. Ihre Zeilenanfänge
  sind deshalb bedeutungslos. Für Zeileneffekte dient `lat_abbr[ms-lines]` als Referenz, mit echten
  Handschriftzeilen.
- Einheiten: im Voynich-Text EVA-Zeichen bzw. Glyphen-Einheiten (GLYPH_V1), in natürlichen Texten
  Buchstaben einschließlich Abkürzungszeichen.

Diese Einheitenwahl ist die größte einzelne Unsicherheit beim Entropievergleich, siehe den
letzten Abschnitt.

## 1. Gesamttext gegen Vergleichstexte

| Text | MSTTR | Zipf | Ø Länge | SD Länge | h1 | **h2** | Starrheit | Wiederholung z | **Nachbarähnl. z** | Slot-Anteil |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **VMS EVA** | 0,514 | −1,03 | 5,02 | 1,79 | 3,87 | **2,10** | **0,187** | +2,4 | **−9,3** | 0,84 |
| VMS Glyphen | 0,514 | −1,03 | 4,00 | 1,64 | 3,82 | 2,41 | 0,190 | +2,8 | −13,0 | – |
| VMS EVA, `,` verbunden | 0,560 | −0,99 | 5,39 | 1,84 | 3,89 | 2,11 | 0,178 | +3,7 | −11,5 | 0,79 |
| Latein (Hildegard) | 0,447 | −0,96 | 4,99 | 2,47 | 4,02 | 3,24 | 0,060 | −22,8 | +13,5 | – |
| Latein, Hss. mit Abk. | 0,573 | −0,87 | 4,10 | 2,71 | 4,62 | 3,83 | 0,075 | −12,3 | +9,5 | – |
| Italienisch (Sidrach) | 0,370 | −1,08 | 4,37 | 2,54 | 3,99 | 3,03 | 0,098 | −20,3 | +13,2 | – |
| Altokzitanisch | 0,378 | −1,11 | 3,99 | 2,34 | 3,95 | 3,13 | 0,066 | −21,0 | +14,5 | – |
| Mittelhochdeutsch | 0,357 | −1,08 | 4,36 | 2,10 | 4,14 | 3,08 | 0,082 | −18,5 | +18,7 | – |
| Alttschechisch | 0,507 | −0,90 | 4,51 | 2,51 | 4,53 | 3,54 | 0,061 | −17,2 | +10,1 | – |
| Hebräisch | 0,554 | −0,87 | 4,11 | 1,39 | 4,12 | 3,56 | 0,068 | −8,8 | +2,2 | – |
| Arabisch | 0,625 | −0,82 | 4,39 | 1,71 | 4,36 | 3,67 | 0,049 | −11,0 | +6,1 | – |
| Substitution (lat / ita) | = Klartext | | | | | 3,24 / 3,03 | | | | – |
| Homophon (lat / ita) | 0,87 / 0,84 | | | | 5,47 / 5,66 | 4,68 / 4,68 | 0,04 / 0,07 | −3,6 / −6,1 | +8,0 / +9,4 | – |
| Verbose (lat / ita) | 0,45 / 0,37 | | 6,61 / 5,64 | 3,80 / 3,65 | 3,98 / 3,97 | 2,77 / 2,68 | 0,07 / 0,10 | −25,1 / −22,4 | +15,6 / +15,5 | 0,31 / 0,37 |
| **Naibbe (lat / ita)** | 0,56 / 0,57 | −0,94 / −0,90 | 5,27 / 5,23 | 1,62 / 1,72 | 3,88 / 3,88 | **2,07 / 2,10** | **0,18 / 0,17** | −7,4 / −5,7 | **+3,4 / +0,5** | 0,92 / 0,91 |
| Abjad (lat / ita) | 0,37 / 0,29 | | 2,79 / 2,55 | | 3,54 / 3,47 | 3,01 / 2,89 | 0,08 / 0,07 | −24,4 / −13,5 | +13,3 / +16,8 | – |
| Silben zufällig (lat / ita) | 0,80 / 0,73 | | | | 4,01 / 3,94 | 3,51 / 3,27 | 0,03 / 0,05 | +1,6 / −1,5 | −0,3 / +1,5 | – |
| Abk. regelbasiert (lat) | 0,447 | | 4,49 | | 4,31 | 3,35 | 0,099 | −23,0 | +18,4 | – |
| Timm-Stil (vereinfacht) | 0,602 | −0,81 | 5,96 | 2,88 | 3,73 | 2,43 | 0,112 | −0,5 | −0,9 | 0,46 |
| Rugg-Gitter (vereinfacht) | 0,378 | **−0,28** | 4,69 | 1,84 | 3,83 | 2,50 | 0,147 | −0,5 | −0,5 | 0,58 |

**Erläuterung der Spalten:**
- **MSTTR:** mittlere Type-Token-Rate über 1.000-Wort-Fenster.
- **Zipf:** Steigung der Rang-Häufigkeit (log-log, Ränge 1–1.000).
- **h1/h2:** Einzelzeichen-Entropie bzw. bedingte Entropie in bit, die Wortgrenze zählt als Symbol.
- **Starrheit:** normierte gegenseitige Information zwischen Zeichen und Position im Wort
  (allein / Anfang / Mitte / Ende).
- **Wiederholung z / Nachbarähnl. z:** gleiches bzw. ähnliches Wort direkt hintereinander, gegen
  Permutation innerhalb der Seite. Negatives z bei Nachbarähnlichkeit heißt: ähnlicher als zufällig.
- **Slot-Anteil:** Anteil der Tokens, die Zatteras 12-Slot-Modell erfüllen (nur EVA-artige Texte).

![Entropie](../figures/fig1_entropy_h1_h2.png)
![Wortlängen und Zipf](../figures/fig2_wordlength_zipf.png)

### Was nahe liegt, was weit weg ist

Das ist eine beschreibende Einordnung. Formale Ausschlüsse folgen in Phase 4 mit
Pre-Registration.

1. **Bedingte Entropie h2.**
   - Voynich: 2,10 bit (EVA) bzw. 2,41 (Glyphen).
   - Alle acht natürlichen Sprachen: 3,03–3,83. Der Abstand beträgt bei beiden Tokenisierungen
     mehr als 0,6 bit. Die größenbedingte Streuung liegt bei 2.500-Wort-Stücken bei SD 0,13 und
     ist beim Gesamttext kleiner.
   - **Einfache Substitution** lässt h2 unverändert und liegt deshalb genau beim Klartext.
     **Homophone Substitution** hebt h2 an (4,68).
   - Nahe an Voynich liegen nur **Naibbe** (2,07/2,10), danach Timm-Stil (2,43), Rugg (2,50)
     und Verbose (2,68–2,77).
2. **Positionsstarrheit.** Voynich 0,187 gegen höchstens 0,099 in allen natürlichen Texten.
   Nahe kommt nur Naibbe (0,17–0,18), danach Rugg (0,15).
3. **Wortlängen.** Die Verteilung ist schmal und fast symmetrisch (SD 1,79).
   - Natürliche Texte liegen bei SD 2,1–2,7, mit Ausnahme von Hebräisch (1,39) und Arabisch (1,71),
     wo Präfixe am Wort haften.
   - Naibbe passt (1,62/1,72), Verbose ist zu breit (3,7–3,8).
4. **Nachbarschaft.** Hier trennt sich Naibbe von Voynich.
   - Im Voynich-Text sind direkt benachbarte Wörter **ähnlicher als zufällig** (z = −9 bis −15, je
     nach Tokenisierung und Komma-Regel). Gleiche Wörter folgen etwas häufiger aufeinander als zufällig
     (z = +2,4 bis +3,7).
   - **Alle acht natürlichen Sprachen** verhalten sich umgekehrt: Nachbarn sind unähnlicher als
     zufällig (z = +2 bis +19), Wiederholungen seltener (z = −9 bis −23).
   - **Naibbe** verhält sich wie natürliche Sprache: z = +0,5 bzw. +3,4 und −5,7 bzw. −7,4. Das ist
     erwartbar, weil jedes Chiffrewort unabhängig gezogen wird.
   - Nur die klartextfreien Generatoren (Timm-Stil, Rugg) liegen nahe null. Keiner erreicht die
     Voynich-Werte, wobei unsere Fassungen vereinfacht sind.
5. **Zipf und MSTTR** trennen kaum. Voynich liegt mitten im Bereich der natürlichen Texte. Nur das
   vereinfachte Rugg-Gitter fällt mit −0,28 deutlich zu flach aus.
6. **Slot-Modell (Zattera).** 83,6 % der Voynich-Tokens passen, Zattera berichtet 86,6 % auf einer
   anderen Transliteration. Naibbe übertrifft das mit 91–92 %, Rugg kommt auf 58 %, Timm-Stil auf
   46 %, Verbose auf 31–37 %.

**Zwischenfazit für Phase 4:**
- Keine der acht Sprachen kommt im Klartext oder unter einfacher Substitution infrage.
  Homophone Substitution entfernt sich weiter.
- Naibbe reproduziert die zeichenbasierten Kennzahlen fast exakt, verfehlt aber die Nachbarschaft
  deutlich.
- Generatoren mit Kopier- oder Tabellenmechanik liegen bei der Nachbarschaft in der richtigen
  Richtung, bei Entropie und Starrheit aber zu weit weg.
- **Keine getestete Familie trifft alle Kennzahlen zugleich.** Diese Lücke ist der wichtigste
  Ansatzpunkt für Hypothesen.

## 2. Positionseffekte

| | KL Zeilenanfang (z) | KL Zeilenende (z) | Längendifferenz erstes Wort (z) |
|---|---|---|---|
| Voynich EVA | 0,553 (z = 319) | 0,302 (z = 234) | +0,49 Zeichen (z = 12,7) |
| Latein, echte Handschriftzeilen (CREMMA) | 0,122 (z = 46) | 0,105 (z = 36) | +0,33 (z = 0,9) |

**Zeilenpositionen:** Auch echte mittelalterliche Handschriftzeilen zeigen Positionseffekte, etwa
durch Abkürzungen am Zeilenende. Voynich liegt in der KL-Divergenz aber 3–4-mal darüber.

**Absatzanfang:** 87,1 % der absatzersten Wörter beginnen mit einem Gallows (`k t p f`, auch
`cth`-artig). An anderen Zeilenanfängen sind es 8,6 %, über alle Wörter 10,2 %. Die Differenz ist
+0,78 bei einer Null-SD von 0,019, p < 0,0001 (`voynich_specific.json`).

## 3. Teilkorpora

Je 2.500 Wörter, zufällige ganze Zeilen. Zum Vergleich die größenbedingte Streuung aus
2.500-Wort-Stücken des Gesamttexts: EVA h2 2,02 ± 0,13, MSTTR 0,519 ± 0,063, Ø Länge 5,00 ± 0,21.

| Teilkorpus (EVA) | Wörter gesamt | MSTTR | Ø Länge | h1 | h2 | Starrheit | Nachbarähnl. z |
|---|---:|---:|---:|---:|---:|---:|---:|
| Currier A | 9.003 | 0,536 | 4,79 | 3,85 | 2,13 | 0,191 | −4,3 |
| Currier B | 19.215 | 0,503 | 5,16 | 3,87 | 1,98 | 0,194 | −2,7 |
| Herbal | 9.368 | 0,544 | 4,85 | 3,85 | 2,16 | 0,181 | −2,6 |
| Balneo | 5.250 | **0,432** | 4,98 | 3,81 | **1,82** | 0,212 | +0,6 |
| Rezepte | 10.166 | 0,542 | 5,20 | 3,87 | 2,01 | 0,191 | −3,0 |
| Hand 1 | 8.253 | 0,512 | 4,75 | 3,82 | 2,10 | 0,191 | −3,1 |
| Hand 2 | 8.894 | **0,436** | 4,95 | 3,85 | 1,92 | 0,205 | −0,6 |
| Hand 3 | 10.614 | 0,540 | 5,21 | 3,87 | 2,00 | 0,191 | −3,4 |

Nicht einzeln auswertbar sind Pharma (1.787 Wörter Absatztext) und Hand 4 (340 Wörter Absatztext,
der Rest steht in Kreisen und Labels).

- **Currier A gegen B:** B hat längere Wörter (+0,37 Zeichen, fast 2 SD der Größenstreuung) und
  etwas niedrigeres h2 (−0,15, gut 1 SD). Die Richtung ist bekannt, der Effekt mäßig.
- **Balneo und Hand 2:** Beide sind auffällig repetitiv, mit MSTTR etwa −1,4 SD und h2 −1,5 SD.
  Balneo ist größtenteils von Hand 2 geschrieben, beide Signale überlagern sich also.
- **Starrheit (0,18–0,21) und h1 sind in allen Teilen praktisch gleich.** Die Wortstruktur
  ist über Sektionen und Hände stabil.
- **Nachbarschaft:** Die Nachbarähnlichkeit ist in jedem Teil vorhanden außer in Balneo und Hand 2.
  Die Stichproben sind dort kleiner, die Nullstreuung ist größer.

## 4. Labels und Ringtext

- Label-Wörter (940 Tokens, 712 Typen) kommen nur zu **57 %** im Absatztext vor. Bei gleich vielen
  zufälligen Absatzwörtern wären es **85 %** (z = −25).
- Labels sind länger: 5,46 gegen 5,02 Zeichen, p < 10⁻¹³.
- Text in Kreisen und Labels hat ein etwas höheres h2 (2,18 bzw. 2,36). Bei Labels ist das wegen
  der kleinen Menge nur bedingt aussagekräftig.

Labels bilden also überwiegend ein **eigenes Vokabular**. Das ist relevant für die
Mischform-Hypothese und für die Suche nach Cribs.

## 5. Blattfolge (pre-registriert, siehe `hypotheses.md`)

- **H-001 (Fehlbindung):** nicht falsifiziert. Blattübergänge haben d = 0,165, signifikant, aber
  unter der registrierten Schwelle von 0,2. Die Kontrolle Recto/Verso liegt bei d = 0,47.
- **H-002 (datengeleitet):** Der kleine Übergangseffekt sitzt in den 9 konjugierten Öffnungen
  (d = 0,77). An den 66 umordnungsfähigen Übergängen bleibt d = 0,10 (n.s.).
- Das passt zu Davis & Layfield 2026. Es ist aber erst nach der Holdout-Validierung ein Befund.
- **Folge für sequenzielle Analysen:** Über Blattgrenzen hinweg dürfen sie keine Kontinuität
  voraussetzen. Innerhalb eines Blatts und innerhalb eines Bogens ist sie belegt.

## 6. Wo die Zahlen täuschen könnten

- **Einheitenwahl (EVA, Glyphen, Buchstaben):** h2 hängt am Alphabet. Die Glyphen-Tokenisierung hebt
  Voynich-h2 von 2,10 auf 2,41, der Abstand zu den natürlichen Sprachen bleibt aber über 0,6 bit.
  Andere Glyphendefinitionen (`ee`, `qo` als Einheit) sind noch nicht gerechnet.
- **Unsichere Wortgrenzen:** Werden Kommas zusammengezogen, ändern sich MSTTR (+0,05), Ø Länge
  (+0,4) und Nachbarschaft (z −9 → −11). Die Richtung der Befunde bleibt gleich.
- **Plug-in-Entropien sind längenabhängig.** Alle Haupttexte haben gleiche Wortzahl, die
  Zeichenzahl ist aber nicht gleich. Ein längenkorrigierter Schätzer ist für Phase 4 vorgesehen.
- **Vergleichstexte:** Zwei sind Übersetzungen, drei liegen in normalisierter Editionsschreibung
  vor, einer enthält OCR-Fehler.
- **Vereinfachte Generatoren:** Timm-Stil und Rugg sind eigene, vereinfachte Fassungen. Ihr
  Abstand zu Voynich sagt nichts über die Originalverfahren. Naibbe ist aus Greshkos Tabellen
  nachgebaut und hat **viele Freiheitsgrade**: 6 Alphabete × 23 Buchstaben × Präfix/Suffix,
  angepasst an Voynich-Wortformen. Die Nähe in den zeichenbasierten Kennzahlen ist deshalb
  teilweise eingebaut und kein unabhängiger Beleg.
- **p-Werte:** Bei Permutationstests mit 200 Ziehungen ist der kleinste mögliche Wert ≈ 0,005.
  Die z-Werte sind die aussagekräftigere Größe. Phase 4 korrigiert über alle registrierten
  Tests nach Holm.
