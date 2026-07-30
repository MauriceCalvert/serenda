# analysis / decoration

**Tier-1 decoration** — the measured, opinion-free layer. It reads the pristine notes of a
corpus DB and writes parallel tables beside them: never editing a note, only describing one.
Everything here is deterministic and derivable; interpretation belongs one tier up, in
`interpret/`.

**Driver and schema**

- `decorate.py` — rebuild the parallel schema, then populate every layer.
- `decoration_schema.py` — the parallel tables and views, keyed to the pristine notes.
- `rows.py` — the note-row read edge; `music.py` — pure, stateless theory helpers.

**The layers**

- `line.py` — per-note melodic interval, metric position and home-key degree.
- `slices.py` — sonority slices, the salami-slice substrate Tier 2 segments over.
- `verticals.py` — vertical intervals between voices at common offsets.
- `motion.py` — voice-leading motion between successive verticals.
- `spans.py` — per-voice pitch spans.
- `figures.py` — geometric figure shapes and sequence candidates.
- `metrics.py` — per-piece rhythm and density statistics, plus the duration histogram.

## Outputs

Parallel tables and views inside the corpus DB (`tNoteDeco`, `tSlice`, `tVertical`,
`tVoiceSpan`, `tFigureShape`, `tPieceMetric`, `tDurHist`, …). The pristine `tNote` rows are
left untouched.
