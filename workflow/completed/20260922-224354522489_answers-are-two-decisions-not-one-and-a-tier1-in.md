## 2026-09-22 (22:43) — Answers are TWO decisions, not one -- and a Tier1 invariant that was never true

The operator, on being shown the answer-type map: *"think about answers: they can be real, tonal,
octave or at the fourth. surely this decision should be in one place?"*

## The answer to his question: it is TWO decisions, and one is already in one place

| | decided by | when | where |
|---|---|---|---|
| where the second voice ENTERS -- fifth / fourth / octave | the GENRE | before any subject exists | `answer_interval`, the genre YAML |
| whether the head BENDS -- real against tonal | the SUBJECT'S NOTES | once a subject exists | `counterpoint.answer.derive_answer_type` -- three live callers, no second implementation |

**"At the fourth" is not a fourth kind.** It is the per-note step INSIDE a tonal answer:
`ANSWER_FOURTH_STEP` on the head's structural dominants, `ANSWER_FIFTH_STEP` everywhere else. That
per-note split is what MAKES an answer tonal.

So nothing was consolidated: merging them would fold a genre declaration into a property of notes.
Three independent design proposals were built and all three were killed on that ground, each by a
"cheap escape hatch" that turned out to change the music -- flipping `invention.yaml` to 5 re-rolls
the development journey at every seed AND promotes the dominant from a two-bar entry key to a full
key AREA, which is not what Bach's inventions do.

## What asking DID surface: three defects, all fixed

**1. A TIER1 NORMATIVE DOCUMENT WAS WRONG, which is the worst of the three** (`vocabulary.md` makes
Tier1 win every terminology dispute). `definitions.md` asserted *"When `answer_interval` is 8,
`answer_type` is always `octave`"* and named **`detect_answer_type`** as the deriver. Neither was
ever true: no such function exists anywhere in `src/` -- only in the SUPERSEDED
`subject_generator/rules.md` -- and `derive_answer_type` cannot return `"octave"`. `invention.yaml`
and `sinfonia.yaml` both declare `answer_interval: 8`, so **every invention and sinfonia ever
composed violated the stated invariant.** The invariant was the error.

**THE APPARENT CONTRADICTION IS NOT ONE, and this is the part worth keeping.** `answer_interval: 8`
makes `imitative.journey_labels` plan the exposition as `[tonic, tonic]` -- one tonic KEY AREA --
while `exposition_key` keys the answer ENTRY to the dominant for its own two bars. Two grains, and
the precedence is ALREADY RULED, in code, with its reason (`harmonic_planner`): *"An entry is a
tonally-stable object; its windows are keyed by `spec.local_key` ... and the modulation waits for
the following span boundary."* One exposition described at two grains.

**2. `answer_type` was an unvalidated bare `str`** whose legal set lived only in a trailing comment,
so every construction site could write anything and only `generate_answer` / `answer_steps` ever
checked -- and only when called. `GeneratedSubjectPair.__post_init__` now asserts it, with a message
naming the deriver as the authority. `ANSWER_TYPES` moved from `counterpoint.answer` to
`common.constants_form`, beside `ANSWER_FIFTH_STEP` and `ANSWER_FOURTH_STEP`: `common` must not
import `counterpoint`, and the constants rule puts a cross-module normative constant there anyway.
`counterpoint.answer` re-exports it, so every existing caller resolves unchanged.

**3. The shared test fixture contradicted its own notes.** `dto_builders.a_pair` stamped
`answer_type="tonal"` on default degrees `[1, 2, 3, 1]` -- a head of `[1, 2]`, no structural
dominant, so the deriver says `"real"` -- beside default answer degrees `[5, 6, 7, 5]`, which ARE
the real answer's uniform fifth. Twenty test modules build on it. It now DERIVES the kind when none
is passed, so it cannot stamp a kind its line contradicts at any override. **All 214 checks in those
twenty modules pass unchanged, which is itself the evidence the stamped kind was never load-bearing
there -- it was silently wrong.**

## And the `driver_weave` docstring, which claimed something false

*"The plan is FORM ... all pair-invariant across the frame."* Measured over the real
`4-4_1bar_bar_3v` pool of 391 subjects, what the FRAME actually fixes is narrower and is what makes
the reuse sound: span is 1 whole note in **391 of 391** and `invertible_at` is [8,10,12] in **391 of
391**, so `entry_bars`, `body_bars` and the entry schedule ARE invariant. Five facts are not:
`answer_type` **203 real / 188 tonal**, note count 6-11, stretto offsets in 66, inversion stretto
offsets in 57, mode 241/150.

Of the **four** `EntrySpec` fields the woven path reads -- `bar`, `lead_voice`, `local_key`,
`treatment` -- two are frame-fixed and two are not:

- `treatment` descends from `pair.stretto_offsets` (66 of 391) and is **HANDLED**: `weaver_station`
  substitutes the next feasible option and never refuses a piece for a device.
- `local_key` descends from `pair.answer_type` and IS stale across a real/tonal substitution (2 of 5
  measured seeds) -- but harmless **only by coincidence**, since `exposition_key` keys the answer to
  the dominant for BOTH kinds and `"octave"` never reaches that path. The day an octave or
  subdominant answer reaches a woven genre, the coincidence stops holding.

The residue that is NOT harmless: `key_windows` is pair-derived the same way and still feeds the
harmonic grid, so a plan built on a tonal subject splits the answer's bar even when a real-answer
subject sounds. About an eighth-note of accompanying harmony under one entry. Both candidate fixes
are recorded in the docstring with why neither is taken: re-deriving per substitution, or refusing a
mismatched substitute, which halves an already-thin pool.

## Three corrections I owed him in the same session, all from relaying unverified claims

Recorded because the pattern matters more than any one of them. I reported, in turn, that the
OCTAVE ANSWER was consort-caused (it is not -- the mixed consort faults at the same rate); that my
weave fix made the plan-reuse bug MORE harmful (it does not -- real and tonal share the dominant);
and that `answer_interval: 8` put two planners in contradiction (it does not -- the precedence is
ruled). Each came from passing on a finding without checking its decisive line myself. The third was
caught only because an adversarial reader was pointed at the map rather than at the code.

## Gates

Output-NEUTRAL and proved so: `invention C/2003`, `sinfonia G/2004` and `cello_prelude C/2006` are
byte-identical across the change. 419 checks over the 43 test modules touching pairs or answer
types; `lawcheck --new-only` 0; `validate.py` OK on 490 findings.
