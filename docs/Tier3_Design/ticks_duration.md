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

Two departures, by design:

1. **Off the grid is refused, never rounded.** `Ticks(1, 7)`, `Ticks(0.1)`, `Ticks(1, 4) / 7` raise
   (`ticks_identity.ticks_of`). A time value the grid cannot carry is a bug at its source; this is
   the "on any doubt, throw" rule, and it is what the migration uses to find a `Fraction` that was
   never time (a ratio, a weight, a seconds value) -- those stay `Fraction`.
2. **Time / time is a ratio.** `Ticks / Ticks` returns a dimensionless `Fraction` (L028: a
   coordinate conversion within one unit), `Ticks / number` stays `Ticks`, `number / Ticks` is a
   `Fraction`. `//` is an int and `%` a `Ticks` for either divisor, as for `Fraction`.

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

## S6 Migration (not started; the type is unused by the engine as of this commit)

738 modules name `Fraction`. The order that pays first: `common.domain_*` field types (the
`Note`, the plan spans), then the realizer / weave / walk hot loops, then the checker; the
analysis tree stays `Fraction` (it reads floats off the corpus and converts by
`limit_denominator`, and its grids include the 23040 corpus lattice). The strict constructor is
the migration's instrument: convert a module, run its tests, and every `Fraction` that was a
ratio or a weight announces itself by refusing. Each step is screened by the E011 recipe and must
leave every `.note` bit-identical, since the type changes no value.
