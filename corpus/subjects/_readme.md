# `corpus/subjects/` — extracted opening subjects (subject + bass)

These extracts pair an opening subject with its bass where the source has one. `tools/corpus/build_subjects_cli.py` makes them from `corpus/samples/`. Each composer's folder holds a `.note` for gesture work and a `.mid` for listening. The results are local to the main checkout.

Each `.note` is the piece's OPENING reduced to two voices and transposed to **C major /
A minor**:

- **track 1 — the SUBJECT** (soprano): the highest note at each attack across the whole
  opening texture, taken as a whole number of opening bars (operator ruling 2026-08-18: a
  dense first bar IS the subject; ≤ 16 notes). A double-speed encoding is slowed onto the
  1/16 lattice.
- **track 2 — the BASS** (when the source has a distinct low part): the lowest-register
  track's line over the same bars, aligned and transposed identically. Single-track sources
  emit no track 2. ~71% of subjects carry a bass.

The rules live in `src/corpus/tools/subject_extract.py` (pure) driven by `build_subjects.py`.

## Downstream

`tools/corpus/analyse_subject_geometry.py` measures the whole set into
`data/counterpoint/subject_geometry.yaml` — the geometry the counterpoint solver grounds its
subject/bass generation on (its `timing`/`bass` note-value shares are the SOURCE the solver
loads `duration_window.CORPUS_/CS_NOTE_VALUE_SHARE` from). One command for the whole chain:

    .venv\Scripts\python.exe tools\corpus\build_subject_geometry.py
