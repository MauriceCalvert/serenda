# `data/counterpoint/` — corpus-derived inputs for the counterpoint solver

## `subject_geometry.yaml`

The **measured geometry** of the extracted opening subjects (`corpus/subjects/`), produced by
`tools/corpus/analyse_subject_geometry.py`. A committed snapshot (tracked, unlike the
gitignored `corpus/subjects/` it is measured from) — **regenerate, never hand-edit**.

It is the **single source of truth** for the counterpoint solver's per-voice note-value
mixes: `src/counterpoint/duration_window.py` loads them at import —

| constant | loaded from | role |
|---|---|---|
| `CORPUS_NOTE_VALUE_SHARE` | `timing.note_value_class_share` | the SUBJECT (soprano) rhythm draw |
| `CS_NOTE_VALUE_SHARE` | `bass.note_value_class_share` | the COUNTERSUBJECT (bass) rhythm draw |

so the countersubject draws slower than the subject (the bass is 1/8-dominant where the
soprano is 1/16-dominant), and a regenerated YAML updates the solver with no hand-transcription
to drift. Only the on-grid values (1/16, 1/8, 1/4, 1/2, 1) are used; off-grid 1/32, 1/64 and
the `irregular` bucket are dropped by the loader.

The file also carries the full pitch/timing/leap/contour geometry (per-subject scalars,
head-shape tables, the two-voice relationship) as measurement/provenance — see its own `meta`
block.

## Regenerate

    PYTHONPATH=src .venv\Scripts\python.exe tools\corpus\build_subject_geometry.py

runs `build_subjects` → `analyse_subject_geometry` and rewrites this YAML (from the main
checkout — `corpus/` is main-only).
