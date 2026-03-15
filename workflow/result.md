## Result: T7c — generate_codetta

### Code Changes

1. **`src/subject_generator.py`** — Replaced `generate_codetta` stub:
   - Added constants `CODETTA_SHORT_THRESHOLD` (4) and `CODETTA_MAX_BARS` (2).
   - `codetta="none"` → returns `None`.
   - `codetta="optional"` → returns `None` if kadenz degree is a chord tone of the answer's opening harmony, otherwise generates.
   - `codetta="required"` → always generates.
   - Stepwise walk from kadenz to answer degree using `_degree_distance` for direction and `_wrap_degree` for each step.
   - Duration: 1 bar if <= 4 notes, 2 bars otherwise. Equal-value, snapped to `VALID_DURATIONS`.
   - Assertion: every consecutive pair has `abs(_degree_distance) <= 1`.

2. **`tests/subject_generator_test.py`** — Added 4 codetta tests:
   - `check_codetta_required_stepwise`: all steps <= 1, starts at kadenz, ends at answer.
   - `check_codetta_none_returns_none`: returns `None` with codetta="none".
   - `check_codetta_optional_already_prepared`: returns `None` when kadenz degree is chord tone.
   - `check_codetta_optional_generates_when_needed`: generates when kadenz degree is NOT chord tone.

### Bob's Assessment

Codetta 2→5 walks [2, 3, 4, 5] in equal crotchets — pure scalar ascent, no motivic content. Every step is exactly 1 diatonic degree. Final degree matches answer opening. When the kadenz degree already prepares the answer (chord tone match), the codetta is correctly suppressed.

### Chaz's Diagnosis

- Stepwise walk: `_wrap_degree(current + direction)` at line 1136. Direction from `_degree_distance`.
- Optional suppression: `CHORD_TONES[answer_chord]` membership check at line 1121.
- Duration: `_bar_length * codetta_bars / note_count`, snapped. Last-note fix for total.
- No shared state with subject or CS sequences.

### Acceptance Criteria

| Criterion | Status |
|---|---|
| All codetta tests pass | PASS (5/5) |
| Every step `abs(_degree_distance) <= 1` | PASS |
| `None` returned when not needed | PASS |
| All durations in `VALID_DURATIONS` | PASS |
| No existing tests regress | PASS (42/42) |
