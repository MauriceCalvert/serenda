---
id: 0198
slug: policy-level-duration-duplication
severity: low
disposition: open
scope: src/figuration/fortspinnung, src/subject_generator, src/analysis
rules: [A007, L002]
blocked_by: []
---

# Policy-level duration duplication left over after the #0195 vocabulary hoist

## Repro

`docs/Tier3_Design/requantisation_spec.md` §8 inventoried every duration-shaped constant in the
tree and separated them into three classes. Two are settled:

- **Vocabularies** — one hoist, `src/planner/thematic_transform.py:22`. Done in #0195.
- **Module policies** — 72 sites, each carrying its own written musical rationale in its own
  comment (*"a tune is not faster than 1/8"*, *"a prelude spins FAST"*). These equal a vocabulary
  member only because the vocabulary is the alphabet they draw from. Under *constants live at
  minimal scope by reach*, all 72 stay local. Deliberately not touched.

The third class was never dispositioned: **genuine duplication at the policy level**, where one
concept is declared more than once within a single package. Unlike the 72, these are not distinct
musical decisions that happen to share a value — they are one decision written down twice.

| site | duplication |
|---|---|
| `figuration/fortspinnung/{answer,bass,heads,head_space}.py` | `_SIXTEENTH = Fraction(1, 16)` declared **four times** in one package |
| `subject_generator/subject_checker_cells.py:31` `MIN_CELL_B_DURATION` and `subject_generator/subject_scorer_cells.py:11` `MIN_CELL_B_LENGTH` | same 1/4 concept, two names, same package |

Plus five inline unnamed magic numbers, which violate *never inline a magic number* outright:

- `figuration/fortspinnung/bass_engines.py:167`
- `subject_generator/countersubject_scoring.py:92`
- `analysis/device/device_labels.py:123`
- `analysis/features/features.py:62`
- `subject_mining/mine_voices.py:23`

## Impact

Low but real, and it is the *maintenance* cost rather than a correctness one: a future ear-driven
change to the fortspinnung sixteenth has to find four declarations, and missing one leaves the
package internally inconsistent with nothing to catch it. The two `MIN_CELL_B_*` names are worse
in a small way — a reader cannot tell whether the checker and the scorer are *meant* to agree, so
neither can safely be changed alone.

## Fix

Hoist each to the narrowest scope that covers its consumers — the **package**, never a global
module. That is the whole point of the operator's *minimal scope by reach* ruling, and it is why
this is not a candidate for `common/constants_duration.py`:

- `_SIXTEENTH` → the fortspinnung package. Its reach is four modules in one package; `src/common`
  is a third tree none of them lives in.
- `MIN_CELL_B_DURATION` / `MIN_CELL_B_LENGTH` → one name in the subject_generator package, after
  confirming the checker and the scorer really do mean the same threshold. **If they do not, the
  fix is to document why they differ, not to weld them.**
- The five inline numbers → named module-private constants at their own sites.

## Explicitly NOT in scope

§8's "must not touch" list, which a blind sweep would destroy. These are dyadic literals that are
ratios, positions, weights or thresholds, not durations:

- `surface/surface_rhythm.py:23-25` `_LILT_BEAT`/`_RUN_BEAT`/`_HELD_BEAT` — **the single most
  misleading site in the repo**: the comment says "dotted-8th, 16th, 8th" but the values (1/2,
  1/6, 1/3) are proportions of one dotted beat.
- `episode/rhythm_transform_subdivide.py:44-74`; `transform_catalogue.py:77`; every
  `*_BAR_FRACTION` / `*_MIN_OVERLAP_FRACTION`; `subject_stretto.py:57-63`; `output/cross_staff.py:19`
  and `constants_notation.py:79-80` (**staff spaces, not time**); `humanisation/curve.py:105`;
  `theory/metre.py:77` (a float epsilon); `analysis/interpret/*` `_STRONG=0.75` and
  `decoration/music.py` beat-strength weights; `figuration/arioso_rhythm.py:27` `_BAR_PATTERNS`
  (fractions *of a bar* summing to 1, coinciding with absolute durations only in 4/4).

Also leave alone, per §8: `_GESTURE_VALID_DURATIONS` (a legitimately derived extension,
`VALID_DURATIONS | {3/4}`), `gestures/tools/midi_to_note.py` (`# lawcheck: vendored`), and
`gestures/source/utility/quantise.py` (the *reader's* lattice, down to 1/64 — unifying it with
`VALID_DURATIONS` would make the corpus reader unable to read 32nds and 64ths).

## Still needs a human call

Two §8 items were left open and are not decided by this finding:

1. `fortspinnung/slot_figure.py:24` `_GRAINS` — set-shaped and asserted at `:43`, so it looks like
   a vocabulary, but hoisting would make every figure engine legally 8th-or-16th. Its mirror
   `forms_parse.py:18` `_GRAIN_NAMES` is the YAML-facing half; the two move together or not at all.
2. `grammar/emit.py:24-28` and `gestures/source/utility/constants.py:11-15` — a pure *naming* layer
   (SEMIBREVE/MINIM/…); the one group where a shared "note value names" module is arguably
   defensible. Note this one spans the src/gestures boundary, which spec §5.1 keeps shut.

## Provenance

Split out of requantisation spec Step 5 on 2026-07-27. Step 5's brief is *"hoist vocabularies
only"*, and these are policies, so they fell outside it; the operator ruled the same day that they
get their own finding rather than being folded into that commit. Step 5's actual hoist was
`thematic_transform.py:22`, delivered under #0195.
