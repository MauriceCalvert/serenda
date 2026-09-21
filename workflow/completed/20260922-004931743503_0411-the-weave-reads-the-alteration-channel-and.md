## 2026-09-22 (00:49) — #0411: the weave reads the alteration channel, and the pitch field moves 8 to 10

The fourth pass located #0411's root and built nothing. This pass builds the mint half and
measures it.

VERIFIED FIRST, each claim of the fourth pass, before building on it: weave_place._scale returns
MINOR_SCALE_ST verbatim; harmony_scale.py's warning about the 0162 trap sits six lines below it;
raised_natural_pcs has eleven reader modules and NO reader under src/weave/ (the single occurrence
there is a docstring sentence saying it is not minted); and the four-piece census reproduces
exactly on this branch's base -- 9 / 8 / 9 / 10 distinct pitch classes, monotone_pitch_field
firing on C/1002 at 8. One correction to the record: C/1004 does NOT escape the check, 44 bars at
9 pcs trips it.

WHAT THE FOURTH PASS DID NOT SAY. The planner does not warrant a raise on every minor station's
dominant. functions.yaml gives minor degree 5 the numeral `v`, and resolve_protos upgrades it to a
true V only where it resolves down a fifth into a T slot. C/1000's and C/1002's Dm stations print
`Dm v` and their raised_natural_pcs is EMPTY. So the channel cannot make a minor station sound its
own leading tone; it sounds one exactly where the plan warrants one. The 0-of-6 half of the
finding's headline is a PLANNER item.

BUILT: src/weave/weave_alteration.py (new, 20 statements). sounded(block, grid) hands a drawn
block to theory.grid_harmony.spell_lines -- the engine's ONE raise component, the same function
emit / render_finalise / entry_renderer_register / exordium_span_assembly / canon_bass already
finish through. No second mechanism (A007); MINOR_HARMONIC_ST stays refused. weaver_search._try
calls it on every candidate BEFORE _clean_with, which settles the granularity question the fourth
pass left open: the station key per BLOCK (a re-root inside one line would re-key the material),
the alteration per NOTE, and applied before the gate so the search certifies what sounds. The
earlier objection that a raised vertical "needs its own gate" is answered by ordering.

PREDICTED, THEN RUN ONCE. Predicted 10 / 10 / 9 / 11 pcs; measured 9 / 10 / 9 / 11, all 0 errors.
monotone_pitch_field STOPS firing on C/1002 (8 -> 10) and still fires on C/1004 (9, 44 bars), both
as predicted. Every piece is byte-identical up to its own first warranted slot; C/1004, none of
whose four warranted half-bars holds a note of the pitch class it warrants, is byte-identical
entire. Bars and notes unchanged in all four.

THE ONE MISS, read rather than re-run: C/1000's predicted C-sharp comes from its `G V/v` slot,
whose ten notes include no C at all -- no natural for the warrant to raise. Of the eighteen
warranted half-bars across the four pieces, eight hold no note of the warranted class. That is
exactly the gap fingerprints_w8_weave sec 4's stated-pivot GATE exists to close, and it is NOT
built. Separately, Am/1000's `Em V` raised neither of its two D's: C -> D-sharp is three
semitones, so spell_lines._revert_augmented_seconds reverts rather than leave an augmented second
-- the engine's melodic-minor discipline working.

Docs moved in the same change: weaver_algorithm.md sec 2.5a (new) plus the axes table, the module
map and Placed's field list; fingerprints_w8_weave.md sec 4 gains a STATUS block saying the mint
is built and the gate is not; weave_station_key's and driver_pipeline._gate_and_score's docstrings
no longer say the channel is unsounded. The finding gains a fifth pass.

GATES: lawcheck exit 0 on all five changed .py; validate.py OK (489 findings); 118 targeted tests
green across weave_alteration, weave_station_key, weaver_search, weave_realizer, driver_weave,
weave_dwell_law, weave_support, weave_displace, weave_demud, piece_checker_pitch_field,
notation_spelling, lawcheck_l025. weave_alteration.py is 20 statements against M008's 80.

NOT COMMITTED and NOT auditioned. The piece for the blind read is
output/f0411_after/sinfonia_C_1002.note (32 bars, 644 notes, 0 errors, 1 warning, no
monotone_pitch_field).
