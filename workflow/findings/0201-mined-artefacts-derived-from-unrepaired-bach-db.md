---
id: 0201
slug: mined-artefacts-derived-from-unrepaired-bach-db
severity: medium
disposition: open
scope: analysis/device, gestures/tools, src/subject_mining, analysis/worksets
rules: [A007]
blocked_by: []
---

# Every mined artefact is derived from `bach.db`, whose timing the requantise did not repair

## Repro

The requantisation project repaired timing in `bach_clean.db` and deliberately left `bach.db`
untouched (`requantisation_spec.md` §5.5: requantising `bach.db` "would invalidate everything
under `analysis/runs/`, `docs/Tier3_Design/*_analysis/`, and `samples/*.note` — **do not do
that in this project**").

`bach.db` is therefore still the corpus §2.2 measured: **217,713 displaced onsets, 100% of
dotted notes distorted, zero dotted or tuplet durations recoverable**. And every mined artefact
in the tree reads it:

| artefact | producer | reads |
|---|---|---|
| `analysis/runs/<workset>/` | `analysis/run.py --workset` | workset `db:` → `bach.db` |
| device grammar | `analysis/device/device_probe.py:30`, `extract_type_grammars.py:34` | `join(default_corpus(), "bach.db")` — **hardcoded filename** |
| `analysis/device/analyse.py:49` | same | `join(ns.corpus, "bach.db")` — corpus dir configurable, filename not |
| `samples/**` (3,766 files under `samples/bach`) | `gestures/tools/build_samples.py` | `join(corpus, f"{composer}.db")` |
| gesture vocabulary | `gestures/run_extract_vocab.py` | `samples/*.note`, i.e. `bach.db` transitively |
| `data/gesture_grammar/bach.yaml` | `analysis/gesture/gesture_mine.py` | same route |
| mined subjects | `src/subject_mining/source.py` | same route |

So the grammar, the gesture vocabulary, the head gestures and the mined subjects that drive
composition are all learned from timing the project has since proved wrong — and re-running
any of those producers today reproduces the same wrongness, because they read `bach.db`.

## Why it is not a one-line repoint

`bach_clean.db` is **not a repaired copy of `bach.db`**. It is a different corpus: 882 pieces
against 1883, filtered to JSB-only, in-period, 2-to-4-voice, one movement per row, with
`p3_segment` adding 5 pieces and `p5_dedup` deleting 64. Measured 2026-07-27 by
`analysis/rebuild_from_clean.py`:

| workset | route | on its own db | on `bach_clean.db` |
|---|---|---|---|
| `bach_concerto` | explicit ids | 7 | **0** |
| `bach_prelude` | explicit ids | 54 | 47 |
| `bach_invention` | regex | 14 | 8 |
| `wtc_prelude` | regex | 48 | 41 |

A regex family re-evaluates honestly against whatever pieces exist, so the loss is visible and
the set stays meaningful. An **explicit-id family cannot be moved at all**: its ids are
`bach.db` row ids, and `bach_concerto` selects *nothing* in the clean corpus — concerti are
exactly what the 2-to-4-voice filter removes. Choosing a replacement set is re-curation, a
musical decision, not arithmetic.

There is a further trap the driver had to be taught: the regexes are loose enough that
**`telemann_fantaisie`'s TWV family matches 24 Bach files** in `bach_clean.db`. Repointing a
non-Bach workset would not fail loudly; it would quietly analyse the wrong composer.

## Impact

Medium, and it is a *quality ceiling* rather than a break. Nothing is currently wrong that was
not wrong before — but the corpus repair, which is the whole point of the requantisation, does
not yet reach the composer. Mined dotted rhythms and tuplets cannot appear in the grammar
because they do not exist in the corpus the grammar is mined from.

## What already exists

`analysis/rebuild_from_clean.py` (+ `.cmd`) preflights every workset, reports the per-workset
membership delta, emits `clean_<name>.yaml` descriptors for the sets it can honestly move, and
**refuses the rest by name**. Verified end-to-end: it rebuilds `clean_bach_invention` (8 pieces)
and `clean_wtc_prelude` (41), both against `bach_clean.db`, matching its own preflight exactly.

That covers the `analysis/runs` route only.

## Fix — what remains, in order of cost

1. **Re-curate the explicit-id worksets** against `bach_clean.db`, or decide they stay on
   `bach.db` and are excluded from the clean path. `bach_concerto` needs a new set outright.
   Operator call: it is a choice about which music to study.
2. **Give the device/grammar extractors a `--db`**, as `device_relations_cli.py:67` already has.
   `device_probe.py`, `extract_type_grammars.py` and `analyse.py` hardcode the filename
   `bach.db` against a configurable corpus dir, so today the only way to point them at the clean
   corpus is to disguise it as `bach.db`, which is exactly the kind of identity-shim that caused
   #0200.
3. **`build_samples.py`** composes `<composer>.db`; the clean corpus would need to be addressable
   as a composer, or the tool needs the same `--db` treatment.
4. Only then can the gesture vocabulary, `data/gesture_grammar/bach.yaml` and the mined subjects
   be regenerated from repaired timing.

Do **not** resolve this by requantising `bach.db` in place. Spec §5.5 forbids it for a reason:
it would invalidate every `analysis/runs/` output, all four `docs/Tier3_Design/*_analysis/`
dossier sets (32 tracked files, linked from six live design docs) and every `samples/*.note`
in one move.

## Provenance

Raised 2026-07-27 when the operator asked whether the mined artefacts had been rebuilt after the
`bach_clean.db` rebuild. They had not, and the answer that they did not *need* to be is only
half true: they are unaffected by that rebuild because they read a different database — which is
itself the problem.
