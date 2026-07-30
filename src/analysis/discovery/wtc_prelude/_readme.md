# analysis / discovery / wtc_prelude

The committed discovery evidence for the **`wtc_prelude` work-set** — the Well-Tempered
Clavier preludes. Data only, no code.

- `discovery_raw.json` — the raw per-piece discovery records; `discovery_raw.premerge.json`
  keeps the pre-merge state so the merge step stays auditable.
- `catalogue.json` / `catalogue.md` — the pooled vocabulary catalogue.
- `frontier_map.json` — the coverage frontier: what the vocabulary does and does not reach.
- `decorated/` — the decorated `.txt` for every prelude in the slice, one file per BWV.

## Outputs

The folder is itself the output of the discovery pass, and the input to figure-recipe mining
and per-type grammar extraction.
