# Spec: episode_renderer.py (ARCHIVED 2026-09-15, operator ruling)

> **SUPERSEDED (noted 2026-09-15)** by `episode_renderer_v2.md` (its line 9: the old machinery is
> entirely replaced by the episode solver), which `src/episode/episode_renderer.py` cites. None of
> `transpose_fragment`, `fill_weak_beats`, `find_hidden_fifths`, `find_parallels` or
> `substitute_passing_tone` is defined in `src/`. The `data/figuration/diminutions/` vocabulary
> described below is still live, but its reader is now `src/episode/figure_select_tables.py` (see
> `data/figuration/_readme.md`). Kept for history.

**Responsibility:** Render an EpisodeSpec to Notes by repeating the fragment
at the specified transposition interval and filling weak beats from the
diminution vocabulary. One-step parallel substitution when needed.
No musical decisions. No search.

**File:** `episode_renderer.py`
**Data:** `data/figuration/diminutions/` (diminution vocabulary; one file per interval group)

---

## Cascade status (L025)

This file is updated for L025. `degrees_to_midi` is removed; all pitch
computation uses `degree_and_octave_to_midi` via `spec.octaves`. The
`prior_notes` parameter is removed from `render_episode` (its only
purpose was feeding `degrees_to_midi`). Passing tones in `fill_weak_beats`
derive their octave from the bounding strong notes' MIDI pitches, which
are known because the strong notes come from `spec.octaves`.

---

## Diminution vocabulary

The vocabulary is loaded at module initialisation from all `*.yaml` files
in `data/figuration/diminutions/`. Each file covers one interval group
(e.g. `step_up.yaml`, `sixth_down.yaml`). Every file carries a top-level
`delta` integer field (the signed diatonic step count this group covers)
and an `entries` list containing the figure dicts. The loader reads
`delta` as the dict key; no name-to-integer mapping is required.

The covered delta range is −7 through +7. Fragments extracted from valid
subject pairs have delta ∈ [−6, +6] (degrees are bounded to [1, 7]);
the ±7 entries (octave_up, octave_down) provide a defensive margin.
The `validate_pair` invariant (check 5) guarantees this bound holds.

For each pair of consecutive strong-beat notes `a` → `b`:
- Compute `delta = b_degree - a_degree` (signed diatonic steps, using
  the 1-based degree convention; differences wrap through the scale).
- Assert that `delta` is in the range [−7, +7]. This assert fires only
  if the subject-span invariant has been violated upstream; it is
  defensive, not routine.
- Look up the first entry in the vocabulary for that delta whose
  `cadential_safe` is True if near a cadence, or the first entry
  otherwise.
- If the resulting passing tone creates a parallel fifth or octave
  with the other voice, try the next entry in the vocabulary.
  If all entries create parallels, keep the strong-beat note (sustain).
  Sustain always resolves a parallel because it produces oblique motion,
  which cannot be a parallel fifth or octave.

The `degrees` field in the YAML is a list of degree offsets from the
starting pitch. The final degree equals `delta`.

---

## Functions

### `render_episode(spec: EpisodeSpec, pair: SubjectPair, scoring: Scoring, bar_length: Fraction) -> list[Note]`

Returns all notes for both voices in this episode.

Register source: episode pitches come from `spec.octaves[voice][i]`, the
base octave for fragment position `i`, plus the `octave_offset` returned
by `transpose_fragment` for bar `b`: `final_octave = spec.octaves[voice][i] + octave_offset`.
The full pitch is `degree_and_octave_to_midi(degree, final_octave, key, raise_lt)`
where `raise_lt = (parse_key(spec.from_key)[1] == "minor")` for the current
bar's key. `spec.register` carries range bounds for zone documentation only;
it is not used for pitch computation.

Steps for each bar `i` (0-based) in the episode:
1. Compute transposed fragment for the lead voice:
   `degree_tuples = transpose_fragment(spec.fragment_degrees, i * spec.transposition_per_bar)`.
2. Compute imitating voice's bar index:
   `lag = spec.imitation_offset / bar_length` (in bars, may be fractional).
   The imitating voice plays the fragment from bar `i - lag`; if that
   index < 0 the imitating voice rests.
3. For each `(degree, octave_offset)` tuple at fragment position `j` from `degree_tuples`,
   compute `final_octave = spec.octaves[voice][j] + octave_offset` and
   `pitch = degree_and_octave_to_midi(degree, final_octave, local_key, raise_lt)`.
   `local_key` is the key active at bar `start_bar + i` from the key journey
   (use `spec.from_key` for bar 0, `spec.to_key` for the last bar;
   for intermediate bars use `spec.from_key` unless the key has changed,
   which is the not-tracked case per the domain invariant — use `spec.from_key`
   throughout unless `to_key` differs and this is the last bar).
4. Place fragment degrees on strong beats; fill weak beats via
   `fill_weak_beats`.
5. Assert beat-1 coverage: for each bar, verify that at least one voice
   has a sounding note at beat 1 of that bar (onset <= bar_onset and
   onset + duration > bar_onset). If both voices are silent at beat 1
   of any bar, raise `ValueError` naming the bar number (1-based).
   This covers the aligned-silence scenario (S08) without requiring a
   Rest type in the domain.
6. Check parallels between voices via `find_parallels`; resolve each
   via `substitute_passing_tone`.
7. Check hidden fifths between voices via `find_hidden_fifths`; resolve
   each via `substitute_passing_tone` using the same strategy as for
   open parallels.

**Single-pass rationale:** `find_parallels` and `find_hidden_fifths` are
each run once before substitution begins. A substitution at onset T may
introduce a new parallel or hidden fifth at a different onset T' not in
the original list. This is accepted by design: multi-pass iteration risks
oscillation (fix at T re-introduces fault at T', fix at T' re-introduces
fault at T) with no guaranteed termination. The sustain fallback guarantees
that the resolved onset T remains fault-free after substitution. New
faults at T' introduced by substitution are accepted as a known limitation
of single-pass resolution.

After assembling all notes for the full episode, compute the fill rate:
`filled_beats / total_weak_beats` across all bars of the episode, where
`filled_beats` is the number of weak-beat slots that received a passing
tone (not a sustain) and `total_weak_beats` is the total number of
weak-beat slots across all bars and both voices. If the episode is
longer than 1 bar, assert that `fill_rate >= 0.5`. If the episode is
exactly 1 bar, log a WARNING (do not assert) if `fill_rate < 0.5`. A
fill rate below 0.5 in a multi-bar episode indicates a subject pair so
constrained that fallback is invoked on more than half of all weak
beats; such a pair should have been rejected at `validate_pair` time.
The assert is a safety net, not a design guarantee.

Returns all notes with absolute onsets:
`bar_onset = (spec.start_bar - 1 + i) * bar_length`.

Before returning, apply the R016 time-window contract: the episode's
`end_offset = (spec.start_bar - 1 + spec.bars) * bar_length`. Any note
whose onset >= end_offset is dropped. Any note whose onset + duration
> end_offset has its duration truncated to end_offset - onset. Assert
no returned note violates the boundary.

### `transpose_fragment(degrees: list[int], diatonic_steps: int) -> list[tuple[int, int]]`

Returns degrees shifted by `diatonic_steps`. Each shifted degree is
reduced mod 7 into [1, 7]; the octave displacement is tracked separately
as a signed integer (0 = no displacement, +1 = one octave up, etc.).

Returns `list[tuple[int, int]]` where each tuple is `(degree, octave_offset)`.
This internal type is used only within `episode_renderer.py`. Callers
within this module add `octave_offset` to the stored base octave from
`spec.octaves[voice][i]` to produce the final octave passed to
`degree_and_octave_to_midi`.

### `fill_weak_beats(strong_notes: list[Note], bar_length: Fraction, key: str, voice: int, vocab: dict) -> list[Note]`

Returns `strong_notes` plus passing tones on weak beats.

Weak beats:
- 4/4: onsets mod bar_length in {`Fraction(1, 4)`, `Fraction(3, 4)`} (beats 2 and 4).
- 3/4: onsets mod bar_length in {`Fraction(1, 4)`, `Fraction(1, 2)`} (beats 2 and 3).

For each gap between consecutive strong notes `a` and `b`, compute
`delta` and select from `vocab[delta]`. Only as many passing tones
as there are weak beat slots are used. Degree offsets in `vocab[delta]`
are applied from `a`'s degree upward (or downward for negative delta).

Asserts that `delta` is in the vocabulary before the lookup. If it is
not, this indicates a vocabulary gap and is a programming error. The
assert message must name the missing delta value.

**Passing-tone octave derivation (L025):** Strong notes arrive with known
MIDI pitches (from `spec.octaves` + `octave_offset`). For each passing-tone
degree `pt_deg`, compute `pt_pitch_class = degree_to_pitch_class(pt_deg, key, raise_lt)`.
Find octave `o` such that `pitch = (o+1)*12 + pt_pitch_class` is between
`pA` and `pB` (the preceding and following strong-beat MIDI pitches). If
both directions are equidistant (unison case), use the same pitch as `pA`
(sustain). This is not proximity-based octave inference: the strong-note
MIDI pitches are fully determined by `spec.octaves`; the passing-tone
octave is the unique value that keeps the tone between them.

**Augmented second check (S01):** After selecting a candidate passing
tone degree from the vocabulary, compute the chromatic interval between
the preceding strong-beat note's pitch class and the candidate's pitch
class. Use `music_math.degree_to_pitch_class(candidate_degree, key,
sharpen_leading_tone=True)` and subtract the preceding note's pitch
class (mod 12). If the result equals 3 semitones (augmented second),
skip that vocabulary entry and try the next one. If all vocabulary
entries for this delta produce an augmented second, use sustain (the
same last-resort as a parallel fifth) and log the substitution via the
logging module, naming the key, the preceding degree, and the delta.
This check is applied per candidate entry in the vocabulary iteration
loop, before the parallel-fifth check.

### `find_hidden_fifths(voice_a: list[Note], voice_b: list[Note]) -> list[Fraction]`

Returns onset times where both voices move in the same direction
compared to their preceding notes and arrive on a perfect fifth
(7 semitones mod 12) or octave (0 semitones mod 12).

Uses the same union-of-onsets sampling as `find_parallels`: sample at
every onset in the union of voice_a and voice_b onset times. At each
sampled onset, determine the current pitch of each voice by the most
recent note whose onset is <= the sample time (sustain semantics).
Compare each voice's current pitch with its preceding sample pitch to
determine direction (up, down, or stationary). Both voices must be
non-stationary and moving in the same direction. The vertical interval
at the current sample must be a perfect fifth (7 semitones mod 12) or
octave (0 semitones mod 12).

Returns the list of onset times where this condition holds. Does not
filter by phrase position; hidden fifths are checked uniformly.

### `find_parallels(voice_a: list[Note], voice_b: list[Note]) -> list[Fraction]`

Returns onset times where voice_a and voice_b form a parallel fifth
or octave.

Implementation follows D013: checking at attack points of either voice
alone misses cases where one voice sustains while the other attacks.
Sample at the **union** of all onset times from both voices. At each
sampled onset, determine the current pitch of each voice by taking the
most recent note whose onset is <= the sample time (sustain semantics).
Then apply the standard parallel check: both voices move in the same
direction compared to the previous sample, and the vertical interval
before and after is a perfect fifth (7 semitones) or octave (12 semitones).

Uses semitone intervals from `counterpoint_rules.yaml`:
`consonant_perfect: [0, 7, 12]`.

### `substitute_passing_tone(note: Note, other_note: Note, delta: int, vocab: dict, key: str) -> Note`

Returns a replacement for `note` that avoids the parallel.

Strategy follows the R014 constraint relaxation hierarchy:
1. Try the next alternative in `vocab[delta]` (avoids ugly leap).
2. If none remains, try the upper diatonic neighbour (consecutive-leap
   relaxation).
3. If that also creates a parallel or hidden fifth, try the lower diatonic
   neighbour (step-recovery relaxation).
4. If all three fail, return `note` unchanged — parallel accepted as a
   last resort (R014 level 3). Log the acceptance via the logging module.

All substitutions must also satisfy R015: the candidate note must be
approachable by step from the preceding strong-beat note and left by
step toward the following strong-beat note. If a candidate violates R015,
skip it and continue down the strategy list. (R015)

**Voice-crossing check (Finding 2):** For each candidate (including
sustain), compute whether the candidate pitch crosses the other voice's
concurrent pitch (the pitch of `other_note` at the same onset). Voice
crossing is defined as the candidate pitch being lower than `other_note.pitch`
if `note.voice` is the higher-assigned voice, or higher than `other_note.pitch`
if `note.voice` is the lower-assigned voice. If a candidate causes voice
crossing, skip it and continue down the strategy list (R014 level 2).
If sustain also causes voice crossing, accept it anyway and log a WARNING
naming the voices and pitches: this indicates an upstream register-overlap
error that `plan_entries` should have caught.

---

## Tests

### `test_render_episode_two_bars_note_count`
For a 2-bar episode with a 4-note fragment at crotchet durations in 4/4:
assert total note count >= 8 (4 notes × 2 bars × 2 voices, plus passing
tones).

### `test_render_episode_imitation_lag`
Assert imitating voice's first note has onset == `episode_onset +
spec.imitation_offset`.

### `test_render_episode_no_parallels`
Assert `find_parallels` returns an empty list for the notes produced
from a standard pair.

### `test_render_episode_uses_spec_register`
Assert that pitches for both voices fall within `spec.register[voice]`
bounds. (Verifies that spec.register is the register source, not the
instrument sounding range.)

### `test_render_episode_fill_rate_assert`
Construct a 2-bar episode where the subject pair is pathologically
constrained such that `fill_weak_beats` falls back to sustain on every
weak beat. Assert that `render_episode` raises `AssertionError` (fill
rate < 0.5 in a multi-bar episode). Construct a 1-bar version of the
same episode and assert it does not raise but emits a WARNING.

### `test_render_episode_no_silent_bars`
Construct an episode spec where both voices would be silent at beat 1
of bar 2 (e.g. imitation offset places both voices' fragment starts
after beat 1). Assert that `render_episode` raises `ValueError` naming
bar 2.

### `test_transpose_fragment_up_one`
For degrees [1, 3, 5], transposing +1: assert degrees are [(2,0), (4,0), (6,0)].

### `test_transpose_fragment_wraps`
For degrees [6, 7], transposing +2: degree 6+2=8, wraps to (1, +1).
Assert result[0] == (1, 1).

### `test_fill_weak_beats_third`
For strong notes at degrees 1 and 3 (a third), one weak beat between:
assert passing tone is degree 2.

### `test_fill_weak_beats_unison`
For strong notes both at degree 3, one weak beat: assert no passing
tone is inserted (note is sustained or rested).

### `test_fill_weak_beats_asserts_on_missing_delta`
Construct a scenario with a delta outside the vocabulary (e.g. delta=6
before the seventh entries are added); assert `fill_weak_beats` raises
`AssertionError` naming the missing delta.

### `test_fill_weak_beats_no_augmented_second`
Construct a scenario in a minor key (e.g. `"Am"`) where the vocabulary
would otherwise produce a passing tone on scale degree 6 between degrees
5 and 7 (a minor sixth to leading tone, producing an augmented second
in natural minor). Assert that `fill_weak_beats` does not emit degree 6
as a passing tone and instead uses sustain or an alternative entry.
Assert the logged substitution message is present.

### `test_find_parallels_detects_fifth`
Construct two voices both moving into a fifth at the same onset in the
same direction; assert that onset is in the result.

### `test_find_parallels_oblique_not_parallel`
One voice stationary; assert empty result.

### `test_substitute_passing_tone_resolves`
Assert the substituted note does not create a parallel fifth with
`other_note`.

### `test_find_hidden_fifths_detects_direct_fifth`
Construct two voices that both move upward from their preceding pitches
and land on a perfect fifth (e.g. voice_a moves C4→G4, voice_b moves
F3→C4). Assert that the onset of the arrival is in the list returned by
`find_hidden_fifths`.
