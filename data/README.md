# Daten und Quellen

| Datei | Quelle | Stand | Hinweis |
|---|---|---|---|
| `raw/Voynich_Manuscript.pdf` | lokale Kopie (Beinecke-Scan, Adobe Acrobat 6.0, 2006-06-19) | sha256 `4a74ebc4…f8224b` | 209 Seiten, je ein JPEG, max. 1536 px; **nicht im Git** |
| `raw/translit/ZL3b-n.txt` | https://www.voynich.nu/data/ | v3b, 13.05.2025 | Zandbergen-Landini, IVTFF 2.0, Haupttransliteration |
| `raw/translit/IT2a-n.txt` | dto. | 2a | Takahashi |
| `raw/translit/GC2a-n.txt` | dto. | 2a | Glen Claston v101 (IVTFF-Konvertierung) |
| `raw/translit/CD2a-n.txt` | dto. | 2a | Currier / D'Imperio |
| `raw/translit/FG2a-n.txt` | dto. | 2a | Friedman Study Group |
| `raw/translit/RF1b-e.txt` | dto. | 1b | Referenz-Transliteration, extended EVA |
| `raw/translit/VT0e-n.txt` | dto. | 0e | Takahashi-Variante von voynichese.com |
| `raw/translit/000_README.txt` | dto. | 24.03.2026 | nennt noch ZL3a; laut transcr.html ist 3b aktuell |
| `raw/IVTFF_format.pdf` | https://www.voynich.nu/software/ivtt/IVTFF_format.pdf | 2.0 (Feb. 2023) | Format-Spezifikation |
| `raw/iiif/manifest_2002046.json` | https://collections.library.yale.edu/manifests/2002046 | abgerufen 2026-12-02 | offizielle Folio-Labels je Bild (213 Canvases) |

| `raw/bitrans/*.bit` | https://www.voynich.nu/software/bitrans/ | abgerufen 2026-12-02 | Alphabet-Umrechnungstabellen (Curr/FSG/v101/ext. Eva → Basis-EVA) |
| (nicht im Repo) Davis, Keynote | https://ceur-ws.org/Vol-3313/keynote2.pdf | abgerufen 2026-12-02 | Beleg für die Schreiberzuordnung, siehe `results/hands_verification.md` |

Prüfsummen: `raw/translit/SHA256SUMS`, `raw/bitrans/SHA256SUMS`.

## Abgeleitete Daten (nicht im Git, mit `src/build_corpus.py` neu erzeugbar)

- `corpus.parquet`: ZL, eine Zeile pro Wort, mit Metadaten und Holdout-Flag
- `lines.parquet`: alle 7 Transliterationen, eine Zeile pro Locus (für die Konkordanz)
- `holdout.json`: **im Git**, fixiert in Commit `cb024ac`

## Seitenbilder (`pages/`, nicht im Git)

`src/extract_pages.py` exportiert die eingebetteten JPEGs **in nativer Auflösung** als PNG
(Kantenlänge max. 1536 px). Die Vorgabe "300 dpi" wurde bewusst nicht umgesetzt: Die
PDF-Seiten sind nur ca. 1,8 × 2,6 Zoll groß. Ein 300-dpi-Rendering hätte ~555 px ergeben,
also weniger als nativ, und jede höhere Auflösung interpoliert nur.
Für glyphengenaue Prüfungen gibt es die IIIF-Bilder der Beinecke (ca. 2800 × 3800 px,
über `iiif_canvas_id` in `folio_map.csv` abrufbar). Sie wurden noch nicht heruntergeladen.

## Folio-Zuordnung (`folio_map.csv`)

`src/build_folio_map.py`: PDF-Seite 1–208 = IIIF-Canvas 1–208, PDF-Seite 209 = Canvas 213
(Rückdeckel). Die Canvases 209–212 (Kopf, Schnitt, Vorderschnitt, Rücken) fehlen in der PDF.
Beleg: Die Korrelation der Seitenverhältnisse liegt bei r = 0,986, um eine Seite verschoben
bei r = 0,25. Die Canvas-Labels werden auf ZL-Seiten-IDs abgebildet.
Teilaufnahmen von Foldouts ("70v (part)") wurden per Sichtprüfung einem Panel zugeordnet.
Ergebnis: 195 high, 12 medium, 2 low (p165/p166, f90r/f90v-Panels nicht aufgelöst).
Alle 227 ZL-Seiten sind abgedeckt.

## Bilddaten (Phase 2)

- `folio_meta.schema.json` – JSON-Schema der Bildbeschreibung
- `tagging/batches.json`, `tagging/raw/p###.json` – Aufträge und Rohausgaben des Haiku-Taggers;
  `tagging/raw_rejected/` – verworfener erster b16-Lauf (Verschiebung um ein Bild)
- `folio_meta/<folio>.json` – validierte Beschreibungen je Folio (`src/validate_tagging.py`)
- `tagging/translit_jobs.json`, `translit_key.json` (Lösung mit Ködern), `translit_raw/` –
  Transliterations-Stichprobe; Ausschnitte unter `iiif_crops/` (nicht im Git, aus dem
  Beinecke-IIIF-Dienst neu ladbar mit `src/translit_check_prep.py`)

## Vergleichskorpora (Phase 3)

Bereinigte Texte unter `corpora/<code>.txt`. Den vollständigen Nachweis (URL, Edition,
Prüfsummen, Bereinigungsschritte, Vorbehalte) enthält `corpora/SOURCES.json`. Neu erzeugbar mit
`src/corpora/fetch_<code>.py` und `src/corpora/build_sources.py`. Die Rohdownloads unter
`raw/corpora/` sind nicht im Git.

| Code | Text | Entstehung | Wörter | Lizenz der Vorlage |
|---|---|---|---:|---|
| lat | Hildegard von Bingen, *Physica* (Migne PL 197) | um 1150–58 | 75.383 | gemeinfrei |
| ita | *Il libro di Sidrach* (Bartoli 1868, Gutenberg #44549) | spätes 13./frühes 14. Jh. | 94.622 | gemeinfrei |
| pro | *Libre de vicis e de vertutz*, altokzitanisch (COMETA, BnF fr. 1049) | 14. Jh. | 100.322 | CC BY 4.0 |
| gmh | Konrad von Megenberg, *Buch der Natur* (Pfeiffer 1861, Bibl. Augustana) | 1348–50 | 89.907 | Text gemeinfrei; Transkription nur nicht-kommerziell |
| ces_old | Jan Hus, *Postilla* (Erben 1866, OCR) | 1413 | 83.923 | gemeinfrei |
| heb | Maimonides, *Mishneh Torah* (Auswahl; Sefaria) | um 1170–80 | 68.617 | Text gemeinfrei; Digitalausgabe CC BY-SA |
| ara | Ibn al-Bayṭār, *al-Jāmiʿ li-mufradāt* (OpenITI) | 1240er | 72.814 | Text gemeinfrei; Digitalfassung CC BY-NC-SA 4.0 |
| lat_abbr | CREMMA Medii Aevi, 13 Handschriften, Abkürzungen erhalten (MUFI) | Hss. 12.–15. Jh. | 42.986 | CC BY 4.0 |
| lat_ger_mac | *Erlauer Spiele*, lateinisch-deutsch, Kärnten (Kummer 1882, OCR) | Hs. 15. Jh. | 22.217 | gemeinfrei |
| yid_old | Altjiddisch, hebr. Schrift: *Chad Gadya* (15. Jh.) + Purimspiel (1697), nach Frakes 2004 (yi.wikisource) | überwiegend 1697 | 10.027 | Texte gemeinfrei; Edition urheberrechtlich, nur Forschung |
| ita_north | *Libro per cuoco*, altvenezianisch (Frati 1899, Gloning) | spätes 14./15. Jh. | 13.215 | Text gemeinfrei; Digitalfassung nur nicht-kommerziell |
| bar_early | Hans Schiltberger, *Reisebuch* (Langmantel 1885, de.wikisource) | um 1427–30 | 37.297 | Text gemeinfrei; Transkription CC BY-SA |
| san_verse | *Mahābhārata*, Bhīṣmaparvan (mit Bhagavadgītā), Pune-Edition, GRETIL IAST, Halbvers je Zeile | 3. Jh. v.–4. Jh. n. Chr. | 62.876 | E-Text © BORI 1999, nur Forschung |
| lat_form | *Psalterium majus B. M. V.* (la.wikisource), ein Vers je Zeile | 13. Jh. | 9.405 | Text gemeinfrei; Transkription CC BY-SA |
| ger_form | Liederbuch der Clara Hätzlerin, Auswahl (Haltaus 1840, Bibl. Augustana), ein Vers je Zeile | Augsburg 1471 | 15.503 | Text gemeinfrei; Transkription nur nicht-kommerziell |
| ita_verse | Florentiner Cantari, Ottaverime (Levi, *Fiore di leggende*, 1914; it.wikisource), ein Vers je Zeile | 14. Jh. | 36.549 | Text gemeinfrei; Transkription CC BY-SA |
| vie_verse | Nguyễn Du, *Truyện Kiều* (vi.wikisource), ein Vers je Zeile | um 1805–20 | 22.778 | Text gemeinfrei; Transkription CC BY-SA |
| cmn_pinyin | *Sanguo yanyi* Kap. 1–6 (zh.wikisource), in Pinyin mit Tonziffer (pypinyin) | 14./17. Jh. | 23.725 | Text gemeinfrei; Transkription CC BY-SA |

**Vorbehalte:**
- Italienisch und Okzitanisch sind Übersetzungen aus dem Französischen.
- Lat, gmh und heb liegen in normalisierter Editionsschreibung vor.
- Ces_old und lat_ger_mac enthalten OCR-Fehler.
- Die Korpora aus Iteration 5 (lat_ger_mac, yid_old, ita_north, bar_early) weichen von der
  Registrierung in H-090 ab: Spiel statt Rezepttext, und das Altjiddische stammt überwiegend aus 1697.
- san_verse (Iteration 6) dient nur dem Vergleich des Mechanismus (geschriebenes Sandhi). Die
  Wortabstände sind editorisch, Handschriften schreiben durchgehend.
- lat_abbr besteht aus Seitenproben, nicht aus fortlaufendem Text. Am Zeilenende getrennte Wörter
  sind nicht zusammengefügt.
- Die Wortnormalisierung (`synth.normalise_word`) behält Buchstaben, Kombinationszeichen,
  MUFI-Private-Use-Zeichen und ⁊.
- **Nutzung nur für Forschung.** Die NC- und SA-Lizenzen (ara, gmh, heb) verbieten eine
  kommerzielle Weitergabe.

- `raw/timm/sample/generated_text.txt`: von Timm & Schinner veröffentlichter Beispieltext ihres Selbstzitat-Verfahrens (Repository `TorstenTimm/SelfCitationTextgenerator`, MIT-Lizenz), abgerufen 2026-12-03; nur als Daten verwendet (H-220).
