# Literaturabgleich (2026-12-03)

Recherche-Agent (Opus 5.5, ca. 0,17 Mio. Tokens). Die Angaben stammen aus dessen Bericht; vollständig
gelesen hat er Rozanova & Temerev 2026, Feaster 2022, Bowern & Lindemann 2021, Lindemann & Bowern
2020/21, Gaskell & Bowern 2022, Timm 2014/2016, Zattera 2022, Stafford 2022, Zandbergens Seite zur
Wortentropie und drei Beiträge von Emma May Smith. Anderes ist dort als „nur Abstract“ oder „aus
zweiter Hand“ markiert. Die Quellen wurden hier nicht nachgeprüft.

## Was schon bekannt ist (und von diesem Projekt nur repliziert wurde)
- **Wortende → nächster Wortanfang:** Currier 1976 (vor allem Sprache B; `-y` vor `qo`); Smith & Ponzi
  2019 (Cryptologia 43(6)); Rozanova & Temerev 2026 (arXiv 2608.17096, Preprint): 0,197 bit, fast die
  Hälfte `y`→`q`, A 0,137 / B 0,248, Prosa-Kontrollen 0,018–0,120. → entspricht B_in 0,17, A 0,11 / B 0,22.
- **Formwechsel nach Nachbar:** Smith 2017 (`otar`/`tar`: `o`-Form bevorzugt nach `n`). → verwandt mit
  H-230, dort für `q` und mit Holdout.
- **Unsichere Lücken verhalten sich wie Wortinneres** und sind auf der Seite schmaler (Rozanova &
  Temerev). → verwandt mit H-231, dort für alle Lücken.
- **h1 gewöhnlich, Ordnung im Wort senkt h2:** Lindemann & Bowern (arXiv 2010.14697), h2 unter allen
  316 Vergleichstexten; am nächsten tonale oder silbenarme Sprachen in Lateinschrift. → entspricht dem
  „Reihenfolge-Gewinn“ und H-180/H-082.
- **Pinyin:** Rozanova & Temerev verwerfen „Token = Silbe“ für Mandarin (Typenzahl, Hapax-Anteil).
- **Timm-Generator erzeugt die Rand-Kopplung nicht** (0,006–0,009 bit; Rozanova & Temerev). →
  entspricht H-220 (0,011).
- **Lage in der Zeile:** Feaster 2022 („Rechtslage“ von Wortformen, `ch` rechts von `sh`, `o-` rechts
  von `qo-`); Absatz-Erstzeilen mit `p`/`t`/`f` (Bowern & Lindemann; Rozanova & Temerev). → entspricht
  H-065/H-066.
- **Zeile darüber:** Timm 2014/2016; Gegenargument Feaster (Lagezwänge allein könnten es erklären).
- **Sinn oder Unsinn:** Montemurro & Zanette 2013; Gaskell & Bowern 2022 (menschliches Kauderwelsch
  passt auf 41 von 42 Kennzahlen; nicht nachbildbar war die Positionsbindung im Wort).

## Was dort als offen gilt
1. Wie viel der Rand-Kopplung übersteht ein Nullmodell, das die Lage in der Zeile festhält?
2. Fällt die `y`→`q`-Kopplung über den Zeilenumbruch auf null?
3. Geht die Ähnlichkeit zur Zeile darüber über das hinaus, was Lagezwänge vorhersagen?
4. Wie verhalten sich die Effekte je Schreiber (Davis), getrennt von Abschnitt und A/B?
5. Was erzeugt die Lage-Gradienten in der Zeilenmitte?
6. Kann ein Generator Rand-Kopplung, Vokabular-Schwanz und Zeileneffekte zugleich erzeugen?

## Einordnung der eigenen Arbeit
- Frage 1 ist explorativ beantwortet (B_in bleibt 0,18 bei lage-erhaltendem Nullmodell); Bestätigung
  am Holdout als H-233.
- Frage 2 wird als H-232 geprüft.
- Die Iterationen 3–17 haben vieles neu hergeleitet, was publiziert ist. Ein Literaturabgleich zu
  Beginn hätte das erspart.
