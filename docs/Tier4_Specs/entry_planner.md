# Spec: entry_planner.py

**Responsibility:** Plan the entry sequence — bars, voice assignments,
treatments, register targets, explicit octaves.

**File:** `src/planner/entry_planner.py`

As-built deltas from the original draft (code wins):
- **Realisation-aware treatment gate (v1.1 item 2, #0009):**
  `treatment_for` proposes from the table; `_build_entry` renders the
  proposed treatment across the anchor-candidate grid and admits it
  only if some candidate passes the piece checker, otherwise the
  entry falls back to a statement (and finally to the least-faulty
  statement candidate). The fallback is logged.
- **Seam context in the gate (v1.5 N6, #0008):** the gate renders the
  deterministic sections adjoining the entry window ahead — the
  cadence ending at the entry's start, the already-planned
  development/peroration entry ending there, and the cadence starting
  at the entry's end (`_adjacent_context_notes`) — and checks each
  candidate WITH them, counting only the faults the candidate adds
  (`_new_faults`, count-aware baseline subtraction). The cross-seam
  D013 pair walk then rejects seam parallels at selection time (the
  C_13 18.4 class: a cadence-to-entry parallel no candidate-local
  check can see). Exposition entries are excluded from context (the
  exordium recipe realises them, not render_entry).
- The pair type is `GeneratedSubjectPair` (the generator's product;
  the hand-authored SubjectPair library is retired). Stretto
  viability is `pair.stretto_offset is not None` — the generator only
  stores an offset after its stretto gates pass, so presence implies
  quality; the draft's `(offset, quality)` list does not exist on the
  generated pair.
- Registers are soft targets (L003): when a degree line does not fit
  the arc-derived register, `fit_register` widens it progressively
  (3, 6, 9, ... semitones, clamped to the instrument), then tries an
  octave shift either way, then the full instrument range, and raises
  only when the line fits nowhere on the instrument. The draft's
  single widen-by-3 ladder failed routinely near the climax, where
  arc registers are only ~7 semitones wide.
- v1 plans exactly two voices (v1_plan ruling 2).

### `align_journey_to_entries(key_journey: list[tuple[int, str]], pair: GeneratedSubjectPair, voice_count: int, cadences: list[CadenceSpec]) -> list[tuple[int, str]]`

Snap every key ARRIVAL onto a development-entry START bar (exported from
`entry_planner`; implemented in `entry_planner_alignment.py`). A new key must be
ESTABLISHED by a subject entry in that key, so each arrival is moved to the nearest
start an entry is actually placed on, ascending and distinct: `development_starts`
(`dev_start + k*(entry_bars + DEVELOPMENT_EPISODE_GAP_BARS)`, each statement ending by
the recap, the last abutted to the recap where it would strand a gap shorter than
`MIN_EPISODE_BARS` -- the grid `_append_development_entries` walks) and the recap bar
(`_recap_bar`, which ties the peroration to the tonic return). An arrival on a start
no statement fits (a 2-bar subject one bar before the recap) fell inside an episode
(#0468). Then NO entry and NO episode straddles a
key change: every note's degree frame matches its slot's key, so the engraver spells
it (`output/spelling.py`) and the checker raises no cross-key naturalisation clang
(the `unwarranted_chromatic` a straddle produced). The journey's KEY SEQUENCE (L017,
from the brief) is untouched — only the bars move, and they were a proportional
centre, not a stamp (`key_planner.allocate_key_bars`). Must run BEFORE `plan_entries`
/ `plan_episodes` / `plan_harmonic_grid` so all three read the aligned bars. Returns
`key_journey` unchanged when it has <= 1 arrival.

The imitative model applies this through its `align_journey` override
(`composition_model/imitative.py`), which `formal_planner` calls after `plan_spine`
and before both `build_spans` and the trace — so the aligned journey is the
single source of truth and the trace's `L1 KeyJourney` line shows the aligned bars.
The base `CompositionModel.align_journey` is a no-op (the proportional journey
stands) for models that do not establish keys by subject entry.

### `plan_entries(key_journey: list[tuple[int, str]], cadences: list[CadenceSpec], arc: DramaturgicArc, pair: GeneratedSubjectPair, voice_count: int, total_bars: int, scoring: Scoring, entry_voice_order: list[int] | None = None) -> list[EntrySpec]`

Returns a list of EntrySpecs covering the exposition, development, and
peroration.

**Exposition:** One entry per voice. Entry `i` is assigned to
`entry_voice_order[i]`. If `entry_voice_order` is None, defaults to
`[0, 1, ..., voice_count-1]` (ascending). `entry_voice_order` must be
a permutation of `range(voice_count)`; raises `ValueError` otherwise.
First entry at bar 1. Successive entries separated by
`ceil(subject_bars)` bars where
`subject_bars = sum(pair.subject_durations) / pair.bar_length`.
All exposition entries use treatment `"statement"`.

Note: for 3–5 voice fugues the opening voice is musically significant
(bass-first = learned/solemn; soprano-first = bright/dance-like).
The caller should derive `entry_voice_order` from the affect or pass
None to accept the default.

**Development:** The subject re-enters on a DENSITY GRID across the whole
development span -- one entry every `entry_bars + DEVELOPMENT_EPISODE_GAP_BARS`
bars (the gap floored at 2 so each connective episode has >= 2 knots), keyed by
the journey so the subject travels the tour keys. Grounded in the Bach two-part
inventions (BWV 775/780: ~1 entry per 3 bars, ~30% inverted). The grid runs from
the end of the exposition to the reserved peroration bar. This REPLACES the former
"one entry 1 bar after each intermediate cadence" rule: `continuous_flow` (the
imitative-form default) removes interior cadences, and a real invention re-enters
far more densely than its cadences allow (the old rule left ~3 entries in 32 bars
over 6-9 bar static-tonic episodes -- the noodling root). Device chosen by
`treatment_for("development", tension, voice_count, pair, dev_index)`: prime
between, INVERSION on a rotating ~1/3 schedule (`INVERSION_DEV_PERIOD`), STRETTO
near the dramaturgic peak (`STRETTO_DEV_TENSION`); an inversion is admitted only when
`counterpoint.inversion_counter(pair)` constructs a free counter-line against the inverted subject
(#0368), else that entry is a statement, as a stretto needs a certified offset; augmentation/diminution are
fugue devices, not deployed on the invention arc. Lead voice cycles the lead
schedule. When the chosen treatment is `"stretto"`, set `spec.delay` to the best
viable offset; for all other treatments, set `spec.delay = None` (domain.md: delay
is None iff treatment != "stretto").

**Peroration:** One entry ending `DOMINANT_PREP_BARS_FINAL` (2) bars
before the final cadence begins (v1.2 Phase H item 4): the gap left
behind becomes an episode the harmonic grid overrides into the
dominant preparation of the close (V/V then a V pedal). When the
shifted position does not fit (below bar 1, or colliding with a
cadence or an earlier entry), the entry falls back to a position that
still reserves `DOMINANT_PREP_BARS_INTERMEDIATE` (1) bar,
`final_start - entry_bars - 1` -- one bar of V pedal before the close.
When *neither* reservation fits, **no peroration entry is placed**: the
bars before the cadence stay episode-owned and the grid overrides them
into the close's preparation. The pre-#0035 flush fallback
(`final_start - entry_bars`, leaving zero episode bars) is gone -- it
left the terminal PAC with no bar for its preparation, so
`_apply_dominant_prep` skipped the dominant preparation entirely
(finding #0035). A terminal PAC's preparation is a reserved obligation
(D002), not discretionary fill. Treatment chosen by
`treatment_for("peroration", tension, voice_count, pair)`.
Same `delay` assignment rule as development.
Peroration lead voice: the alternation continues from development.
Treat the peroration entry as index `len(development_entries)` in the
combined development+peroration sequence: even index -> voice 0;
odd index -> voice 1.

**entry_bars:** For every EntrySpec constructed, set
`entry_bars = ceil(sum(pair.subject_durations) / pair.bar_length)`.
This value is constant for all entries in a plan (it depends only on
the pair, not on bar position or treatment) and is used by `note_writer`
to compute section extents without receiving `pair`.

**Register — active voices only:** For the lead voice and each CS voice
active in this entry (the one CS voice assigned by the pairing logic),
derive an initial `register` from `arc_planner.register_target`. Silent
voices (present in the piece but not participating in this entry) are
**not** included in `spec.register`. The register dict's keys are exactly
`{lead_voice} | {active_cs_voice}` — matching the domain.md invariant
on `EntrySpec.register`.

**Octave assignment:** After the register dict is finalised, compute
`spec.octaves` for each active voice using `assign_octaves`.

- For statement, imitation, augmentation, diminution, fragmentation,
  dialogue_invert: `spec.octaves[lead_voice] = assign_octaves(pair.subject_degrees, local_key, spec.register[lead_voice])`.
  `spec.octaves[cs_voice] = assign_octaves(pair.cs_degrees, local_key, spec.register[cs_voice])`.

- For stretto: `spec.octaves[lead_voice]` as above. For the CS voice:
  `spec.octaves[cs_voice] = assign_octaves(pair.subject_degrees, local_key, spec.register[cs_voice])`
  (the stretto imitating voice plays the subject, so octaves are assigned
  over the subject degree sequence in the CS register).

- For inversion: compute the inverted degree sequence first:
  `anchor_degree = pair.subject_degrees[0]`;
  `inv_degrees = [((2 * anchor_degree - d - 1) % 7) + 1 for d in pair.subject_degrees]`.
  Assign `forward_octaves = assign_octaves(pair.subject_degrees, local_key, spec.register[lead_voice])`.
  `anchor_midi = degree_and_octave_to_midi(anchor_degree, forward_octaves[0], local_key, raise_lt)`.
  For each inverted degree `inv_d` at index `i`, find octave `o` that minimises
  `abs(degree_and_octave_to_midi(inv_d, o, local_key, raise_lt) - (2 * anchor_midi - degree_and_octave_to_midi(pair.subject_degrees[i], forward_octaves[i], local_key, raise_lt)))`.
  `spec.octaves[lead_voice] = [o_0, o_1, ..., o_n]` (the inversion octaves).
  `spec.octaves[cs_voice]` as per statement case, over the FREE COUNTER-LINE's degrees and pitch levels
  (`counterpoint.inversion_counter`, #0368), never the countersubject's: Bach sets free counterpoint
  against an inverted subject (19 of 23 tolerant statements, none the countersubject inverted).
  The renderer's `apply_treatment` for inversion reads these stored octaves
  directly; it does not recompute them.

**Register separation check (S10):** After deriving registers for all
active voices in this entry, assert that for every pair of voices
(voice i, voice j) where voice i is higher-pitched than voice j by
instrument assignment — i.e. `scoring.preferences[i]` ranks higher
than `scoring.preferences[j]` — the minimum MIDI pitch of voice i's
register exceeds the minimum MIDI pitch of voice j's register by at
least 3 semitones. If not, raise `ValueError` naming the two voices
and their computed register bounds. The arc_planner and scoring are
responsible for producing non-overlapping registers; this check is a
precondition enforcement, not a correction.

Then call `register_fits`. If `register_fits` returns False, attempt the
following adjustments in order before raising:
1. Try the other orientation (CS above subject instead of subject above CS).
2. Widen the register by ± 3 semitones (keeping within instrument sounding range).
3. Try the adjacent octave (shift the register centre up or down one octave).

If all three adjustments fail, raise `ValueError` naming the voice,
the key, and the bar. This raise indicates an inconsistent plan — a
subject that genuinely cannot be placed in any octave that fits the
instrument and the arc register target. It is not a routine musical
situation.

**Register proximity check (S11):** After S10 passes, assert that for
every pair of active voices (higher voice i, lower voice j), the gap
between the floor of the higher register and the ceiling of the lower
register does not exceed 16 semitones:
`register[i][0] - register[j][1] <= 16`.
If this is violated, compress the registers toward each other in equal
steps of 1 semitone (raising `register[j][1]`, lowering `register[i][0]`)
until the gap is <= 16, stopping before either register narrows below 7
semitones or the S10 non-overlap invariant (>= 3 semitones between
`register[i][0]` and `register[j][1]`) would be broken. If compression
cannot satisfy both the 7-semitone minimum width and the 16-semitone
proximity bound simultaneously, raise `ValueError` naming the two voices,
their arc-derived registers, and the gap. A gap above 16 semitones places
the voices more than a major tenth apart at their closest approach, which
in a two-voice keyboard texture produces independent monodies rather than
counterpoint.

No entry may overlap with a cadence's bar range. If a development entry
would land inside a cadence, it is shifted 1 bar earlier.

### `treatment_for(section: str, tension: float, voice_count: int, pair: SubjectPair) -> str`

Stretto is only returned if `pair.stretto_offsets` is non-empty and
`max(q for _, q in pair.stretto_offsets) >= 0.6`. If stretto is
unviable, the next row in the table applies. At development tension
>= 0.7 with stretto unviable, "next row" yields "inversion": return
"inversion" regardless of the [0.5, 0.7) range on the inversion row.
The tension range on each row is the primary selection condition only,
not a guard on fallback behaviour.

| section        | tension          | voice_count | result          |
|---|---|---|---|
| "exposition"   | any              | any         | "statement"     |
| "development"  | >= 0.7           | >= 2        | "stretto"*      |
| "development"  | 0.5 <= t < 0.7   | >= 2        | "inversion"     |
| "development"  | 0.3 <= t < 0.5   | any         | "fragmentation" |
| "development"  | < 0.3            | any         | "statement"     |
| "peroration"   | >= 0.6           | >= 2        | "stretto"*      |
| "peroration"   | < 0.6            | any         | "statement"     |

\* Subject to stretto viability check above.

All returned strings are valid `EntrySpec.treatment` values from the
treatment vocabulary.

### `register_fits(pair: SubjectPair, spec: EntrySpec, scoring: Scoring) -> bool`

Returns True if there exists at least one octave transposition of the
subject degrees and one of the CS degrees such that every note of each
voice lies within:
- `spec.register[voice]`, and
- the sounding range of the assigned instrument.

Checks both orientations (subject above CS and CS above subject).

### `assign_octaves(degrees: list[int], key: str, register: tuple[int, int]) -> list[int]`

Returns a list of octave integers, one per degree, using a greedy
nearest-octave strategy.

Algorithm:
1. Let `lo, hi = register`. `centre = (lo + hi) // 2`.
   `raise_lt = (parse_key(key)[1] == "minor")`.
2. For the first degree, try every octave from `MIDI_OCTAVE_MIN` to
   `MIDI_OCTAVE_MAX`. Pick the octave `o` such that
   `degree_and_octave_to_midi(degrees[0], o, key, raise_lt)` is closest
   to `centre` and the resulting pitch is within `[lo, hi]`.
   Raises `ValueError` if no octave satisfies the range constraint.
3. For each subsequent degree at index `i`, compute `prev_midi` from
   the previous degree and its assigned octave. First enumerate only
   octaves whose resulting pitch lies within `[lo, hi]`; among those,
   pick the one nearest to `prev_midi`. If no in-register octave exists,
   expand the search to include pitches in `[lo - 12, hi + 12]`
   (one-octave tolerance beyond the target). If still no octave is found
   within that extended range, pick the globally nearest octave regardless
   of register. Among ties at any stage, prefer the lower octave.
   This policy keeps subsequent notes inside the register wherever melodic
   motion permits, preventing indefinite drift.
4. Return the list of octaves.

This is L025-compliant: every MIDI pitch is computed from an explicit
(degree, octave) pair, not from proximity or bounds inference.

### `octave_placement(degrees: list[int], key: str, register: tuple[int, int]) -> int`

Returns the MIDI pitch of the first note. Delegates to `assign_octaves`:
`return degree_and_octave_to_midi(degrees[0], assign_octaves(degrees, key, register)[0], key, (parse_key(key)[1] == "minor"))`.
Raises `ValueError` if no octave keeps the first note within `register`.
Retained for `register_fits` compatibility.

---

## Design Decisions

**Vertical placement is role-aware (register-collision fix, 2026-07-18).**
`_fit_and_assign` anchors the counter voice a clean interval from the lead's realised
opening pitch, on the side its ROLE demands: a higher-role CS (lower voice index) rides
ABOVE the lead, a lower-role CS below. Anchoring below unconditionally collapsed the upper
voice into the lower's octave whenever the LOWER voice led the subject (the answer's soprano
CS over a bass-led subject must ride above it, invertible counterpoint). The development
realisation gate (`_search_anchor_grid`) then adds a **register-collision tiebreaker**
(`entry_planner_crossing.muddy_crossing_count`) ranked AFTER errors/warnings: among fault-equal
candidates it prefers the one whose two voices do not smear (interval outside the open band
(-octave, minor-third)), so it never trades a clean vertical for a fault and ignores clean
octave crossings. STRETTO is EXEMPT -- its vertical is the canon's device, not a free register
choice, and optimising it drove the follower to a register extreme that broke the
(episode-planned-later, grid-invisible) entry seam (historically a ricercar physical-leap
regression, before that ceiling was excised). This
covers the ENTRY register only; the episode voice-exchange smear is a separate subsystem
(workflow/findings/0169).

**Peroration stretto is unreachable for the standard 22-bar invention.**
The peroration tension is approximately 0.3, below the 0.6 stretto
threshold. The row is intentionally retained — it is reachable for
longer genres (fugue: 48 bars) where the final descent is a smaller
fraction of the whole. For invention it silently produces "statement",
which is correct: a plain final entry is the canonical invention
peroration. No change required.

**Inversion in development (tension 0.5–0.7) is a deliberate heuristic.**
Inversion at this tension level produces a more relaxed character than
the subject, which fits a mid-development passage. This is a musical
judgement, not a derivation from rules. It is the intended behaviour.

---

## Tests

### `test_plan_entries_first_bar_is_one`
Assert the first EntrySpec has `bar == 1`.

### `test_plan_entries_voice_order_respected`
For `entry_voice_order=[1, 0]` with `voice_count=2`: assert the first
EntrySpec has `lead_voice == 1` and the second has `lead_voice == 0`.

### `test_plan_entries_voice_order_default`
For `entry_voice_order=None` with `voice_count=2`: assert the first
EntrySpec has `lead_voice == 0`.

### `test_plan_entries_voice_order_invalid`
For `entry_voice_order=[0, 0]` with `voice_count=2`: assert `ValueError`
is raised (not a permutation).

### `test_plan_entries_exposition_treatment`
Assert all exposition entries have `treatment == "statement"`.

### `test_plan_entries_at_least_voice_count`
Assert `len(entries) >= voice_count`.

### `test_plan_entries_no_overlap_with_cadences`
For every EntrySpec, assert no bar in the entry's range overlaps any
CadenceSpec's bar range.

### `test_plan_entries_register_fits`
For every EntrySpec in the result, assert `register_fits(pair, spec,
scoring)` is True.

### `test_plan_entries_register_keys_active_only`
For a 2-voice plan: assert every EntrySpec has `len(spec.register) == 2`
and `spec.lead_voice in spec.register.keys()`.

### `test_plan_entries_entry_bars_set`
For every EntrySpec in the result, assert
`spec.entry_bars == ceil(sum(pair.subject_durations) / pair.bar_length)`.

### `test_treatment_for_development_high`
With a pair whose `stretto_offsets` contains a quality >= 0.6:
assert `treatment_for("development", 0.8, 2, pair) == "stretto"`.

### `test_plan_entries_stretto_delay_set`
With a pair whose `stretto_offsets` is non-empty and max quality >= 0.6,
for any development EntrySpec with `treatment == "stretto"`:
assert `spec.delay == max(pair.stretto_offsets, key=lambda t: t[1])[0]`.

### `test_plan_entries_non_stretto_delay_none`
For any EntrySpec with treatment other than `"stretto"`:
assert `spec.delay is None`.

### `test_treatment_for_development_high_no_stretto`
With a pair whose `stretto_offsets` is empty:
assert `treatment_for("development", 0.8, 2, pair) == "inversion"`.

### `test_treatment_for_development_low`
Assert `treatment_for("development", 0.2, 2, pair) == "statement"`.

### `test_treatment_for_peroration_high`
With a pair whose `stretto_offsets` contains a quality >= 0.6:
assert `treatment_for("peroration", 0.7, 2, pair) == "stretto"`.

### `test_treatment_for_peroration_high_no_stretto`
With a pair whose `stretto_offsets` is empty:
assert `treatment_for("peroration", 0.7, 2, pair) == "statement"`.

### `test_register_fits_true`
For generous register bounds, assert `register_fits` returns True.

### `test_register_fits_false`
For a 2-semitone register, assert `register_fits` returns False.

### `test_octave_placement_centres`
For degree 1 in "C", register (60, 84): assert pitch is in [60, 72].

### `test_octave_placement_impossible`
For register (61, 62): assert `octave_placement` raises `ValueError`.

### `test_plan_entries_register_adjustment_widens`
Construct a scenario where the initial register target is too narrow
for the subject; assert `plan_entries` succeeds (does not raise) and
the resulting register is wider than the initial target.

### `test_plan_entries_registers_non_overlapping`
Construct a `Scoring` whose `arc_planner.register_target` would return
overlapping registers for voice 0 (high) and voice 1 (low) at bar 1 —
e.g. both centred near MIDI 60. Assert that `plan_entries` raises
`ValueError` naming the two voices and their register bounds, rather
than silently producing an overlapping plan.

### `test_assign_octaves_subsequent_prefers_register`
Construct a register `(60, 72)` and a degree sequence whose second degree
would be nearest to the previous pitch at an octave below the register
floor (e.g. degrees [5, 1] in "C": degree 5 at octave 4 = G4 = 67;
nearest degree 1 globally is C4 = 60, which is in register; the octave
below, C3 = 48, is outside). Assert `assign_octaves` returns octave 4
for degree 1 (pitch 60), not octave 3 (pitch 48).

### `test_plan_entries_register_too_far_apart_raises`
Construct a `Scoring` and arc whose `register_target` returns
`(72, 84)` for voice 0 and `(36, 48)` for voice 1 at bar 1 —
a gap of 24 semitones (72 - 48 = 24). Assert that `plan_entries`
raises `ValueError` naming the two voices and the gap, because
compression cannot close a 24-semitone gap without violating the
minimum register width or the S10 non-overlap invariant.

### `test_plan_entries_register_proximity_compresses`
Construct a `Scoring` and arc whose `register_target` returns
`(68, 80)` for voice 0 and `(48, 60)` for voice 1 at bar 1 —
a gap of 8 semitones (68 - 60 = 8), within the 16-semitone limit.
Assert `plan_entries` succeeds and `register[0][0] - register[1][1] <= 16`
for the resulting EntrySpec.
