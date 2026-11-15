# theory

**Music theory as a library** — the pure arithmetic of intervals, degrees, keys, metre and
rhythm that the planner, generator and renderers all call. Deterministic and stateless: no
decisions are made here, only computations.

**Harmony**

- `harmony.py` — the facade: interval, consonance and diatonic-degree helpers.
- `harmony_degrees.py` — degree arithmetic and pitch levels.
- `harmony_intervals.py` — invertible-counterpoint consonance.
- `harmony_scale.py` — key parsing and diatonic position → MIDI, and its exact inverse `diatonic_pos_of_midi` (None for a chromatic pitch, never the nearest degree; read by the solo line's `to_pos`; stated at prelude_voices.md §10 S1.5a R0 for the N-voice companion thread, whose reader `register.skeleton.key_midi_pos` was deleted with the thread at the parts core's M1).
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
- `grip_spelling.py` — a GRIP TONE's sounding pitch (G3d, `scarlatti_grips/design.md` S3.2): the
  slot window's MODE in the lines' finished `spell_lines` spelling (the form of the latest line note
  of its pitch class at or before it, else the earliest after), else the slot's own raise rule. Read
  by the emission tail's grip channel (`emission.grip_emit`); a grip never enters `spell_lines`, so
  it can never move a line.
- `chord_letters.py` — a slot chord's member LETTERS (stacked thirds over the root, each member within
  one accidental of its letter; fewest alterations, then the sharp side: bII in C is D-flat F A-flat)
  and a letter's 1-based degree in a key (`letter_degree`). A grip tone's degree (S3.3).

**Lines and artefacts**

- `voice_line.py` — a voice read as its LINE: an equal-duration co-onset group collapses to its
  line note (THE LINE RULE: an unmarked group's lowest member; a group with grip tones, `Note.grip`,
  its one unmarked member, a lost or doubled marker refused), any other same-voice overlap is
  refused (D008). The one reading the piece checker and the artefact detector share (L017, #0378);
  `voice_members` reads the rest of each group (the physical sonority) from the same grouping.
- `artefact_vocabulary.py`, `artefact_detect.py` — the closed dissonance-artefact vocabulary and
  the read-only detector that names the non-chord tones of a composed piece against the harmonic
  grid, one label per note of each voice's line.
- `cell_sequence.py` — ONE definition of "a cell stated in sequence" (subject_quality_first.md
  P1(c); operator ruling Q3(a) 2026-09-29, from prize_C_82_00's "a 3-note scale sequenced by
  thirds"). A cell is 2 to 4 intervals (`CELL_SIZES`); statements are consecutive blocks at ONE
  constant transposition (a step of 0 counts); a block whose entry seam continues a monotone-step
  cell in its own direction is RUN continuation, never a statement. `chained_statements` holds the
  rule to a cell's size, `longest_sequence_statements` maximises it over every cell and start (the
  fault ledger's `sequenced_thrice`), and `statements_in_sequence` is the same rule over an interval
  run of any length (the spin parser's restated 6-note head). Diatonic levels only.
- `melodic_leap.py` — interval QUALITY in one line, the authority (subject_quality_first.md addendum
  A3, 2026-09-29). An interval is read as its diatonic size (the pitch-level delta) and its realised
  semitones at once: `altered` (augmented or diminished: the semitones are none of the generic
  interval's unaltered sizes, or run against its direction; a compound interval judged as its simple
  one) and `clean` (a step or a CLEAN LEAP -- a third, perfect fourth, perfect fifth, sixth or octave --
  never altered, never a seventh, never past the octave), `altered_by_letters` (the same test for a rising leap
  within an octave read by its letters mod 7 -- how `counterpoint.entry_seam_law` reads a join, its own copy of
  the table retired 2026-09-30), plus the named generic intervals `SECOND` ..
  `OCTAVE`. A listener-named bound (Bob: "figures restarted by a drop of a seventh"): the library's spin
  operations enter by a clean seam, and so do the close's lead and final; leaps INSIDE a figure are not held
  to it. `gesture_legal`'s own augmented-second refusal agrees with `altered` on every step (a within-run
  identity in its test, A007).
- `head_shape.py` — a head's SHAPE from its signed diatonic intervals: `head_reach` (its up/down reach from the
  anchor) and `unison_share` (the share of repeated notes). One definition, read by the melody core's register frame,
  the several-heads planner and the harness's Scarlatti head measure (`analysis.phrase_heads`, which may not import
  the engine's `register`, A009).
- `leading_tone_duty.py` — the LEADING-NOTE DUTY of a library subject line (addendum A4). A leading
  note is degree 7 in major and, in minor, the degree 7 `theory.leading_tone` raises (never the
  subtonic of a descending line). LN-a: a leading note higher than every earlier note is followed within
  its next two notes by a higher one; LN-b: one entered from below is not left by a downward leap unless
  onto the tonic. `duty_broken(..., closed=)` judges a line, `open_duties` names the leading notes still
  owing at its end -- a duty open at an operation's (or the head's) last note is CARRIED into the next notes,
  never repaired; the head's interior (`bound_from`) is Bach's and the subject's last note is exempt.
  Listener-named bounds (Bob: "shoots straight up to the G-sharp and walks away from it", "drops the
  leading note to 5").

**Rhythm and metre**

- `metre.py` — metre, beat, duration and onset helpers (`beat_length` is the one beat
  authority, #0476); `metre_beats.py` — every BEAT's onset (not only the accented ones) and
  whether one onset is a beat (`is_beat_onset`), both stepped by `beat_length`: the grid the
  praeludium's leaping bass strikes on and the beats W4's `beat_octaves` rule samples. It also
  holds the beat's first SUBDIVISION (`subdivision_length`: half a simple beat, a third of a
  compound one) and the general bar-phased grid (`grid_onsets_in_range`, any step that tiles
  the bar), the two grids the metric-parallel walk samples.
- `metric_grid.py` — the METRIC GRID a library subject is laid on (subject_quality_first.md addendum
  A1, 2026-09-29), over `metre_beats`' one beat and subdivision authority. M1: a note of the
  subdivision value (an 8th in 4/4) or longer starts on the subdivision grid (a dotted value too, so the
  rule is "every value from the subdivision up"); M2: no note sounds across a bar line; M3: never two
  consecutive beats unstruck inside notes that began before them. `admits(onset=, value=, metre=)` is
  M1 + M2 for one note; `MetricState` carries the running covered-beat state M3 needs (`admits`,
  `after`, `on_beat`); `state_after` lays a head's own rhythm unchecked; `seats` is M1-M3 over a rhythm
  from the downbeat. Listener-named bounds (Bob: "onsets a sixteenth off the beat for a whole bar", "the
  downbeat of bar 2 simply never happens"); every test is a Fraction divisibility of an onset by a grid
  (L028). Read by the library's laying (`counterpoint.spin_lay`), its close and its `metre` refusal.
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
- `tempo_notation.py` — metronome beat-unit arithmetic, and the FELT beat as a length (`felt_beat_length`, the
  unit the phrase breath is sized in).
- `tempo_seconds.py` — the BREATH CLOCK, `seconds_of`: a planned duration in exact seconds at the brief's tempo, the
  one declared site of L028's second sanctioned crossing (stage BR); the phrase-breath plan and the breath report
  call only it.

**Gestures and tables**

- `gestures.py`, `gestures_seed_build.py` — `GestureSeed`, the surface engine's
  contour+rhythm carrier. (The head-gesture VOCABULARY that fed the retired kopfmotiv search
  was cut in retirement Phase 4; only the `GestureSeed` type remains.)
- `sg_constants.py`, `sg_constants_tables.py` — the subject generator's constants and static
  reference tables.
- `relaxation.py` — the relaxation hierarchy, held as data.

## Outputs

None — a pure library. (`subject_yaml.py`, which read and wrote `.subject.yaml` files, was deleted at
`85636c91a`.)
