---
id: 0198
slug: policy-level-duration-duplication
severity: low
disposition: implemented
scope: src/figuration/fortspinnung, src/subject_generator, src/analysis, src/subject_mining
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

## Resolution

Three hoists/namings, no behaviour change: every value below is byte-identical to what it
replaced, and the two "still needs a human call" items at the end of this finding are
UNTOUCHED and remain open.

### 1. `_SIXTEENTH` -> `figuration/fortspinnung/grain.py`

New leaf module `src/figuration/fortspinnung/grain.py` declaring `SIXTEENTH: Fraction =
Fraction(1, 16)` ONCE, with a reach of exactly this package. The four declarations in
`answer.py`, `bass.py`, `heads.py` and `head_space.py` are gone; each module now imports the
name.

Not `constants.py`: `src/chromatic/constants.py` (2026-07-29) and
`src/corpus/pipeline/constants.py` (2026-07-30) are both post-cutoff, so a third would be an
M006 duplicate-basename violation. `grain.py` is unique project-wide and is the package's own
word for "the note value a figure is laid on".

**A fifth site was folded in, deliberately.** `bass_engines.py:167` is listed below as one of
the five inline magic numbers, but it is not an independent policy: its own comment reads
*"the lead sounding ONE SIXTEENTH before each walk attack vs. at it (answer.py's convention)"*
-- i.e. it is by its own admission the same constant `answer.py` writes as `_SIXTEENTH`.
Giving it a module-private `_SIXTEENTH` would have re-created, inside the very package being
de-duplicated, exactly the duplication this finding closes. It reads the hoisted name instead
(L002: *never duplicate a constant across files*). So the grain now has five consumers:
`answer`, `bass`, `bass_engines`, `heads`, `head_space`.

Left alone in the same package, on purpose: `bass_ornament.MORDENT_NOTE` (1/16) is one of the
72 module policies -- the mordent's own note value, with its own musical rationale, used only
by its own module; and `Fraction(k, 16)` MULTIPLES of the grain (`answer.py:64,158`,
`bass.py:109`) were not named in this finding and are not 1/16 literals.

### 2. `MIN_CELL_B_DURATION` / `MIN_CELL_B_LENGTH` -- SAME threshold, welded

**Verdict: the checker and the scorer do mean the same thing.** Evidence:

- Identical guard shape and identical consequence. `subject_checker_cells._extract_cell_b`:
  `if cell_b_total < MIN_CELL_B_DURATION: return None`;
  `subject_scorer_cells.score_cell_independence`: `if cell_b_total < MIN_CELL_B_LENGTH:
  return 0.0`. Both are the single question *"is this tail long enough to be a cell at all?"*
  and both answer *"there is no cell B"*.
- Same object under measurement: cell B of a subject, found the same way (walk back from the
  end to the last interior STRONG-BEAT boundary), in sibling modules of one package
  (`subject_*_cells.py`), at the same value 1/4.
- `docs/Tier4_Specs/subject_scorer.md:48` already glossed it *"minimum secondary cell length
  (one beat)"* -- a statement about what a cell B is, not about scoring.

What differs is the WINDOW, not the threshold: the checker runs the boundary to the end of the
subject (it is mapping stretto pairs), the scorer stops at `kadenz_end` (it is comparing cell B
against cell A). Different extractions, same minimum -- which is precisely why neither could
safely be changed alone.

So: one name, `MIN_CELL_B_DURATION` ("duration" is this project's word for a `Fraction` of a
whole note; "length" is ambiguous with note count), declared once in the new leaf module
`src/subject_generator/subject_cell_b.py`, imported by both. Its docstring also states what it
is NOT -- the cell CATALOGUE's `Cell` (`cells_types.py`), which carries its own, longer
`cells_extract.CELL_MIN_DURATION` (3/4). Doc drift fixed in the same change:
`docs/Tier4_Specs/subject_scorer.md` (two sites) and the comment in `tests/subject_scorer_test.py`.

### 3. The five inline magic numbers, named at their own sites

| site | constant | musical meaning |
|---|---|---|
| `figuration/fortspinnung/bass_engines.py` | `SIXTEENTH` (hoisted, see 1) | the D013 veto samples the lead one grain before each walk attack |
| `subject_generator/countersubject_scoring.py` | `_EXPOSED_NOTE_MIN = 1/4` | how long a CS note must sound before an attack under it counts as a harsh contact -- a shorter note is gone before the clash registers |
| `analysis/device/device_labels.py` | `_SUSPENSION_MIN_HOLD = 0.125` | how long a dissonance must be HELD (an 8th) to read as a suspension rather than a passing clash: a suspension LEANS |
| `analysis/features/features.py` | `_DEFAULT_FASTEST_CURRENCY = 0.0625` | the running currency reported when a movement yields no notes to measure one from |
| `subject_mining/mine_voices.py` | `_LATTICE_DENOM = 192`, `_MIN_DURATION = 1/192` | the mining lattice (192 = 64*3, so 64ths and their triplets land exactly) and its shortest carryable note -- a duration that rounds to zero is floored so a mined note always sounds |

`mine_voices` carried `192` three times (lines 22, 23, 43 of the original); all three read
`_LATTICE_DENOM` now, since leaving two inline beside one named would be worse than either.

### Not touched (verified against the "Explicitly NOT in scope" list above)

`surface/surface_rhythm.py` `_LILT_BEAT`/`_RUN_BEAT`/`_HELD_BEAT`,
`episode/rhythm_transform_subdivide.py`, `transform_catalogue.py`, every `*_BAR_FRACTION` /
`*_MIN_OVERLAP_FRACTION`, `subject_stretto.py`, `output/cross_staff.py`,
`constants_notation.py`, `humanisation/curve.py`, `theory/metre.py`, `analysis/interpret/*`
`_STRONG`, `decoration/music.py` beat weights, `figuration/arioso_rhythm.py` `_BAR_PATTERNS`,
`_GESTURE_VALID_DURATIONS`, and anything marked `# lawcheck: vendored`.

### STILL OPEN -- the two human calls this finding did not decide

Restated so closing the finding does not lose them:

1. `fortspinnung/slot_figure.py:24` `_GRAINS = (1/16, 1/8)` + its YAML-facing mirror
   `forms_parse.py:18` `_GRAIN_NAMES`. Set-shaped and asserted, so they LOOK like a
   vocabulary, but hoisting would make every figure engine legally 8th-or-16th. The two move
   together or not at all. `grain.py`'s docstring says explicitly that it does not decide this.
2. `grammar/emit.py:24-28` + `gestures/source/utility/constants.py:11-15` -- the pure note-value
   NAMING layer (SEMIBREVE/MINIM/...), the one group where a shared module is arguably
   defensible, and the one that would span the src/gestures boundary spec S5.1 keeps shut.

### Tests

`tests/hoisted_duration_constants_test.py` (new): object-identity checks that every consumer
reads the single declaration, plus a source scan asserting no other module in either package
binds the name -- with its own reject fixtures (a declaring source that MUST be detected, a
consuming source that must NOT), so the scanner is falsifiable rather than vacuous. Values are
pinned at 1/16 and 1/4 so a de-duplication cannot smuggle in an ear-level change.

### Stale paths in the finding (all resolved; nothing was lost)

Every path above predates the import-root collapse. The in-scope seven are all a plain `src/`
prefix away. Four out-of-scope entries moved further, and are recorded here so a later reader
does not conclude they were deleted:

| as written | today |
|---|---|
| `analysis/interpret/*` `_STRONG=0.75` | `src/corpus/tools/canonical/interpret_{nct,nct_suspension,cadence_scan}.py` |
| `decoration/music.py` beat-strength weights | `src/corpus/tools/canonical/decorate_music.py` |
| `gestures/tools/midi_to_note.py` | `tools/corpus/midi_to_note.py` |
| `gestures/source/utility/quantise.py` | `src/vendor/barok/utility/quantise.py` |

Noted in passing, NOT actioned (it is out of scope by this finding's own rule -- a beat-strength
weight is not a duration): `_STRONG = 0.75` is now declared THREE times across those three
`interpret_*` modules of one package. That is the same *shape* of defect as the `_SIXTEENTH`
four-way, in a different class of constant, and would want its own finding.

## Provenance

Split out of requantisation spec Step 5 on 2026-07-27. Step 5's brief is *"hoist vocabularies
only"*, and these are policies, so they fell outside it; the operator ruled the same day that they
get their own finding rather than being folded into that commit. Step 5's actual hoist was
`thematic_transform.py:22`, delivered under #0195.
