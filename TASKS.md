# Task-Liste

Status: [x] erledigt · [~] läuft · [ ] offen. Nach jeder Phase: Zusammenfassung, dann OK abwarten.

- [x] **Phase 0 – Setup**: uv-Umgebung, PDF, Transliterationen, Seitenbilder, Folio-Zuordnung
- [ ] **Phase 1 – Korpus**: Holdout abtrennen, IVTFF-Parser → `data/corpus.parquet`, Hände (Davis) verifizieren,
      zwei Tokenisierungen, Konkordanz der Transliterationen
- [ ] **Phase 2 – Folio-Tagger (Haiku)**: `.claude/agents/folio-tagger.md`, JSON-Schema, Batches,
      Transliterations-Stichprobe (vorher Kostenschätzung)
- [ ] **Phase 3 – Basis-Statistik**: Metriken je Teilkorpus, Vergleichskorpora (natürlich + synthetisch),
      `results/baseline_report.md`
- [ ] **Phase 4 – Hypothesen** (auf Opus): Familien in `hypotheses.md` pre-registrieren, testen, iterieren;
      Label↔Illustration-Korrelation
- [ ] **Phase 5 – Bericht**: `results/REPORT.md` inkl. „Wo wir uns selbst getäuscht haben könnten“
