---
id: 199
slug: specified-constraints-never-enforced
severity: medium
disposition: implemented
scope: subject_generator/theory
rules: [A007, E008]
blocked_by: []
---

# Three specified constraints exist as constants but are never enforced

Found by the `src/` dead-code sweep (vulture + module-reachability). These three
constants are **defined, documented in a live spec, and read by nothing**. Unlike
the rest of the sweep's haul they were NOT deleted: a constant that a spec demands
but no code consumes is an unimplemented constraint, not cruft. Deleting it would
silently retire the requirement.

| constant | defined | specified in |
|---|---|---|
| `KAD_MIN_NOTES` (2) | `src/theory/sg_constants.py:76` | `docs/Tier2_Architecture/subject_architecture.md:228`, `src/subject_generator/rules.md:162,408` |
| `FORT_MIN_NOTES` (3) | `src/theory/sg_constants.py:77` | `docs/Tier2_Architecture/subject_architecture.md:227`, `src/subject_generator/rules.md:162,409` |
| `MIN_INDEPENDENCE_THRESHOLD` (0.50) | `src/subject_generator/subject_scorer.py:51` | `docs/Tier4_Specs/subject_scorer.md:49,327` |

## Repro

```sh
git grep -w -c KAD_MIN_NOTES -- '*.py'          # 1 -- the definition, nothing else
git grep -w -c FORT_MIN_NOTES -- '*.py'         # 1
git grep -w -c MIN_INDEPENDENCE_THRESHOLD -- '*.py'   # 1
```

Each is a single hit: the assignment. No solver constraint, no scorer rejection,
no test references any of them.

## What the specs claim

- `subject_architecture.md` S? : "Fortspinnung at least `FORT_MIN_NOTES` (3), the
  Kadenz at least `KAD_MIN_NOTES` (2)." The subject solver therefore admits a
  1-note Fortspinnung or a 1-note Kadenz today, both of which the architecture
  says are illegal.
- `subject_scorer.md:327`: a candidate is rejected when
  `result.cell_independence <= MIN_INDEPENDENCE_THRESHOLD`. No such rejection
  exists in `subject_scorer.py`, so cell-dependent subjects survive scoring.

## Resolution options (operator's call)

1. **Implement** — wire each constant into the constraint/rejection the spec
   describes, with reject fixtures (E007: a validator that has never failed proves
   nothing). This is the reading that keeps the specs true.
2. **Retire** — if the constraints were deliberately dropped, delete the three
   constants AND the spec paragraphs in the same commit (doc drift is a defect).

Do not do neither: the current state is a silent doc/code disagreement.

## Related

Swept in the same pass (deleted, not filed): `src/common/tempi.py` +
`tempi_vocabulary.py` (the *rejected* bpm-to-word direction per archived finding
0022/0065), `src/episode/span_builder.py`, and 17 unreferenced constants.

## Verified 2026-07-31 -- IMPLEMENT, and do NOT key it off the `zone` string

All three constants confirmed still defined-and-unread. Of the two options this finding
offers, the verified reading is **implement** -- the constraints are real and the specs are
right; nothing has decided to drop them.

**The trap, which is the reason this is worth writing down before anyone starts.** The
obvious implementation keys the floor off `zone == "fortspinnung"` / `"kadenz"`. That would
be wrong, and quietly so: `zone="fortspinnung"` is used by FOUR non-subject callers purely
as an ordering mode (`rhythm_order._order_fortspinnung` = permute freely) --
`gait_renderer_rhythm.py:62,83`, `ground_bass_walk.py:48`, `rhythm_budget.py:131`,
`countersubject_solve.py:66`. Keying on the string would silently forbid 1- and 2-note
gait, ground-bass and countersubject rhythms: a far larger blast radius than the finding
contemplates, in code that has nothing to do with subjects.

Thread an EXPLICIT floor instead: `_derive_zone_note_counts` (`rhythm_shape.py:66-75`) and
`enumerate_rhythm_patterns` (`rhythm_enumerate.py:152-189`) each gain a keyword-only
`min_notes`, and `continuation_replay.py` passes `FORT_MIN_NOTES` / `KAD_MIN_NOTES` at its
two call sites -- **the only two that change**. `n_max` is already `max(n_min, ...)`, so
lifting the floor lifts the ceiling with it and the range can never invert.

`MIN_INDEPENDENCE_THRESHOLD` is the independent half and should be a second commit.

### Whether this is ear-gated is DECIDABLE, and worth deciding first

`_derive_zone_note_counts` computes `n_min = max(1, round(notes_per_bar[0] * ratio))`, so the
floor only BINDS where that lands below 3 (fort) or 2 (kadenz) -- i.e. on short zones or low
target densities. Whether that happens for the genres actually composed is a measurement, not
a judgement:

> for each shipped genre, enumerate the zones the subject solver requests and count how many
> would have their `n_min` lifted by `FORT_MIN_NOTES` / `KAD_MIN_NOTES`.

If the answer is **zero**, enforcing the constraints is a no-op on output: it makes the specs
true and guards the future, and can land without an audition. If it is **non-zero**, it
changes which rhythms are enumerated and therefore which subjects are generated, and it needs
the operator's ear like any other generation change.

Run that count before writing the implementation -- it decides which kind of change this is,
and it is cheap.

## 2026-08-01 -- the measurement was run; TWO of the three are now enforced

The decisive test recorded above was run before writing any code, and it settled the
question for two of the three constants.

**Measured over all 48 shipped genre files: the floor lifts the derived `n_min` in ZERO
zones.** So enforcing `FORT_MIN_NOTES` and `KAD_MIN_NOTES` is a **no-op on generated
output** -- it makes the specs true and guards the future without moving a single note, and
needed no audition. Implemented.

`_derive_zone_note_counts` and `enumerate_rhythm_patterns` take a keyword-only `min_notes`
(default 1, so the four non-subject callers are untouched), and `continuation_replay` passes
the two constants at its two call sites -- **the only two that change**.

The trap is avoided and pinned: the floor is NOT keyed off the `zone` string.
`check_the_floor_is_not_keyed_off_the_zone_string` asserts the derivation takes no `zone`
parameter at all, because `zone="fortspinnung"` is an ORDERING mode for
`gait_renderer_rhythm` (x2), `ground_bass_walk` and `rhythm_budget`, and a string-keyed floor
would silently forbid their 1- and 2-note rhythms.

7 checks, including the reject fixture (a sparse short zone derives `n_min = 1` and must be
lifted to 3) and its complement (a generous zone must be UNAFFECTED, which is why no shipped
genre moves). 55 rhythm/enumeration regression checks green.

### `MIN_INDEPENDENCE_THRESHOLD` remains, and it is the ear-gated third

Its equivalent measurement is not cheap: deciding whether the rejection would ever fire means
GENERATING subjects, which is CP-SAT-bound -- an attempt at 24 subjects across three genres
exceeded ten minutes without finishing. Unlike the note-count floors, this one cannot be
settled by reading the genre files.

So it stays open with a clear shape: either run that generation sweep to completion and check
whether any candidate scores `cell_independence <= 0.50` (if none does, it lands like the
other two), or accept it as a generation change and audition it. Retiring it -- the finding's
option 2 -- would mean deleting the `subject_scorer.md` paragraphs in the same commit, and
that is the operator's call rather than a default.

### 2026-08-01 -- the third constant IS behaviour-changing, established by reading the metric

The expensive generation sweep is not needed to classify it. `score_cell_independence`
(`subject_scorer_cells.py:55`) has **four early `return 0.0` paths**: no secondary cell
(`cell_b_start < 0`), a cell B shorter than `MIN_CELL_B_DURATION`, an incomparable interval
profile, and the guard below them. Zero is well under the 0.50 threshold, so the spec's
rejection is REACHABLE by construction -- it is not vacuous the way the note-count floors
turned out to be.

What it would reject is a subject with no usable secondary cell at all. Whether that is right
is the whole question: it is what the spec asks for, and it may also be what some genre relies
on. That makes it a real generation change, so implement-vs-retire stays the operator's call --
but it is now settled on evidence rather than assumed, and no sweep is needed to decide it.

### 2026-08-01 (measured) -- the third constant FIRES on 2 of 60, so it is genuinely the operator's

The generation sweep was run to completion rather than reasoned about: 5 genres
(fughetta, invention, ricercar, canzona, fantaisie_canon) x seeds 1-12 = **60 subjects, 0
generator refusals**.

| `cell_independence` | subjects |
|---|---|
| 1.0000 | 53 |
| 0.7000 | 5 |
| **0.0000** | **2** |

The two are `ricercar` seed 4 and `fantaisie_canon` seed 12. Zero is one of
`score_cell_independence`'s early-return paths, so those subjects have **no usable secondary
cell at all** -- which is exactly what `subject_scorer.md` says must be rejected.

So enforcing it is NOT a no-op: it would refuse 2 of 60 subjects, and the generator would draw
different ones. That is a generation change and needs the ear, unlike `FORT_MIN_NOTES` /
`KAD_MIN_NOTES`, which the same kind of measurement showed touched nothing.

**Worth recording as method.** The first six subjects all scored exactly 1.0000, which pointed
at "no-op, land it". Six was not sixty. The full sweep reversed the answer -- the two zeros sit
at seeds 4 and 12 of genres that had not been reached yet.

The operator's call is now a concrete one rather than an abstract implement-vs-retire: **should
a subject with no usable secondary cell be refused?** The spec says yes. If yes, enforce it and
audition the replacement subjects for those two seeds. If no, delete the constant AND the
`subject_scorer.md` paragraphs in the same commit, because the current state is a silent
doc/code disagreement either way.

## 2026-08-01 (later) -- the third constant is IMPLEMENTED, and the "needs the ear" reasoning was wrong

All three constants are now read. `MIN_INDEPENDENCE_THRESHOLD` is enforced by
`subject_scorer.is_rejected`, exactly as `subject_scorer.md` specifies -- inclusive `<=`, as
the spec words it.

### The correction: the scorer is not in the composition path at all

The section above concludes that enforcing this constant "would refuse 2 of 60 subjects, and
the generator would draw different ones. That is a generation change and needs the ear."

That assumes `score()` gates generation. **It does not.** Nothing under `src/` imports
`subject_scorer` -- verified by an AST sweep, not by grep -- and its only callers are
`tools/lab/subject_runner.py` and `tools/subject_generator/subject_stats.py`, both of which
GENERATE subjects and then MEASURE them. The 60-subject sweep did the same: it generated, then
scored. The scoring was downstream observation, never a filter.

So the rejection is a diagnostic VERDICT and cannot move a composed note. It lands the way
`FORT_MIN_NOTES` and `KAD_MIN_NOTES` did -- making the spec true and guarding the future
without an audition -- and for the same kind of reason, established the same way: by measuring
where the code actually sits rather than assuming it from what it is named.

**Worth recording as method, alongside the "six was not sixty" note above.** That note was
about sampling. This one is about REACHABILITY: the sweep's finding (2 of 60 score 0.0) was
correct and its consequence (a generation change) did not follow, because nothing downstream
consumed the verdict. Measuring the value is not the same as measuring what reads it.

### It is reachable, which is what separates it from the two note-count floors

`score_cell_independence` has four early `return 0.0` paths, so the rejection is not vacuous:
the ricercar seed 4 and fantaisie_canon seed 12 subjects the sweep found are what it refuses.
`check_a_subject_with_no_usable_secondary_cell_is_rejected` is that fixture, and
`check_an_independent_subject_is_accepted` is its complement, without which a function that
always says yes would pass.

### The classification is now guarded, not just argued

`check_the_scorer_is_not_in_the_composition_path` asserts, by AST sweep over `src/`, that no
module imports `subject_scorer`. The moment one does, the rejection starts deciding which
subjects EXIST -- which genuinely is a generation change needing the operator's ear -- and this
check fails naming the importer. That is the guard on the whole reasoning above, so it cannot
quietly stop being true.

`subject_runner` now reports `independence_rejected` beside the component scores, so the
verdict is visible where subjects are auditioned rather than computed and discarded.

**This finding is closed.** All three constants specified-but-unread are now enforced, none of
them changed a note, and each ships with the fixture it must reject.
