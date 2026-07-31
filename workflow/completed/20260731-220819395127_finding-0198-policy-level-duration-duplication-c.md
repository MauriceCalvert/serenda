## 2026-07-31 (22:08) — Finding 0198: policy-level duration duplication closed

Three de-duplications under *constants live at minimal scope by reach*. No behaviour
change: every value is byte-identical to what it replaced.

**1. The fortspinnung grain, four declarations -> one.** New leaf module
`src/figuration/fortspinnung/grain.py` holds `SIXTEENTH = Fraction(1, 16)`; `answer.py`,
`bass.py`, `heads.py` and `head_space.py` no longer declare their own. Not `constants.py`:
`chromatic/constants.py` and `corpus/pipeline/constants.py` are both post-cutoff, so a third
would be an M006 duplicate-basename violation.

A FIFTH site folded in deliberately: `bass_engines.py:167` was on the finding's "five inline
magic numbers" list, but its own comment reads "the lead sounding ONE SIXTEENTH before each
walk attack (answer.py's convention)" -- it IS the same constant, so giving it a private
`_SIXTEENTH` would have re-created the duplication being closed inside the very package. It
reads the hoisted name.

**2. `MIN_CELL_B_DURATION` / `MIN_CELL_B_LENGTH` are ONE threshold.** Analysed before welding,
as the finding demanded. Identical guard shape, identical consequence ("there is no cell B"),
same object (the subject's secondary cell, walked back to the last strong-beat boundary),
sibling modules of one package, same value 1/4; the SPEC already glossed it "minimum secondary
cell length (one beat)". What differs is the extraction WINDOW -- the checker runs to the end
of the subject (it maps stretto pairs), the scorer stops at the Kadenz (it compares against
cell A) -- not the threshold. One name (`MIN_CELL_B_DURATION`: "duration" is this project's
word for a Fraction of a whole note) in the new leaf `src/subject_generator/subject_cell_b.py`,
whose docstring also states what it is NOT -- the cell CATALOGUE's `Cell`, which carries its
own longer `CELL_MIN_DURATION` (3/4).

**3. Four inline magic numbers named for their musical meaning**, module-private at their own
sites: `_EXPOSED_NOTE_MIN` (1/4 -- how long a CS note must sound before an attack under it
counts as a harsh contact), `_SUSPENSION_MIN_HOLD` (an 8th -- how long a dissonance must be
held to LEAN rather than pass), `_DEFAULT_FASTEST_CURRENCY` (the running currency reported when
a movement yields no notes), and `_LATTICE_DENOM` / `_MIN_DURATION` (192 = 64*3 per whole note;
a duration that rounds to zero is floored so a mined note always sounds -- the 192 appeared
three times in that module and all three now read the name).

Doc drift fixed in the same change: `docs/Tier4_Specs/subject_scorer.md` (two sites), both
package `_readme.md` files, and a comment in `tests/subject_scorer_test.py`.

New `tests/hoisted_duration_constants_test.py`: object-identity checks that every consumer
reads the single declaration, plus a source scan for stray re-declarations that ships its own
reject fixtures (a declaring source it must flag, a consuming source it must not).

STILL OPEN, restated in the finding so closing it does not lose them: `slot_figure._GRAINS` +
`forms_parse._GRAIN_NAMES` (hoisting would make every figure engine legally 8th-or-16th), and
the `grammar/emit.py` note-value NAMING layer (spans the src/gestures boundary spec S5.1 keeps
shut). Both need an operator call.

Noted, not actioned: `_STRONG = 0.75` is declared three times across
`src/corpus/tools/canonical/interpret_{nct,nct_suspension,cadence_scan}.py` -- the same shape
of defect in a class 0198 explicitly excludes (a beat weight is not a duration). Wants its own
finding.
