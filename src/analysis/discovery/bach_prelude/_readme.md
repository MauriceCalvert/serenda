# analysis / discovery / bach_prelude

The committed discovery evidence for the **`bach_prelude` work-set** (the two-part
preludes/inventions). Data only — no code.

- `corpus_ids.json` — the exact pieces the slice selected, so the run is reproducible.
- `discovery_raw.json` — the raw per-piece discovery records the analyser emitted.
- `catalogue.json` / `catalogue.md` — the pooled vocabulary catalogue, machine- and
  human-readable.
- `decorated_samples/` — a couple of decorated `.txt` pieces kept as worked examples of what
  the DECORATE pass produces.

## Outputs

These files are themselves the output of the device analyser's discovery pass; downstream
mining (figure recipes, type grammars) reads them rather than re-deriving them.
