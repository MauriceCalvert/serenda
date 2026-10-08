## 2026-10-08 (10:42) — Ticks: int-tick time type bit-identical to Fraction; sorted set iteration

Operator 2026-10-08: Fraction is expensive; devise an int-tick alternative, tests guaranteeing bit-identical behaviour, sorted(s) wherever a set of durations is iterated.

Built common.ticks.Ticks: one int on a 3840-per-whole grid (960/crotchet, his sketch). Bit-identical to the equal Fraction in ==, hash (his modular-inverse formula, memoised as CPython does), str, float and every operator on either side; registered numbers.Rational so Fraction reads it. Departures by design: off-grid values REFUSED at construction (never rounded); Ticks/Ticks is a dimensionless Fraction (L028). Split by M008 into constants_ticks, ticks_identity, ticks_arith, ticks_order, ticks. tests/ticks_identity_test.py: 884 cases, every expectation from Fraction itself, plus the E007 refusal fixtures.

Measured (ns): add 280 vs 645, eq 120 vs 356, lt 181 vs 440, mul-int 281 vs 1220, hash 186 vs 210, str 392 vs 280 (slower, IO side). Expect 2-3x on time-bound code once migrated; the floor is object construction.

sorted() applied at the nine set-of-durations iteration sites in src (survey of every set[Fraction]/frozenset[Fraction] binding and untyped onset sets). E011 screen: invention C 1000 and duetto D 1000 before/after via the patch recipe -- both .note bit-identical, as predicted.

Docs: definitions.md S1.1 (the integer carrier), common/_readme.md, docs/Tier3_Design/ticks_duration.md (contract, measurements, migration order). Lawcheck green on every touched file, validate OK, 1119 targeted tests green. The engine does not use Ticks yet: migration is the next step, not started.
