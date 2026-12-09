## 2026-12-09 (12:10) — Canon no longer asks for an entry-spacing slice it has none of

Canon (and any home-only journey) failed on every machine with "missing data/mined/entry_spacing.yaml ... names the empty slice": the imitative journey bounds read the rigid-run ruler from the genre device_grammar slice even when the journey has no arrival and no development. The ruler is now consulted only where an arrival exists; a regression test fails without the change.
