# Ticks -- the integer carrier for whole-note time

Operator, 2026-10-08: *"python Fraction is expensive. we need a faster alternative. devise one that
uses int ticks internally. add tests that guarantee bit-identical behaviour to Fraction. sorted(s)
wherever a set of durations is iterated."* His sketch (the hash by the grid's modular inverse,
`str` by one gcd) is the identity layer, built as given.

## S1 What it is

`common.ticks.Ticks` holds a whole-note-unit value as ONE int, its count on a grid of
**3840 ticks per whole note** (960 per crotchet; `common.constants_ticks`). The unit convention
(`Fraction(1, 4)` = crotchet, `common.domain`) is unchanged: `Ticks(1, 4)` is the crotchet. The
grid is `2^8 * 3 * 5`, so every value `definitions.md` S1.1 admits, every triplet and quintuplet
subdivision of one, the cadence retrieval grid (1/192), the subject lattice (1/16) and the
analysis grids that feed the engine (16, 32, 64) are integer tick counts. Nothing in `src/`
constructs a time value off it: the only denominators in the tree that do not divide 3840 are
seconds (`EXEMPLAR_SPAN_SECONDS` = 120/93), the mix ride step (1/1024) and the fill percentages
(60/100), none of which is time in whole notes and none of which converts.

## S2 The contract: bit-identical to Fraction

A `Ticks` and the equal `Fraction` are indistinguishable wherever they meet:

- `==` and `hash` agree in both directions, so a `Ticks` finds the `Fraction` key in a dict and
  collapses with it in a set. The hash is CPython's own rational hash computed with the GRID's
  modular inverse in place of the reduced denominator's: the same residue, because the grid is a
  multiple of every reduced denominator. Memoised as CPython memoises `_hash_algorithm`.
- `str`, `format`, `float`, `int`, `floor`, `ceil`, `trunc`, `round`, `bool`, `abs`, unary `-`,
  `numerator`, `denominator`, `as_integer_ratio`, `limit_denominator`: the Fraction's answer.
- `+ - * // % divmod **` and the six comparisons against a `Ticks`, a `Fraction`, an int or a
  float on either side: what the two Fractions answer. `Fraction` yields to `Ticks` for an operand
  it does not know, and reads a `Ticks` through its ratio (`Ticks` is registered a
  `numbers.Rational`), so mixed code during the migration computes the same value whichever side
  owns the operator.
- `repr` is honest (`Ticks(3, 8)`), the one visible difference; nothing in the engine's output
  writes a repr.

Two departures, by design (both settled at step 1 below, when the first strict rule refused a
weave site that divides a cell by its piece count -- a geometric target that may leave the grid):

1. **Constructing a time off the grid is refused, never rounded; arithmetic never refuses.**
   `Ticks(1, 7)`, `Ticks(0.1)`, a Note whose onset is 1/7, raise (`ticks_identity.ticks_of`): a
   note's time off the grid is a bug at its source, the "on any doubt, throw" rule, and it is what
   the migration uses to find a `Fraction` that was never time. But an INTERMEDIATE result may
   leave the grid and come back: `Ticks(1, 4) * Fraction(1, 7)` is the exact `Fraction(1, 28)`,
   `span / 7` the exact seventh, `start + Fraction(1, 7)` a Fraction, and a result that lands on
   the grid again is a `Ticks`. Every value is the two Fractions' own; the type says whether it is
   on the grid. A hot loop that reads `.ticks` of a result it wrongly assumed on-grid fails loudly
   there, which is the right place.
2. **Division follows the unit rule** (L028). `Ticks / int` is time over a COUNT: `duration / 2`
   is a `Ticks`, a count that does not divide it gives the exact `Fraction`. `Ticks / Ticks`,
   `Ticks / Fraction` and `Ticks / <any other Rational>` are a dimensionless ratio and always the
   `Fraction` the two Fractions give: a Fraction divisor cannot say whether it is a bar length
   (`onset / bar_length` in 9/8 is 1/9 of a bar) or a share. `number / Ticks` is a `Fraction`.
   `//` is an int and `%` a `Ticks` for either divisor, as for `Fraction`.

The slot is PUBLIC: `ticks` is the one attribute, read raw by the hot loops (operator
2026-10-08: *"compare and add the raw .ticks ints rather than Ticks objects"*), an int attribute
read rather than a property call; `common.ticks.TICKS_KEY` (`attrgetter("ticks")`) is the sort
key that makes `sorted` compare ints in C.

`tests/ticks_identity_test.py` pins every line above against `Fraction` itself: every constructor
form, the whole grid vocabulary (every denominator dividing 3840, numerators -9..9), a seeded
random sweep of pairs on every operand side, floats including NaN and the infinities, a 20000-value
hash and `str` sweep over +-2^70, containers, pickling, and the refusal fixtures (E007). 884 cases.

## S3 Measured (2026-10-08, this machine, Python 3.14, ns per operation, best of 5)

| operation | Ticks | Fraction | speed-up |
|---|---:|---:|---:|
| construct n/d | 457 | 496 | 1.1x |
| add / sub | 280 | 645 | 2.3x |
| mul by int | 281 | 1220 | 4.3x |
| truediv by int | 634 | 1271 | 2.0x |
| mod | 406 | 797 | 2.0x |
| eq | 120 | 356 | 3.0x |
| lt | 181 | 440 | 2.4x |
| hash (memoised both) | 186 | 210 | 1.1x |
| str | 392 | 280 | 0.7x |
| sum of 100 | 27 us | 67 us | 2.5x |
| sorted 100 | 99 us | 240 us | 2.4x |
| set of 100 | 20 us | 28 us | 1.4x |

The floor is Python's own object construction (~155 ns for `object.__new__` plus one slot
store), so a pure-Python carrier cannot go much below 280 ns on a hot operator. `str` is slower
because `Fraction` stores its reduced terms and we reduce on demand; it is an IO-side operation.
Expect roughly 2-3x on time-arithmetic-bound code once migrated, not an order of magnitude; a
larger gain needs the hot loops rewritten over raw `.ticks` ints, which is a separate decision.

## S4 Modules

`common/constants_ticks.py` (the grid and the hash constants, asserted against the interpreter
at import), `common/ticks_identity.py` (`fraction_hash`, `fraction_str`, `ticks_of`,
`operand_ticks`, `parse_ticks`), `common/ticks_arith.py` (the mixed-operand and cold operators),
`common/ticks_order.py` (the order comparisons), `common/ticks.py` (the class, with the hot
same-type paths inline, and `of_ticks` the raw constructor). Split by M008; every module under
the cap, lawcheck green.

## S5 Sets of durations are iterated sorted

Applied 2026-10-08 at every site in `src/` that iterates a set of time values (nine, found by a
survey of every `set[Fraction]` / `frozenset[Fraction]` binding and every untyped set built from
onset- or duration-named values): `analysis.device.extract_peer_rhythm`,
`analysis.piece.piece_texture`, `canon.canon_metrics_rhythm`, `checker.part_collision_attacks`,
`common.constants_duration` (`GENERATOR_DURATIONS`), `composition_model.cantus_variation_render`,
`driver_spans`, `subject_generator.subject_dcp_rhythm_life`, `weave.weave_run_admit`. Every
other iteration over such a set was already `sorted(...)`; the remaining uses are membership,
`min`/`max` and `len`, which have no order. Screened by the E011 recipe (invention C 1000 and
duetto D 1000 composed before and after, patch-reverted in the same checkout): both `.note`
files bit-identical, as predicted -- the sites were order-independent reductions or already
re-sorted downstream, and the rule is there so no future result can depend on hash order.

## S6 Migration: profile-led, one step at a time (operator 2026-10-08)

*"Migrate profile-led, not all 738 modules at once."* The walk session's profiles
(`serenda-wt\walk-time\output\walk_time\slotat\prof_{fugue4_C_1,sinfonia_C_2}.txt`, the walk
alone, in-process): `fractions.py` own time 39-41% of the walk plus `isinstance` machinery
15-17%; the hottest site `checker.piece_checker_timeline` (`_sounding_index_walk`, `_onset_end`,
under the checker reads), then the walk's pass 0/1 (`weave.weave_ep_*`, `weave_walk_faults`),
whose cost is `sorted` and `bisect` over Fraction onsets (10M and 5M `__lt__` calls) and
`theory.metre` grid arithmetic. Each step: convert the modules, read raw `.ticks` ints in the
hottest loops, screen by E011 (every `.note` bit-identical), commit.

**Step 1 -- the Note and the checker timeline (this commit).** `Note.onset` / `Note.duration`
are `Ticks`; `Note.__post_init__` is the migration seam (a producer's Fraction lands on the grid
once, at construction, refused if off it; `replace()` pays two type checks). The timeline walks
compare raw ints (`_onset_end` is two attribute reads and one add, where it was four Fraction
property calls and two multiplies); `_position_ticks` is the second seam, landing a grid
position still built by `theory.metre` on Fraction. The checker reads sort by `TICKS_KEY` /
`.ticks` (`piece_checker_applicator`, `theory.voice_line`, `piece_checker_beat_octaves`); the
three `isinstance(x, Fraction)` gates on note times accept Ticks (`breath_report`, `brief_dump`,
`mined_report`), and `theory.tempo_seconds` takes the product as a Fraction (seconds are not grid
time). The strict arithmetic rule fell here: `weave_rest_pass` divides a cell by its piece count
for a nearest-note target, a seventh of a span, and the first screen refused it -- hence S2's
"arithmetic never refuses". Screen: fugue4 C 1, sinfonia C 2, invention C 1000, duetto D 1000
composed before and after by the patch recipe, every `.note` and every other output bit-identical
(pdf timestamps aside). Timing: the walk session's in-process walk harness is not a committed
tool, so this step carries no walk-seconds number; the four composes' wall clock (run in
parallel) did not move, as expected for a site that was ~10% of the walk.

**Step 2 -- `theory.metre` / `metre_beats` on Ticks (this commit).** `bar_length`, `beat_length`,
`subdivision_length`, every grid point (`grid_onsets_in_range` is now a `range` over raw ticks),
`strong_beat_onsets_in_range` and `next_strong_beat_onset` return `Ticks`; the pulse and accent
predicates read one bar-relative `divmod` on ints (`_beat_position`), where each was a Fraction
`%`, `/`, `!=`, `int` chain (a million `__eq__` / `_add` calls per walk in the profile). An onset
still handed in as a Fraction is read through `common.ticks.time_ticks`, the one seam, which also
replaced the timeline's own `_position_ticks`. `metre.py` stays at its grandfathered 89
statements. Two more `isinstance(x, Fraction)` gates fell to a `Ticks` reaching them through the
bar grid: `counterpoint.subject_endings` (the close values) and `planner.woven_plan_contract`
(an unset test that would have read `Ticks(0)` as unset). Screen: the same four seeds, every
output bit-identical.

**Step 3 -- the walk's passes on raw ints (this commit).** The frame is on Ticks (`bar`, `half`,
`beat`, `quaver`, `start`, `end`, `halves`, `free_at`), with `half_set` (the halves as ticks,
derived in `__post_init__`) for the seat test; `Frame.slot` and `grid_harmony.slot_at` bisect
`HarmonicGrid.start_ticks` / `end_ticks` (two int tuples derived on the grid) with `time_ticks`;
`Frame.bar_index` is int arithmetic. The hot loops read `.ticks`: `weave_ep_feats.pitch_at` and
`tail`, `weave_ep_sound.lines` and `_line_readings` (and the readings cache keyed on ticks),
`weave_ep_bits` (the admit/above memo and the groups keyed on ticks), `weave_walk_faults._key`
and the checker call's sort, `weave_walk_seat.pitch_of`'s memo, `weave_ep_sets.constrained` /
`_content_bits` / `_leading`, `weave_ep_uppers.unary`, `weave_run_admit`. One more
hash-order read fell: `weave_ep_episode` built its trace's costs summary by iterating the fault
set, so the trace text could follow hash order; it reads the set in kind order now.
**Measured on the walk alone** (`tools/fortspinnung/walk_run.py capture` with the current tree,
then `dryrun` on the reverted and the patched tree, 2 workers, this machine): fugue4 C 1 seven
episodes 42.3 s -> 30.4 s, sinfonia C 2 twelve episodes 96.0 s -> 58.3 s, every episode's status,
notes digest and trace identical. The four-seed compose screen (the walk dark, as the genre yamls
ship) is bit-identical too. Two pre-existing test defects the sweep surfaced were fixed in
passing: the walk fixture's trailing slots overlapped a six-half-bar episode, and the
chord-quality test built a grid of one slot twice.

**Step 4 -- the checker under the walk (this commit).** The step-3 profile (the walk alone,
in-process, fugue4 C 1: 73.7 s under cProfile) put `check_piece` at half of what remained, called
6588 times by `weave_walk_faults.added`, and inside it the two walks over every voice pair. Now:
`piece_checker_timeline._walk_ticks` is the int-native core (positions already raw ticks; the
Ticks-taking `_sounding_index_walk` wraps it), and `_pair_vertical_indices`, the applicator's
`verticals_for_pair` and `piece_checker_beat_octaves.grid_verticals_for_pair` build their
positions as int sets and walk on them, boxing only the verticals they return; `metric_members`
keys and orders by `.ticks`; `piece_checker_final._final_pitches` and
`piece_checker_pitch_field` take their `max` over ints. Two more Ticks-level costs the same
profile showed: `3 * beat` reached the mixin's generic reflected multiply (964k calls), so
`Ticks.__rmul__` is the class's int fast path now; and `weave_ep_content._figure` builds its
bass notes on ints. Measured on the walk alone: fugue4 C 1 30.2 s -> 27.6 s, sinfonia C 2
58.2 s -> 53.3 s, every episode identical. Over steps 1-4 the walk is 42.3 -> 27.6 s and 96.0 ->
53.3 s (-35% and -44%).

**What the profile says is left**, in order: `weave_ep_nodes.moved` (11 of 74 s: one
`dataclasses.replace` per note per seat octave, 1.3M copies -- a structural cost, not a time
type); `_sounding_index_walk`'s own loop (4.6 s, 550k calls of a few positions each: the call
count, not the arithmetic); `weave_ep_bits._treated` (1.4M calls). `Fraction` is off the top of
the profile. The analysis tree stays `Fraction` (it reads floats off the corpus and converts by
`limit_denominator`, and its grids include the 23040 corpus lattice).
