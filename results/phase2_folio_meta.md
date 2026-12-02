# Phase 2 – Bilddaten (Haiku-Subagenten)

Stand 2026-12-02. Detailtabellen: `results/phase2_tagging_eval.md`,
`results/phase2_translit_spotcheck.md`.

## Was gelaufen ist

| Lauf | Agenten | Bilder / Zeilen | Tokens (Haiku, Summe) |
|---|---:|---:|---:|
| Folio-Tagger (Pilot + 20 Batches) | 21 | 204 Bilder | ≈ 2,1 Mio. |
| b16-Wiederholung (siehe unten) | 1 | 10 Bilder | ≈ 0,1 Mio. |
| Transliterations-Stichprobe | 3 | 15 Folios, 60 Zeilen, 120 Ausschnitte | ≈ 0,6 Mio. |

Zum API-Preis von Haiku 5.5 ($0.10 / $0.50 pro Mio. Tokens) sind das zusammen deutlich unter 1 US-$,
weil der Großteil aus dem Cache kommt. Die Schätzung vorab lag bei unter 2 US-$.

Agenten-Definitionen: `.claude/agents/folio-tagger.md` und `translit-checker.md`, beide `model: haiku`.
In dieser Sitzung liefen sie als Haiku-Agenten mit wörtlich derselben Anweisung, weil
Agenten-Dateien erst beim Sitzungsstart geladen werden. Validiert wird gegen
`data/folio_meta.schema.json` mit `src/validate_tagging.py`.

## Ergebnis: `data/folio_meta/<folio>.json`

226 Folio-Dateien und 228 Beobachtungen; f101v wurde zweimal fotografiert. Pro Panel enthalten:
- Sektion
- Illustration: Pflanze (Wurzel-, Blatt-, Blütentyp, Farben), Astro (Kreise, Zeichen, Figuren,
  Sterne), Balneo (Figuren, Becken, Röhren), Pharma (Gefäße, Pflanzenteile)
- Textmenge, Labelpositionen, Auffälligkeiten

Fehlende Panels:
- **f90v1:** hat kein eigenes Bild.
- **f90r1/f90r2:** Die Beschreibung von p165 ist nicht übernommen. Die Seite trägt die Nummer
  90, aber ihre Pflanze kommt in keinem Panel von p164 vor. Welches Panel sie zeigt, ist offen.

## Wie zuverlässig ist der Tagger?

| Prüfung | Ergebnis |
|---|---|
| Sektion (blind) gegen ZL `$I` | **93,9 %** (214/228). Hauptfehler: 8 von 17 Pharma-Panels als „herbal“, das sind die Pharma-Foldouts mit ganzen Pflanzen |
| Tierkreiszeichen gegen ZL-Kommentar | 3/12 richtig, 7 „unclear“, 2 „none“ (Zwillinge und Jungfrau, Menschenfiguren statt Tier), **0 falsche Zeichen** |
| Stichproben-Audit durch Opus, 16 Zufallsseiten, Bild gegen Beschreibung | 16/16 inhaltlich passend |
| Gedruckte Folionummer im Bild gegen erwartetes Blatt | 96 Seiten mit notierter Nummer. Abweichungen nur auf Versos, wo keine Folionummer steht, und in b16 |
| Labels | Nur 45 Panels mit ≥1 Label, insgesamt 163. Auf der Gesamtansicht übersieht Haiku die meisten Labels (Zodiak-Seite: 2 statt ~30) |

**Zwischenfall b16:** Der erste b16-Agent hat ab p160 Beschreibungen um ein Bild verschoben
abgelegt. Beispiel: „p163“ beschrieb das Dreifach-Foldout p164. Entdeckt wurde das durch den Abgleich
mit den Seitenverhältnissen und der Folionummer. Der Lauf wurde verworfen (`data/tagging/raw_rejected/`)
und mit strikt abwechselndem Lesen und Schreiben wiederholt. Der Audit zeigt bei den
übrigen Batches keine Verschiebung.

**Folgerung für Phase 4:** Für den Abgleich Label ↔ Illustration sind die **ZL-Locus-Typen**
die belastbare Grundlage, nicht die Haiku-Labels. ZL ordnet jedes Label einem Bildelement zu.
Labels nach Locus-Typ, in Loci:
- Lz Zodiak-Element: 299
- L0 ohne klaren Bezug: 297
- Lf Pflanzenfragment, Pharma: 194
- Ls Stern: 76
- Ln Nymphe: 63
- Lt Röhre/Becken: 47
- Lc Gefäß: 40
- La Astro-Element: 7
- Lp Pflanze: 3
- Lx Fremdschrift: 3

Haiku-Felder wie Wurzel-, Blatt- und Blütentyp sind als grobe Bildmerkmale nutzbar. Ihre
Zuverlässigkeit ist aber nur indirekt belegt, über Sektion und Audit, nicht feldweise.

## Transliterations-Stichprobe: negatives Ergebnis

Prüfung von 45 echten Zeilen und 15 Köderzeilen, bei denen ein Wort ersetzt war, gegen
IIIF-Ausschnitte in voller Auflösung:

| | n | Abweichung gemeldet | „passt“ | nicht beurteilbar |
|---|---:|---:|---:|---:|
| Köder | 15 | 0 | 2 | 13 |
| echt | 45 | 0 | 2 | 43 |

**Trefferquote 0 %.** Haiku kann Zeilen nicht verorten und Wortformen nicht vergleichen.
Zwei Köder hat es sogar als „passt“ durchgewunken. Ohne Positivkontrolle hätte „keine
Abweichung gefunden“ wie eine Bestätigung der Transliteration ausgesehen.
Die Transliterationsunsicherheit ist deshalb weiter nur über die Konkordanz der sieben
Fassungen aus Phase 1 belegt: Zeichenfehlerrate 1,5–3,8 %, je Zeichen ausgewiesen.

## Nachtest mit Sonnet 5.5 (3 Folios, gleiche Aufträge und Köder)

Folios f2r, f52r, f107v: 9 echte Zeilen und 3 Köder. Details in
`results/phase2_translit_spotcheck_sonnet.md`.

| Modell | Köder erkannt | Köder als „passt“ | echte Zeilen „passt“ | Fehlalarme | nicht beurteilbar |
|---|---:|---:|---:|---:|---:|
| Haiku 5.5 | 0/3 | 1 | 0/9 | 0 | 11/12 |
| Sonnet 5.5 | **1/3, Wortposition richtig** | 1 | 6/9 | 0 | 4/12 |

- Sonnet verortet Zeilen auf locker beschriebenen Kräuterseiten. Auf f2r hat es den Köder an
  Wortposition 5 gefunden und die Bildform richtig beschrieben: „ch/cth-artiges Wort mit y am
  Ende“, das Original ist `ckholsy`.
- Auf der dichten Rezeptseite f107v fand es 3 von 4 Zeilen nicht.
- Ein Köder mit ähnlicher Form (`cheey` → `chol`) ging als „passt“ durch.
- Bei 3 Ködern ist die Trefferquote statistisch kaum bestimmt: 33 %, 95-%-Intervall etwa
  1–91 %. Belastbar ist nur: Sonnet kann den Abgleich prinzipiell, Haiku nicht.
- Protokollabweichung: Sonnet hat seine Dateien mit Bash statt mit Write geschrieben, entgegen
  der Anweisung. Inhaltlich ohne Folgen, aber vermerkt.

Verbrauch: ≈ 0,15 Mio. Sonnet-Tokens, zum API-Preis etwa 0,2–0,4 US-$.

## Nachtest mit Opus 5.5 (6 Folios: die 3 von Sonnet + f8r, f23r, f41r)

Details in `results/phase2_translit_spotcheck_opus.md`.

**Designfehler entdeckt:** Im Auftragssatz v1 (`data/tagging/translit_jobs_v1_leaky.json`) stand
auf 6 von 15 Folios der Original-Wortlaut einer Köderzeile im Kontextfeld (`line_before` /
`line_after`) einer anderen Zielzeile. Ein Köder ließ sich dort also ohne Bild aufdecken.
Opus hat bei f8r ausdrücklich darauf verwiesen. Behoben in `src/translit_check_prep.py` (v2):
Die Kontextfelder zeigen jetzt die Köderfassung, Köder und Lösung bleiben unverändert.
Die Haiku- und Sonnet-Werte sind davon nicht betroffen. Haiku fand ohnehin keinen Köder, die
Sonnet-Folios hatten kein Leck.

| Modell | Folios | Köder ohne Leck erkannt (Position richtig) | Fehlalarme auf echten Zeilen | echte Zeilen „passt“ | nicht beurteilbar |
|---|---:|---:|---:|---:|---:|
| Haiku 5.5 | 15 | 0/9 | 0/45 | 2/45 | 56/60 |
| Sonnet 5.5 | 3 | 1/3 (1) | 0/9 | 6/9 | 4/12 |
| Opus 5.5 | 6 | **3/5 (3)** | **0/18** | 18/18 | 0/24 |

f8r hat Opus ebenfalls erkannt, wegen des Lecks zählt der Treffer hier nicht.

- Opus findet jede Zeile, auch auf der dichten Rezeptseite f107v, und meldet keinen Fehlalarm.
  Jeder erkannte Köder kam mit der richtigen Wortposition und einer zutreffenden Formbeschreibung.
- **Anker-Effekt:** Beide verpassten Köder hat Opus in seiner Lesung *bestätigt*. Bei f23r steht
  „lkaiin“ in seiner Wiedergabe, also genau das eingesetzte Wort, bei f41r „kechy“. Wer die Vorlage
  sieht, liest sie ins Bild hinein.
- Trefferquote 3/5 = 60 %, das 95-%-Intervall liegt etwa bei 15–95 %. Belastbar ist die
  Rangfolge Opus > Sonnet > Haiku, nicht die genaue Rate.

**Folgerung für Phase 4:** Bildprüfungen einzelner Wörter, an denen ein Befund hängt, sind mit
Opus machbar. Sie müssen aber **blind** laufen: Das Modell bekommt die Bildstelle ohne die
ZL-Lesung, schreibt das Wort selbst, und erst danach wird verglichen. So entfällt der
Anker-Effekt. Verbrauch dieses Tests: ≈ 0,2 Mio. Opus-Tokens, etwa 1 US-$.

## Blind-Transkription mit Opus (alle 15 Folios, 45 Zeilen)

Protokoll: `.claude/agents/word-verifier.md` (Modell `opus`). Opus sieht die Bildstelle und die
Nachbarzeilen, aber nie die Lesung der Zielzeile. Ist eine Nachbarzeile selbst Zielzeile, bleibt
ihr Kontext leer. Auswertung: `src/eval_blind_check.py`, Ergebnis in `results/phase2_blind_opus.md`.

| Lesung | Zeichenfehlerrate gegen ZL |
|---|---|
| Opus blind (erste Option) | **19,1 %** (Median 16 %) |
| Opus blind (beste Option bei Alternativen, optimistisch) | 16,3 % |
| IT / GC / RF (menschlich, dieselben Zeilen) | 1,4 % / 2,0 % / 1,0 % |

Opus hat alle 45 Zeilen gefunden. Die Wortzahl stimmt in 89 % der Zeilen mit ZL überein.
Opus' eigene Konfidenz ist informativ: Zeilen mit „medium“ haben 10 % Fehler, Zeilen mit „low“ 21 %.
Opus selbst nennt als Grenzen `k`/`t`, `r`/`l` am Wortende, die Zahl der Minims und `e`/`ch`.

**Festlegung für Phase 4:** Opus liest blind etwa zehnmal ungenauer als menschliche Transkribenten.
Als Schiedsrichter auf Glyphenebene scheidet es damit aus. Transliterationsunsicherheit wird über die
Varianz zwischen den Transkriptionen gemessen (ZL gegen IT, GC, RF). Opus dient nur für grobe
Prüfungen wie Wortzahl und Wortgrenzen sowie dafür, Stellen für eine Sichtprüfung vorzuschlagen.
Verbrauch: ≈ 0,52 Mio. Opus-Tokens, etwa 2–3 US-$.
