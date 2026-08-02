---
id: 0181
slug: rename-ensemble-to-consort
severity: low
disposition: implemented
scope: src/mix, data, docs
rules: [A007]
blocked_by: []
---

# Rename A1: `ensemble` → `consort` (the named performer group + render mix)

Behaviour-preserving term rename per `d:\downloads\rename.md` §A1 and `vocabulary.md`
§5: the named, reusable group of performers carrying the render mix is a **consort**,
not an "ensemble". The word "ensemble" as generic prose ("a group of instruments") and
the General-MIDI program names ("String Ensemble 1") stay; only the **term** (the named
binding) changes.

## Repro (pre-rename)

`grep -rl ensemble` showed the term as: the `ensemble:` genre/suite YAML key; the
`data/ensembles/` directory; `src/mix/ensemble*.py` modules; `EnsembleMix` /
`EnsembleBinding` / `load_ensemble` / `scoring_from_ensemble` / `ENSEMBLES_DIR`
identifiers; the `--ensemble` CLI flag; and `brief.ensemble`.

## Resolution

Case-preserving `ensemble → consort` across code, data, tests, tools and the
mechanism docs; generic prose, GM program names, instrument YAMLs, and frozen
analysis/history artifacts left untouched. `git mv`: `data/ensembles/ → data/consorts/`,
`src/mix/ensemble{,_loader,_descriptor,_balance}.py → consort*.py`, the two ensemble
tests, and the composition-guide fragment. Verified: **no `forces: ensemble` value
exists** (the only `ensemble`-as-a-value is the retired Forces value in `definitions.md`,
handled with 0180/A2), so the sweep had no value-collision. Targeted tests pass (109);
compose of `gavotte`/`bourree`/`bwv1054` is **byte-identical** `.note` vs the pre-rename
baseline (`arioso`/`continuo` fail identically, pre-existing). Relates to
[[0180-definitions-conflicts-vocabulary-hierarchy-forces]], A2 (0182), A3 (0183).
