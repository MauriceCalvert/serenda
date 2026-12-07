# Spec: entry_renderer.py

**Responsibility:** Render a development or peroration EntrySpec to
Notes: emit each sounding part's line for the entry's treatment from the
planner's stored octaves, seat each line inside its part's compass, spell
the lines together against the harmonic grid, and tie genuine
suspensions. No musical decisions. No search. The exposition is rendered
by the exordium recipe machinery, not here.

**Files:** `entry_renderer.py` is the facade (`rendered_strettos`,
`entry_raw`, `render_entry`; it reads `common.imitative_parts.entry_parts`
and `common.entry_window.entry_window`); the per-treatment
emitters live in `entry_renderer_treatments.py`,
`entry_renderer_mirror.py` and `entry_renderer_fragment.py`
(`_emit_fragmentation`), the compass seat and the spelling in
`entry_renderer_register.py`, and the stored-alteration rule in
`entry_alteration.py` (`unaltered`, `in_mode_alteration`) -- all in
`src/entry/`, split under M008.

---

## Precondition

`render_entry` requires that `spec.octaves` is correctly populated by
the entry planner (`planner.entry_planner_lines._fit_and_assign`): a key
for the lead and at most one other, the companion (`entry_parts`), each
holding one octave per note of the line that part renders
(`_line_for_voice`; the inverted lead's from `_inversion_octaves`):

| treatment | lead's octaves cover | companion's octaves cover |
|---|---|---|
| `statement` | the subject | cs1 |
| `inversion` | the inverted subject | the counter-line (`counterpoint.inversion_counter`) |
| `stretto` | `lead_line`: the subject, then cs1's last `delay` (#0500) | the subject |
| `mirror_stretto` | `lead_line`, as `stretto` | the subject's melodic inversion (`entry_planner_mirror.mirror_stretto_follower_line`) |
| `fragmentation` | the subject | cs1 |

Fragmentation reads only each list's first `FRAGMENT_NOTES`. No octave
selection occurs at render time: `_emit_line` computes each pitch from
the stored octave, one deterministic result per note, and asserts that
the degree, duration and octave lists are the same length -- the
assertion that proves renderer and planner agree
(`lead_line_with_continuation`, A007). The one register move after
planning is `seat_into_compass`'s whole-octave shift of a line, which
keeps its degrees and contour.

---

## Functions

### `render_entry(spec: EntrySpec, pair: GeneratedSubjectPair, bar_length: Fraction, harmonic_grid: HarmonicGrid | None = None, scoring: Scoring | None = None) -> list[Note]`

Returns notes for all active voices in this entry (the lead and its
companion). The block realiser (`composition_model.imitative`) passes the
plan's grid and the scoring; the entry planner's realisation gate and
seam check (`entry_planner_build`, `entry_planner_seam`) pass neither,
so their notes are natural pitches in the planned octaves.

**Active voice derivation:** `entry_parts(spec)` (below): the lead is
`spec.lead_voice`, and the CS voice is the one COMPANION the entry plan
seats beside it -- the `spec.octaves` key other than the lead, the keys
in insertion order, the lead then its companion
(`common.imitative_parts.companion`; nvoice_parts.md S10.6 item 122) --
or None where the entry seats none. A second companion is refused. No
arithmetic on voice indices.

Steps:
1. Derive the lead and the CS voice as above (`entry_parts`).
2. Emit each part's raw line, `(onset, duration, degree, natural MIDI)`
   tuples, with `_emit_treatment` (below). Onsets are derived from the
   start of the entry's window (step 7),
   `(spec.bar - 1) * bar_length + spec.start_offset`, as the entry
   onset: the claimed start, entered late where the entry before it
   overhangs this bar (#0526). A line that sounds the row's own steps
   carries the row's stored per-note alterations, mapped to the local
   key, where the local key has the row's mode (M3c.3, operator ruling
   2026-10-02; see *Stored alterations* below).
3. Where the window reaches past the bars the entry OWNS (the #0500
   overhang), the notes past `owned_end = (spec.bar - 1 + spec.entry_bars) * bar_length`
   are taken from a second, unaltered render (`_row_spelling_owned`), so
   the bare degree sounds there and the grid spells it.
4. Seat each line into its part's compass (`seat_into_compass`). Steps
   1-4 are `entry_raw`.
5. Spell every part together into Notes (`spell_to_notes`).
6. Tie suspensions (#0037, A007): `theory.harmony.tie_suspensions(notes,
   metre=pair.metre)`, the one tie the statement realiser and the episode
   renderer share. It merges a re-struck note into the held note before
   it only where `theory.harmony_realise._is_suspension` finds a
   suspension -- dissonant against another part where it is held, and
   resolving down by step; an ordinary repeated note is left alone. Read
   `tie_suspensions` for the whole test.
7. Apply the R016 time-window contract over the entry's SOUNDING window,
   `[start, end) = common.entry_window.entry_window(spec, bar_length)`:
   `start = claimed + spec.start_offset` and
   `end = claimed + spec.entry_bars * bar_length + spec.overhang`, where
   `claimed = (spec.bar - 1) * bar_length` -- the end measured from the
   CLAIMED bar, never from the slid start, reaching `overhang` past the
   claimed bars where a delayed entry's follower still owes its whole
   subject (#0500). Zero offsets give the claimed bars exactly.
   `_emit_line` applies it as it emits each line: any note whose
   onset >= end is dropped, and any note whose onset + duration > end
   has its duration truncated to end - onset. `render_entry` then asserts
   every returned note has `start <= onset < end` and
   `onset + duration <= end`.
8. Sort by `(onset, voice)` and stamp `local_key = spec.local_key` on
   every note: an entry is harmonised in its own key across its whole
   span, so the speller reads the frame off the note (#0179).

### The entry's window: `common.entry_window.entry_window(spec: EntrySpec, bar_length: Fraction) -> tuple[Fraction, Fraction]`

`entry_raw` (an entry's unspelled sound, which `render_entry` spells and
the harmonic planner reads, #0462) and `render_entry` (step 7's R016
invariant) read the same window, stated once in `common/` (A007): the
checker's span grid (`driver_spans.plan_spans`, the `entry@<bar>` span)
and the mix's subject-statement exemption
(`mix_resolve_timeline.entry_lead_intervals`, render_mix.md §4.2) read it
too (nvoice_parts.md S10.6 item 165, the parts core's WS2). It refuses an
empty window (an entry slid by `start_offset` to or past its claimed end
plus `overhang`), naming the planner that slid it.

### `entry_parts(spec: EntrySpec) -> tuple[int, int | None]` (`common.imitative_parts`)

The parts an entry sounds on: `(spec.lead_voice, companion)`, the
companion the one `spec.octaves` key other than the lead (insertion
order, item 122), None where the entry seats none (the first exposition
entry). Asserts at most one companion. The seating rule, stated once in
`common/` so the checker can read it too: `entry_raw` renders on these
parts, `rendered_strettos` records them, and `checker.entry_attest` /
`checker.device_attest_recover` take the follower from them
(nvoice_parts.md S10.6 item 164).

### `rendered_strettos(plan: FormalPlan) -> FormalPlan`

The block path's record of what the renderer sounded (nvoice_parts.md
S10.6 items 164-165, the parts core's WS2), the sibling of the woven
path's `driver_weave.sounded_strettos`: `driver._render_body_stages`'
block branch returns its plan through it. Each entry whose treatment is
in `GRAIL_DEVICE_TREATMENTS` (`stretto`, `mirror_stretto`) gets
`sounding_parts = (lead, companion)` from `entry_parts`, with `lead_voice`
kept: the renderer sounds such an entry exactly on those two parts, the
companion answering the subject -- or its inversion -- `delay` after the
lead. Every other entry is the plan's own object (its companion plays
cs1, the inversion's counter-line or cs1's head, never the subject); a
plan with no stretto returns `plan` itself, and the plan handed in is
never mutated. Refuses, naming the fix: a stretto seating no companion
(the entry planner, `entry_planner_build._best_candidate_for_treatment`),
and a stretto already carrying `sounding_parts` (written once, where the
body is realised). Read ONLY by the mix (render_mix.md §4.1-§4.2). No
trace line: `L2d Entry` already prints the treatment, the delay and both
parts in order, so every `.trace` is unchanged.

### `entry_raw(spec: EntrySpec, pair: GeneratedSubjectPair, bar_length: Fraction, scoring: Scoring | None = None) -> RawByVoice`

What the entry SOUNDS before the grid spells it: `RawByVoice`, part ->
`(onset, duration, degree, natural MIDI)` tuples. It reads the window
(`entry_window`) and the parts (`entry_parts`), emits the lines
(`_emit_treatment`) and seats them (`seat_into_compass`) -- steps 1-4 of
`render_entry`. The one statement of an entry's sound: `render_entry`
spells it, and the harmonic planner reads it
(`composition_model.imitative_sounding`) to choose each entry window's
chord (#0462). No key-straddle re-fit: an entry is harmonised in its own
key across its whole span (`harmonic_planner._bar_protos`), so its
modulation lands at the following span boundary.

### Stored alterations (`entry_alteration`, M3c.3)

A development or peroration entry sounds the row's stored per-note
alterations, mapped to the local key (the same semitone offsets on the
same steps of the local key's natural scale), ONLY when the local key is
in the row's mode (`pair.home_key`'s); a mode change takes the local
key's degrees (operator ruling 2026-10-02, Q-M3c-1).
`in_mode_alteration(*, home_key, local_key, alteration)` returns the
alteration or `None`; `_emit_line` adds it to each step's natural pitch.
Only lines that sound the row's own steps carry it: the statement's
subject and cs1, the stretto's two lines
(`counterpoint.stretto_tail.lead_line_alteration` for the lead), and the
fragmentation's first cell. The inversion, the mirror stretto's follower
and a sequenced fragment cell keep the local key's degrees.
`unaltered(pair)` is the pair without its alterations: the frame the
entry planner's seat search and the register stamps read, and the bare
render `entry_raw` takes past the owned bars.

### `_emit_treatment(spec, pair, *, lead, cs_voice, key, start, end) -> RawByVoice`

In `entry_renderer_treatments`. Early-return dispatch (A001) on
`spec.treatment` to one emitter: `statement`, `inversion`, `stretto`,
`mirror_stretto` (imported from `entry_renderer_mirror` at call time) or
`fragmentation`. Any other treatment asserts: the planner emits only
these, so augmentation, diminution and the rest are not rendered here.
Each emitter builds the lead's line, then the companion's where
`cs_voice` is not None; `_add` appends a line to its part.

### `_emit_line(degrees, durations, octaves, key, start, end, pos_shift=0, alteration=None) -> list[tuple[Fraction, Fraction, int, int]]`

One part's line from `start`, onsets contiguous. Each note's diatonic
position is `octave * 7 + (degree - 1) + pos_shift` and its MIDI is
`diatonic_pos_to_midi` in the key's natural scale (`MAJOR_SCALE_ST` /
`MINOR_SCALE_ST`); the degree it carries is that position's,
`(pos % 7) + 1`, so a shifted line carries its shifted degrees (L025: no
MIDI arithmetic, no proximity). R016 at emission: a note whose
onset >= `end` is dropped (its time still passes), one crossing `end` is
truncated to `end - onset`. Asserts the three lists are the same length
(and `alteration`, when given, the same length as the degrees). An
`alteration` (the row's stored per-note semitones, from
`in_mode_alteration`) is added to each step's natural MIDI.
No raise: chromatic spelling is `spell_to_notes`', across all parts.

### `_emit_statement`

The lead states the subject from `start`; the companion plays cs1 from
`start`.

### `_emit_inversion`

The lead states the inverted subject from `start`, on the subject's
durations: `_inverted_degrees`, which is
`counterpoint.inversion_counter.inverted_subject_degrees` -- each degree
mirrored about the first, `((2 × anchor − d − 1) % 7) + 1` with
`anchor = subject_degrees[0]`, degrees only, never MIDI. The companion
plays the free counter-line `inversion_counter(pair)` constructs and
certifies against that inverted subject, on its own degrees and
durations, never the countersubject (#0368); it asserts the pair admits
one (`entry_planner_treatment.treatment_for` plans none otherwise).

### `_emit_stretto`

Asserts `spec.delay`. The lead plays
`counterpoint.stretto_tail.lead_line_with_continuation(pair, delay,
carry=spec.carry)` from `start`: the subject, then cs1's last `delay` of
sounding time over the follower's overhang (#0500), its last note held
`spec.carry` longer where the next span waits for the beat (ruling
2026-09-28). The companion restates the subject from
`start + spec.delay`. The lead's line is the one `lead_line` builds, the
line the planner seats and the stretto certifier judges; read
`stretto_tail` for how cs1's tail is sliced and joined.

### `_emit_mirror_stretto`

In `entry_renderer_mirror` (duetto_genre.md Device C). Asserts
`spec.delay`; the lead's line is `_emit_stretto`'s. The companion plays
the subject's certified MELODIC inversion from `start + spec.delay`, on
the subject's durations: `theory.harmony_degrees.melodic_inversion` of
the subject's degrees and pitch levels about its first note -- the
pitch-level transform the planner seated the follower over and the DCP
sweep certified, not `_emit_inversion`'s degree-only mirror.

### `_emit_fragmentation`

In `entry_renderer_fragment`. The subject's head -- its first `FRAGMENT_NOTES`
(`common.treatment_table.fragment_head_size`, `treatments.yaml`) --
repeated every `head_span` (the head's duration) from `start` while a
repetition starts before `end`, each repetition one diatonic step lower
(`FRAGMENT_SEQUENCE_SHIFT`, through `_emit_line`'s `pos_shift`). The
companion plays cs1's head, entering `FRAGMENT_FOLLOWER_DELAY`
(`fragment_follower_delay`, `treatments.yaml` `bass_delay`) after each
repetition's start, shifted with it. Both lines of a repetition are
truncated to that repetition's window,
`[rep_start, min(rep_start + head_span, end))`, not the entry's, so a
companion head outrunning it cannot bleed into the next repetition
(#0010). Asserts a non-empty head. Only the first cell carries the row's
stored alterations; the sequenced cells keep the local key's degrees.

### `seat_into_compass(*, raw_by_voice: RawByVoice, scoring: Scoring | None) -> None`

In `entry_renderer_register` (#0079). With a `scoring`, each part's whole
line moves by the whole-octave shift
`episode.render_grids.best_octave_shift_into_compass` picks against
`scoring.voice_compass()[part]` -- the shift minimising the line's total
breach of the compass, preferring no shift -- so degrees and contour are
kept and only the placement moves. In place, on the raw lines, so every
reader of `entry_raw` sees the seated register. Without a scoring (the
realisation gate) it does nothing.

### `spell_to_notes(*, raw_by_voice: RawByVoice, harmonic_grid: HarmonicGrid | None, scoring: Scoring | None = None) -> list[Note]`

In `entry_renderer_register`. Orders the parts ascending and each part's
tuples by onset, then spells every part together: with a grid,
`theory.grid_harmony.spell_lines` (one mode per slot, v1_3_plan item 4);
without one (the pre-grid realisation gate) the natural pitches stand.
The spelled lines are seated into the compass again
(`seat_into_compass(..., scoring=scoring)`, a no-op without a scoring).
Builds `Note(pitch, onset, duration, voice, degree)` in part order.

### `degrees_to_midi`, `apply_tonal_mutations`, `apply_treatment`, `verify_consonance` — REMOVED

None exists. Pitch is `_emit_line`'s (degree, octave) arithmetic from
`spec.octaves` (L025); no tonal answer is rendered here (the exposition
is the exordium's); a treatment is the emitter `_emit_treatment`
dispatches to; and no consonance is checked at render time -- the pair,
the inversion's counter-line and the stretto offsets are certified
before they are planned, and the realisation gate runs the checker over
`render_entry`'s notes (`entry_planner_build`). A spec naming any of
them is stale.

---

## Tests

In `tests/entry_renderer_test.py`; the window's in
`tests/entry_window_test.py`.

### `check_fragmentation_cs_stays_inside_its_repetition`
A fragmentation entry whose cs1 head outruns
`head_span - FRAGMENT_FOLLOWER_DELAY`: no part's note overlaps the next
one in that part (#0010).

### `check_stretto_lead_strikes_the_downbeat`
A stretto at `delay = 1/4`, the lead's octaves covering the subject and
`cs1_tail`: the lead strikes the claimed start at its first note's full
duration, and the follower's first onset is that start plus `delay`.

### `check_inversion_octaves_survive_register_without_tonic`
The planner's `_inversion_octaves`, over a register holding no octave of
the opening degree, returns one inverted degree and one octave per
subject note (#0011) -- a planner check kept beside the renderer's.

### The window, the parts and the stretto record (WS2)
- `entry_window`: the claimed window; a slid entry's start; an
  overhanging entry's end; both at once; MUST-REJECT an empty window
  (`start_offset >= entry_bars * bar_length + overhang`); the checker's
  entry span (`driver_spans.plan_spans`) IS the window, for a plan with
  an overhanging and a slid entry.
- `entry_parts`: the lead and its companion in insertion order; the lead
  alone (None); MUST-REJECT two companions.
- `rendered_strettos`: a `stretto` and a `mirror_stretto` get
  `(lead, companion)` with `lead_voice` kept; a statement, inversion or
  fragmentation entry is the plan's own object; a plan with no stretto
  is returned itself; the plan handed in is not mutated; MUST-REJECT a
  stretto seating no companion; MUST-REJECT a stretto already carrying
  sounding parts.
- Agreement: `render_entry` of a stretto spec sounds exactly the parts
  `rendered_strettos` records, the companion's first onset `delay` after
  the lead's (`tests/entry_renderer_test.py`).
- The block branch of `driver._render_body_stages` returns its plan
  through `rendered_strettos`; a plan with no stretto comes back as the
  same object (`tests/driver_block_strettos_test.py`).
