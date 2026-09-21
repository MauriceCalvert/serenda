---
id: 353
slug: canon-nct-bands-measured-with-replaced-reader
severity: low
disposition: wontfix
scope: canon.canon_metrics
rules: [E008, L017]
blocked_by: []
---

## Problem

`tools/canon_measure.py` prints the strict pair's non-chord-tone fractions beside two corpus bands —
`Bach on-beat 0.18-0.20, off-beat 0.37-0.46` (at the beat) and `Bach on-beat 0.38, all 0.44` (at the
bar). Both were measured with the chord reader `canon_metrics.best_triad` used to have: all twelve
roots × three triad qualities, so a window could always be explained by *some* chord.

The canon breathing build (2026-09-05) re-based that reader on `theory.harmony_infer`, whose
candidates are the seven DIATONIC triads of the key and nothing else. That was required — the
inferred harmonic grid is built with the same reader, and a printed number that read chords
differently from the plan it is judging would be measuring a different piece (L017). But a
diatonic-only candidate set explains LESS of a window, so it reports a HIGHER non-chord-tone
fraction on identical notes.

**The two bands and the numbers printed beside them are therefore no longer commensurable.** The
bands are labelled in place so a run cannot quietly mislead, but a labelled band is not a band.

## Repro

```
.venv\Scripts\python.exe tools\canon_measure.py <any canon>.note --pair 0,1 --leader 1 \
    --key C --metre 4/4 --body-bars 16
```

The `per beat NCT` line prints against a band carrying the `MEASURED WITH THE OLD 12-ROOT READER`
label. On `canon_contrary_accompanied_C_1000` it reads on-beat 0.267 against a stated 0.18–0.20;
how much of that gap is the engine and how much is the instrument cannot be said.

## Suspected root

Nothing is broken; the measurement was improved and its reference was not re-derived with it. The
same is true of `_BAND_BAR_PCS` / `_BAND_BEAT_PCS` only in principle — `saturation` counts distinct
pitch classes and does not read chords at all, so those two are unaffected.

## What it touches

`tools/canon_measure.py` (the two band strings), `canon_engine.md` §11.9 (which states the numbers),
and any future comparison of a composed canon's NCT against Bach's.

## Fix

Re-measure both bands over the thirteen corpus canon movements with the diatonic reader, and make
them MINED rather than authored — the canon rhythm mine (`tools/mine_canon_rhythm.py`) already reads
exactly that population and already writes a table the harness could read, so the bands become data
beside the breathing shares rather than strings in a CLI (A003/D018, the same correction Stage 0
made to the rhythm constants). Then drop the labels.


## Resolution — WONTFIX: the canon genre is closed (operator, 2026-09-21)

No code. `wontfix` is terminal-by-decision, and the decision is the genre's.

The operator closed canons on **2026-09-14** -- *"approved, reluctantly, we've gone as far as
we can on canons"* -- after the Bob/Chaz checkpoint refused both sides of the subject-selection
A/B for reasons no canon lever reaches: no chromaticism, image and free bass entering together,
the appended close, the circling bass. Subject selection was not the binding constraint, and the
remaining constraints are the scope ruling's own deliberate cuts.

Open canon findings were kept in the queue after that ruling. On **2026-09-21** the operator
ruled they go to `wontfix`: with the genre closed they are not work any session will take, and
listing them told every session to act on a genre that is not being worked. Reopen only if the
operator reopens canons -- the defect each describes is still in the tree, and this file, kept
verbatim in archive/, is the record of it.

Scope note: this closes the canon GENRE findings only. The `corpus.canonical` findings (#0390,
#0405, #0471, #0473) are the canonical DB and are untouched, as is #0351 -- its scope is
`checker.repetition`, a false positive on any ground-bass opening, which every genre shares.
