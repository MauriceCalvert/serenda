# theory

**Music theory as a library** — the pure arithmetic of intervals, degrees, keys, metre and
rhythm that the planner, generator and renderers all call. Deterministic and stateless: no
decisions are made here, only computations.

**Harmony**

- `harmony.py` — the facade: interval, consonance and diatonic-degree helpers.
- `harmony_degrees.py` — degree arithmetic and pitch levels.
- `harmony_intervals.py` — invertible-counterpoint consonance.
- `harmony_scale.py` — key parsing and diatonic position → MIDI, and its exact inverse `diatonic_pos_of_midi` (None for a chromatic pitch, never the nearest degree; read by the solo line's `to_pos` and, through `register.skeleton.key_midi_pos`, the N-voice companion thread, prelude_voices.md §10 S1.5a).
- `root_motion.py` — the class of a move from one chord root to the next (falling fifth, rising step,
  ...; a key's own diminished fifth reads as a fifth): ONE definition, shared by the cello-prelude
  mines and the solo line's walk.
- `harmony_seat.py` — compass seating on the octave grid and pitch-level bounds.
- `harmony_realise.py` — realise degree / pitch-level voices into tied MIDI statements.
- `grid_harmony.py`, `grid_harmony_spelling.py` — pure harmonic-grid query and coordinated
  chromatic spelling.
- `grid_harmony_warrant.py` — `pitch_is_licit` / `natural_form`: the one statement of a slot's harmonic
  warrant, read by the checker and by the planner's entry windows (#0462).
- `harmony_infer.py` — the ONE reader of "which diatonic triad do these sounding notes imply".
  Candidates are the seven diatonic triads of the key and nothing else, so a chromatic pitch class
  can never be explained away as a chord of its own. Read by the canon's inferred grid and by the
  measurement harness, which is what makes a printed number and a planned grid agree (L017).
- `chord_ladder.py` — the chord-tone ladder and pitch-class seat for a figure spun on absolute
  MIDI.

**Lines and artefacts**

- `voice_line.py` — a voice read as its LINE: an equal-duration double-stop collapses to its
  lowest member, any other same-voice overlap is refused (D008). The one reading the piece checker
  and the artefact detector share (L017, #0378).
- `artefact_vocabulary.py`, `artefact_detect.py` — the closed dissonance-artefact vocabulary and
  the read-only detector that names the non-chord tones of a composed piece against the harmonic
  grid, one label per note of each voice's line.

**Rhythm and metre**

- `metre.py` — metre, beat, duration and onset helpers (`beat_length` is the one beat
  authority, #0476); `metre_beats.py` — every BEAT's onset (not only the accented ones) and
  whether one onset is a beat (`is_beat_onset`), both stepped by `beat_length`: the grid the
  toccata's leaping bass strikes on and the beats W4's `beat_octaves` rule samples. It also
  holds the beat's first SUBDIVISION (`subdivision_length`: half a simple beat, a third of a
  compound one) and the general bar-phased grid (`grid_onsets_in_range`, any step that tiles
  the bar), the two grids the metric-parallel walk samples.
- `statement_span.py` — an episode statement's span (the skeleton rounded up to the beat): the
  episode planner and renderer size repetitions by it and the device attestation recovers each
  repetition's window from it, which the checker may not do through the planner (A009).
- `fifths.py` — how far one pitch class sits from another on the circle of fifths, the
  shorter way round. The tree's ONE such arithmetic: `planner.climax_placement.fifths_distance`
  is the key-name spelling of it, and the analysis layer (`analysis.form.journey_stations`)
  needs the same measure and may not import the planner. Mode is deliberately not part of it.
- `rhythm_partition.py`, `rhythm_enumerate.py` — constrained duration-partition enumeration and
  the public pattern enumeration the subject generator uses.
- `rhythm_order.py` — orderings of a duration multiset by zone character.
- `rhythm_shape.py` — duration runs, undotting, grid alignment.
- `tempo_notation.py` — metronome beat-unit arithmetic.

**Gestures and tables**

- `gestures.py`, `gestures_seed_build.py` — `GestureSeed`, the surface engine's
  contour+rhythm carrier. (The head-gesture VOCABULARY that fed the retired kopfmotiv search
  was cut in retirement Phase 4; only the `GestureSeed` type remains.)
- `sg_constants.py`, `sg_constants_tables.py` — the subject generator's constants and static
  reference tables.
- `relaxation.py` — the relaxation hierarchy, held as data.
- `subject_yaml.py` — save and load a generated subject pair as `.subject.yaml`.

## Outputs

None — a pure library. `subject_yaml.py` is the one exception, reading and writing
`.subject.yaml` files.
