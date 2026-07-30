# analysis / discovery

**Committed discovery artefacts** — the mined output of the device analyser, checked in so a
later session can read the result without re-running the pass. There is no code here; each
sub-folder is one work-set's frozen evidence.

- `bach_prelude/` — the Bach two-part prelude/invention work-set.
- `wtc_prelude/` — the Well-Tempered Clavier preludes (BWV 846–893).

## Outputs

This folder *is* an output. Per work-set it holds `discovery_raw.json` (the raw discovery
records), `catalogue.json` / `catalogue.md` (the readable vocabulary catalogue),
`corpus_ids.json` (which pieces were in the slice), a `frontier_map.json` where one was
produced, and a `decorated/` set of per-piece decorated `.txt` files.
