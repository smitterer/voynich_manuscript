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

(werden hier mit Quelle, Edition, Lizenz und Prüfsumme eingetragen)
