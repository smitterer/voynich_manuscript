# Voynich-Manuskript (Beinecke MS 408) – Abschlussbericht

Stand 2026-12-03. Repository `~/dev/voynich`, nur lokal. Alle Zahlen sind aus `src/` reproduzierbar.
Jede Hypothese steht mit Anmeldung und Ergebnis in `hypotheses.md` (63 Stück). Der gewachsene
Verlaufsbericht der Iterationen 1–17 liegt unverändert in `results/REPORT_verlauf.md`.

## 1. Ergebnis in Kürze

- **Keine Entschlüsselung und kein Ansatz für eine.** Das Projekt sollte Hypothesen prüfen und
  ausschließen. Das hat es getan.
- **Das Wichtigste, was repliziert wurde** (in der Forschung bekannt, hier unabhängig nachgemessen):
  - Der Zeichenvorrat ist gewöhnlich, die **Reihenfolge der Zeichen im Wort** aber viel strenger als
    in jeder mehrsilbigen Sprache. Daher die niedrige Entropie.
  - Das Ende eines Worts sagt den Anfang des nächsten vorher, am stärksten `-y` vor `q-`, in Currier B
    doppelt so stark wie in A.
  - Das Kopierverfahren von Timm & Schinner erzeugt diese Kopplung in seinem veröffentlichten
    Beispieltext nicht.
- **Was neu ist** (jeweils vorab angemeldet und am zurückgehaltenen Prüfteil bestätigt):
  1. **Die `q`-Form hängt vom Vorgängerwort ab.** Bei gleichem Wortrest (`okedy`/`qokedy`) steht die
     `q`-Form nach einem Wort auf `-y` in 67 % der Fälle, sonst in 21 %.
  2. **Die Zeichenregeln des Wortinneren gelten über die Wortlücke weiter.** Voynichs Lücken
     verhalten sich wie Trennstellen innerhalb größerer Einheiten, nicht wie gewöhnliche Wortgrenzen.
  3. **Die Kopplung ist keine Folge der Lage in der Zeile.** Dieser Einwand galt in der Literatur als
     offen.
  4. **Die `q`-Wahl wirkt kaum über den Zeilenumbruch.**
  5. **Die Lücken sind instabil.** Dieselbe Zeichenfolge steht einmal mit und einmal ohne Lücke, etwa
     doppelt so oft wie in echten lateinischen Handschriften. Die Schwankung ist wirklich geschrieben
     und kein Erzeugnis der Transkription.
- **Folge:** Die „Wörter“ der Transliterationen sind keine festen Einheiten wie Wörter einer Sprache.
  Vergleiche auf Wortebene (Wortlängen, Worthäufigkeiten, Beschriftungen) stehen deshalb unter
  Vorbehalt, auch die frühen dieses Projekts.
- **Offen:** ob die Lücken Schreibgewohnheit sind oder ob der Wortschatz aus frei zusammentretenden
  Teilen besteht; und welches System strenge Ordnung im Wort mit Abhängigkeit über die Lücke
  verbindet. Kein getestetes System leistet beides, weder Sprache noch Chiffre noch Kopierverfahren.

## 2. Daten und Vorgehen

- **Text:** Transliteration ZL3b-n (Zandbergen-Landini), eigener IVTFF-Parser. 39.026 Wörter,
  227 Seiten, 101 Blätter, mit Abschnitt, Currier-Sprache, Schreiberhand (Davis) und Textart.
- **Prüfteil (Holdout):** 18 Blätter, 17 % der Wörter, geschichtet gezogen und vor jeder Kennzahl
  festgeschrieben. Er wurde nur zur Bestätigung angemeldeter Hypothesen gelesen.
- **Weitere Transliterationen:** Takahashi (IT) und Claston (GC) als unabhängige Lesungen.
  Zeichenabweichung zwischen Transkribenten 1,5–3,8 %.
- **Vergleichstexte:** 22 Korpora, darunter acht mittelalterliche Prosatexte, Verse (Latein, Italienisch,
  Deutsch, Sanskrit, Vietnamesisch), echte lateinische Handschriften mit Abkürzungen, Hawaiianisch,
  Mandarin in Pinyin. Dazu der von Timm & Schinner veröffentlichte Text ihres Kopierverfahrens.
  Quellen und Lizenzen in `data/README.md` und `data/corpora/SOURCES.json`.
- **Regeln:** Jede Hypothese wird vor ihrem Test in `hypotheses.md` committet. Jede Aussage braucht
  ein Nullmodell. Online-„Entschlüsselungen“ zählen als Daten, nicht als Quellen.
- **Zwei Arbeitsweisen, nacheinander:**
  - Iterationen 1–17: ausgedachte Systeme (Sprachen, Chiffren, Schriften, Generatoren) gegen
    Summenkennzahlen prüfen. Ergebnis: viele Ausschlüsse, wenig Einsicht (Abschnitt 6).
  - Danach „Anatomie vor Kandidaten“: die gesicherte Auffälligkeit zerlegen, daraus wenige konkrete
    Hypothesen bilden, Kennzahlen vorab an bekannten Texten eichen, am Prüfteil bestätigen. Daraus
    stammen alle neuen Befunde.

## 3. Was repliziert wurde

Diese Befunde sind publiziert (`results/literature_check.md`; Quellen dort nicht nachgeprüft). Das
Projekt hat sie unabhängig hergeleitet.

| Befund | Dieses Projekt | Literatur |
|---|---|---|
| Zeichenvorrat gewöhnlich (h1), bedingte Entropie niedrig (h2) | h1 3,87, h2 2,10; Latein 4,02 / 3,24 | Lindemann & Bowern 2020: h2 unter allen 316 Vergleichstexten |
| Ursache ist die Reihenfolge im Wort | Mischen der Zeichen im Wort hebt h2 um 1,52 bit, in Sprachen um 0,4–1,0 | Lindemann & Bowern; Zattera 2022 (Slot-Grammatik) |
| Tonale, silbenarme Sprachen in Lateinschrift liegen am nächsten | Pinyin h2 2,17; Hawaiianisch 2,59 | Lindemann & Bowern; Bowern & Lindemann 2021 |
| Wortende sagt nächsten Wortanfang vorher | 0,17 bit; A 0,11, B 0,22; fast die Hälfte `y`→`q` | Currier 1976; Smith & Ponzi 2019; Rozanova & Temerev 2026: 0,197; A 0,137, B 0,248 |
| Timm-Generator erzeugt die Kopplung nicht | 0,011 bit im veröffentlichten Beispieltext | Rozanova & Temerev 2026: 0,006–0,009 |
| Wortform hängt von der Lage in der Zeile ab; Absatz-Erstzeilen `p`/`f`-reich | bestätigt am Prüfteil (H-065, H-066) | Feaster 2022; Bowern & Lindemann 2021 |
| Wörter ähneln denen der Zeile darüber | bestätigt am Prüfteil (H-064) | Timm 2014/2016 |

Robustheit: h2, Reihenfolge-Gewinn, Positionsbindung und Zeilengebundenheit bestehen auch auf den
Transliterationen von Takahashi und Claston (H-190). Die Kopplung an der Wortlücke schwankt dort
zwischen 0,159 und 0,207, weil die Transkribenten Lücken verschieden setzen.

## 4. Was neu ist

Alle fünf Befunde wurden am Hauptteil gefunden, vor dem Blick auf den Prüfteil angemeldet und dort
bestätigt.

### 4.1 Die `q`-Form hängt vom Vorgängerwort ab (H-230)
Für 69 Wortformen, die mit und ohne `q` am Anfang vorkommen:

| Teil | `q`-Form nach `-y` | `q`-Form sonst |
|---|---:|---:|
| Prüfteil gesamt | 67 % (486 von 728) | 21 % (133 von 634) |
| Prüfteil, Currier B | 71 % | 22 % |
| Prüfteil, Currier A | 44 % | 21 % |
| Timm-Text | 31 % | 35 % |

27 von 29 Wortformen gehen im Prüfteil in dieselbe Richtung. Das ist mehr als „`y` und `q` stehen oft
nebeneinander“: Die **Wahl zwischen zwei Formen desselben Worts** richtet sich nach dem Nachbarn. Im
Text des Kopierverfahrens fehlt das.

Am Hauptteil zeigen weitere Wechsel dasselbe Muster (nicht am Prüfteil bestätigt): `ol`/`or` richtet
sich nach dem Anfang des Folgeworts, `aiin`/`daiin` nach dem Ende des Vorgängers.

### 4.2 Die Zeichenregeln gelten über die Lücke weiter (H-231)
Kennzahl C: Stimmen die Vorlieben von Zeichenpaaren über die Lücke mit denen im Wortinneren überein?
Vorab geeicht:

| Text | C |
|---|---:|
| echte Wortgrenzen (sechs von acht Sprachen) | ≤ 0,12 |
| Trennstellen im Wort (Silbentrennung) | 0,27–0,52 |
| Sanskrit mit geschriebenem Sandhi | 0,50 |
| Timm-Text | 0,08 |
| **Voynich, Prüfteil** | **0,44–0,50** (A 0,49–0,52; B 0,44–0,56) |

Die Eichung hat zwei Ausnahmen (Okzitanisch liegt als Wort hoch, Venezianisch als Silbe niedrig).

### 4.3 Die Kopplung ist kein Lage-Effekt (H-233)
Hält das Nullmodell die Position jedes Worts in der Zeile fest, bleibt die Kopplung im Prüfteil
unverändert: 0,204 gegen 0,194 bit. Sie wirkt außerdem nur auf das direkt folgende Wort; beim
übernächsten ist sie null.

### 4.4 Die `q`-Wahl wirkt kaum über den Zeilenumbruch (H-232)
In der Zeile beträgt der Unterschied „nach `-y`“ gegen „sonst“ 0,38–0,46. Am Zeilenanfang, bezogen auf
das letzte Wort der Zeile darüber, sind es 0,07 (95-%-Bereich −0,01 bis 0,15; 623 Fälle). „Viel
schwächer“ ist belegt, „verschwunden“ nicht.

### 4.5 Die Lücken sind instabil (H-240, H-241)
Wenn dieselbe Folge aus sechs Zeichen mehrfach vorkommt: Wie oft steht an einer Fuge einmal eine
Lücke und einmal keine?

| Text (gleiche Textmenge) | instabile Fugen |
|---|---:|
| Voynich, Prüfteil | 26–33 % |
| echte lateinische Handschriften | 14 % |
| edierte Texte, sechs Sprachen | 3–7 % |

- Die Schwankung steht auf der Seite: Wo ZL eine sichere Lücke liest, lesen Takahashi und Claston sie
  zu über 99 % ebenfalls.
- Die Kennzahl ist empfindlich für Lesefehler. Nur mit Fugen, an denen alle drei Lesungen
  übereinstimmen, bleiben am Hauptteil 30 % statt 46 %. Etwa ein Drittel ist Leseunsicherheit.
- Die Fuge `y|q` ist stabil; instabil sind vor allem `l|ch`, `l|k`, `o|l`, `l|o`, `l|d`.

### 4.6 Beschreibend: die Schreiberhände einzeln
Alle Effekte treten bei den Händen 1, 2 und 3 einzeln auf (Hauptteil; für 4 und 5 reicht der Text
nicht). Die Stärke der Kopplung folgt dem Schreiber, nicht dem Abschnitt: Im Kräuterteil hat Hand 1
0,10 und Hand 2 0,21. Hand und Currier-Sprache sind dabei nicht trennbar.

## 5. Was ausgeschlossen ist – und wie weit das trägt

Die Ausschlüsse der Iterationen 1–17 beruhen auf Summenkennzahlen. Belastbar sind die mit großem
Abstand und klarer Ursache:

| Erklärung | Woran sie scheitert | Reichweite |
|---|---|---|
| Mehrsilbige Sprache in Buchstabenschrift, auch einfach substituiert (12 Texte) | h2 2,4–3,6 statt 2,1; Abstand 11–32σ am Prüfteil | gilt **nicht** für Hawaiianisch und nicht für Tonsprachen in Lautschrift |
| Homophone Substitution | h2 4,0–5,9 | belastbar |
| Verbose Cipher mit fester Zuordnung | Wortlängen streuen zu breit | belastbar |
| Chiffren mit Tabelle je Wort oder Silbe (Naibbe, Codebuch, Silbe = Wort) | keine Kopplung über die Lücke | belastbar; für Naibbe in der Bauart von Greshko |
| Anagramm, Umstellen der Buchstaben in fester Ordnung | h2 bleibt hoch, Kopplung fehlt | belastbar |
| Vergröberte Lautschrift mit Positionsformen | senkt den Zeichenvorrat, der bei Voynich nicht klein ist | belastbar |
| Silben mehrsilbiger Sprachen als getrennte Wörter | keine Ordnung im Wort (Gewinn 0,4–0,7 statt 1,5) | belastbar |
| Einsilbige Tonsprache in Lautschrift (Pinyin) | keine Kopplung über die Lücke (0,003), Wörter zu einheitlich | für Mandarin; h2 und Ordnung **passen** |
| Kopierverfahren von Timm & Schinner | keine Kopplung, keine `q`-Wahl, Nachbarn doppelt so ähnlich | für den einen veröffentlichten Beispieltext |

Nicht ausgeschlossen, weil nicht entscheidbar oder nicht getestet: ein Abkürzungssystem, eine
Kunstsprache, Chiffren mit Zustand, bedeutungslose Verfahren anderer Bauart, das Timm-Verfahren mit
anderen Einstellungen.

**Zwei Dinge, die gegen gängige Argumente sprechen:**
- Die Zeilengebundenheit ist kein Argument gegen Sprache. Verse zeigen sie ebenso; Sanskrit mit Sandhi
  zeigt Kopplung und Abbruch am Versende stärker als Voynich (H-081, H-101, H-102).
- Die Ähnlichkeit zum Wort direkt darüber ist kein Beleg für Kopieren. Deutsche, italienische und
  vietnamesische Verse zeigen sie genauso oder stärker.

## 6. Wo wir uns selbst getäuscht haben könnten

### 6.1 Was tatsächlich passiert ist

| Wo | Was es zunächst schien | Was es war |
|---|---|---|
| Phase 3–4 | stärkster Befund: Nachbarwörter ähnlicher als zufällig, schließt sechs Familien aus | Wortlängen-Effekt; unter längenerhaltendem Nullmodell und am Prüfteil weg, zurückgenommen |
| H-042 | Beschriftungen an Bildtyp gebunden (p = 0,0006) | Seiteneffekt; seitenübergreifend null |
| Phase 2 | KI-Prüfung der Transliteration: „keine Abweichung“ | Haiku erkennt 0 % eingeschleuster Fehler; Opus liest blind 19 % der Zeichen falsch |
| H-010 | „natürliche Sprache über h2 ausgeschlossen“ | gilt nicht für Hawaiianisch (H-082) und Pinyin (H-180) |
| Iteration 3–5 | Zeilengebundenheit spricht gegen Sprache | Verse und Sandhi zeigen sie auch |
| H-120 | Silbenschrift trifft h2 und Ordnung im Wort | eingebaut über die übernommenen Voynich-Zeichenfolgen (H-200) |
| Iteration 5–17 | Kriterium „alle fünf Kennzahlen innerhalb von 3σ“ | lehnt auch Voynich gegen sich selbst ab: h2 schwankt zwischen Händen und Abschnitten von 1,79 bis 2,12, das σ war 0,014 |
| Iteration 3–17 | die Kopplung als **eine** Zahl (0,17) | Gemisch aus `q`-Wahl, fortlaufenden Zeichenregeln und unsicheren Lücken |
| Iteration 3–17 | vieles als eigener Befund behandelt | war publiziert; ein Literaturabgleich zu Beginn hätte es gezeigt |
| H-130, H-150 | „knapp falsifiziert“ an der Schwelle 0,144 | die Schwelle hängt an der Transliteration (0,159–0,207); nicht entscheidbar |
| H-240 | Lücken-Instabilität 31–44 % | ein Drittel davon Leseunsicherheit; auf übereinstimmenden Fugen 30 % |
| H-170, H-221, senkrechte Ähnlichkeit | Kennzahl sollte Sprache von Nicht-Sprache trennen | trennte an bekannten Texten nicht; nicht gewertet |

**Muster:** Große Effekte gegen ein naives Nullmodell sind geschrumpft oder verschwunden, sobald das
Nullmodell strenger wurde oder der Prüfteil ins Spiel kam. Gehalten haben konkrete, eng gefasste
Aussagen mit vorab geeichter Kennzahl.

### 6.2 Freiheitsgrade
- **Zeichendefinition:** drei Definitionen, zwei Regeln für unsichere Lücken. Ausschlüsse gelten nur,
  wenn sie in allen sechs Varianten halten; ungeprüfte Definitionen sind damit nicht abgedeckt.
- **Vergleichstexte:** 22 Korpora nach Verfügbarkeit gewählt; mehrere weichen von der angemeldeten
  Wunschliste ab (Datum, Gattung, Texterkennung). Die Abweichungen stehen bei jedem Ergebnis.
- **Generatoren:** eigene Vereinfachungen sind keine Tests der Originalverfahren. Das gilt für
  H-050, H-051 und H-211.
- **Explorative Suche:** Die neuen Befunde stammen aus einer Durchsicht vieler Zeichenpaare und
  Formwechsel. Gewertet ist nur, was danach am Prüfteil bestand.

### 6.3 Mehrfachtests und Abnutzung des Prüfteils
- 63 Hypothesen, Korrektur für Mehrfachtests nur innerhalb zusammengehöriger Gruppen. Die tragenden
  Ergebnisse haben Abstände, die eine globale Korrektur überstehen (H-230: 67 % gegen 21 % bei 1.362
  Fällen). Knappe Ergebnisse tun das nicht und sind als knapp markiert.
- Der Prüfteil wurde über 20-mal gelesen. Er ist kein unberührter Datensatz mehr. Für weitere
  Bestätigungen wäre eine neue, unabhängige Transliteration der sauberere Maßstab.

### 6.4 Transliteration
- Alle Befunde beruhen auf Lesungen von Menschen. An den schwankenden Fugen stimmen drei unabhängige
  Lesungen bei sicheren Lücken zu über 99 % überein, bei „keine Lücke“ zu 88–97 %.
- Die Breite der Lücken auf den Seitenbildern wurde nicht gemessen. Sie könnte entscheiden, ob
  „getrennt“ und „zusammen“ zwei klare Zustände sind oder fließend ineinander übergehen.

### 6.5 Was die neuen Befunde nicht zeigen
- Sie entscheiden **nicht** zwischen Sprache und Nicht-Sprache. Formwechsel nach dem Nachbarwort
  kennen Sprachen (Sandhi, Anlautwechsel) und Schreibgewohnheiten gleichermaßen.
- Der Vergleich mit dem Kopierverfahren beruht auf einem einzigen veröffentlichten Text.
- Die Eichung der Kennzahl C hat zwei Ausnahmen unter acht Sprachen.

## 7. Was offen bleibt

1. **Sind die Lücken Schreibgewohnheit oder Teil eines zusammensetzbaren Wortschatzes?** Aus dem Text
   allein vermutlich nicht entscheidbar; der Timm-Text zeigt, dass ein zusammensetzbarer Wortschatz
   dieselbe Instabilität erzeugt. Entscheiden könnte die Lückenbreite auf den Seitenbildern.
2. **Welches System verbindet strenge Ordnung im Wort mit Abhängigkeit über die Lücke?** Gescheitert
   sind alle getesteten Formen; Anforderungen in `hypotheses.md` („Stand nach Iteration 16“).
3. **Die Schreiber 4 und 5** und die Trennung von Hand, Abschnitt und Currier-Sprache.
4. **Das Timm-Verfahren mit anderen Einstellungen** der Folgeregel. Dazu müsste das vorkompilierte
   Programm der Autoren ausgeführt werden; das ist bewusst nicht geschehen.
5. **Abkürzungssystem:** der einzige nie ausgeschlossene Klartext-Kandidat; bräuchte einen zweiten,
   ungesehenen Korpus mit erhaltenen Abkürzungen.

## 8. Verbrauch

| Posten | Modell | Tokens (ca.) | Kosten zum API-Preis (ca.) |
|---|---|---:|---:|
| Bildbeschreibung, 204 Seiten | Haiku 5.5 | 2,2 Mio. | < 1 US-$ |
| Zeilenprüfung mit eingeschleusten Fehlern | Haiku / Sonnet / Opus 5.5 | 1,5 Mio. | 4–5 US-$ |
| Hypothesengenerator | Fable 5.2 | 0,16 Mio. | 2–4 US-$ |
| Korpusbeschaffung, Iterationen 3–5 | Opus 5.5 | ca. 0,9 Mio. | 4–7 US-$ |
| Korpusbeschaffung, Iterationen 10–11 | Opus 5.5 | 0,33 Mio. | 3,5–5 US-$ |
| Literaturabgleich | Opus 5.5 | 0,17 Mio. | 2–3 US-$ |
| Alle Rechnungen (Permutationen, Bootstraps) | lokal | – | – |

Seit der Freigabe von 40 US-$ sind etwa 8 US-$ verbraucht (die letzten beiden Agentenposten).

## 9. Wegweiser

| Was | Wo |
|---|---|
| Alle Hypothesen mit Anmeldung und Ergebnis | `hypotheses.md` |
| Verlauf der Iterationen 1–17, ausführlich | `results/REPORT_verlauf.md` |
| Literaturabgleich | `results/literature_check.md` |
| Zerlegung der Kopplung | `src/anatomy_boundary.py`, `anatomy_q.py`, `anatomy_alternations.py`, `anatomy_leak.py` |
| Lücken | `src/anatomy_gaps.py`, `anatomy_consensus.py`, `test_h241.py` |
| Tests der neuen Befunde | `results/h230.json` bis `h241.json` |
| Korpus, Prüfteil, Vergleichstexte | `data/README.md`, `data/holdout.json`, `data/corpora/SOURCES.json` |
| Frühe Phasen (Korpus, Bilder, Grundstatistik) | `results/phase1_corpus.md`, `phase2_folio_meta.md`, `baseline_report.md` |
