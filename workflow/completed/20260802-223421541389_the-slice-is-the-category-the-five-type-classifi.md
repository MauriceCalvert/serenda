## 2026-08-02 (22:34) — the slice is the category: the five-type classifier is DELETED

Operator: *"it's not so much the broken law, it's that the code restricts what bach wrote to
5 categories, which is nonsense."* Agreed and done.

WHAT WAS THERE. `extract_type_grammars.classify()` sorted every piece into one of five
PRELUDE types by an if-chain over device presence. Four specific failures, all measured on
our fifteen inventions:

  * NOT CATEGORIES OF MUSIC -- a truth table over the detector's own 8-token vocabulary.
    `imitative` meant "the detector emitted D.imitate", nothing more.
  * TOTAL, WITH A REMAINDER -- `return "figural"` was the else-branch, so 3 of 15 were
    labelled by exclusion rather than resemblance.
  * ORDER-DEPENDENT -- 5 inventions carry D.solo, but 4 also carry D.imitate and were caught
    one line earlier. Their label reflected cascade order, not which trait dominates.
  * CLOSED -- no sixth bucket without editing Python. A slice selected BY catalogue genre
    (`--genre invention`, from a catalogue carrying 38 movement genres) came out wearing
    prelude names, in files that would have overwritten the prelude-mined ones: same
    filename, different music, no record of which slice.

It also ignored what the corpus already states. `tMovementClass` gives a class per movement
on three axes with confidences (`form fugue [0.75] | idiom cantabile_melodic [0.66] | texture
imitative [0.85]`); `build_grammars` opened the DB only to check id identity and count bars.
Nothing in `src/analysis/device/` reads that table. #0258's pattern again.

And the SAME RUN had already produced a better taxonomy: the form workflow discovered four
form types over these fifteen with members, exemplars and adversarial verification -- it
REFUTED one of its own -- plus six opening archetypes, one refuted at byte level. Phase 10
ignored all of it and ran the if-chain.

WHAT IT IS NOW. `build_grammar` (singular): ONE grammar per slice, named for the slice,
`meta` carrying `slice` + the corpus stamp beside `type`. The 15 inventions are now one
aggregate of 15 rather than four fragments of 8/3/3/1, and the honest start distribution is
visible for the first time: D.trade 9, D.solo 5, D.sequence.down 1. `classify`,
`_TYPE_DEFAULT_R` and `_DEFAULT_OUT_DIR` are all deleted.

THE HAZARD IS DELETED RATHER THAN GUARDED. `_DEFAULT_OUT_DIR` pointed at
data/grammars/device_schedule/ and an AST check stood guard over calls that forgot `out_dir`.
Both `out_dir` and `slice_name` are now required keywords with no default, so the mistake
cannot be made, and the guard is replaced by a signature check that both stay defaultless
plus an assertion that `classify`/`_TYPE_DEFAULT_R` never come back. A default you cannot
forget beats a check that catches forgetting it.

VERIFIED the composer still accepts the output: `device_schedule.grammar_load` requires
`meta.type` + `schedule`, and loads inventions.yaml with 15 members. Nothing in
data/grammars/ moved.

TWICE IN ONE SESSION a scripted replace wrote a falsehood into prose ABOUT the thing being
replaced -- first "`data/mined/` is gitignored" (the opposite of the ruling), then a rename
that turned an assertion into `hasattr(_MINE, "_COMPOSED_GRAMMARS")`, a name the module never
had, which would have passed vacuously forever. Both caught by re-reading every substituted
site. The lesson is the same both times: a blind substitution is safe in code and unsafe in
the sentences that explain the code.

309 passed (tests/analysis + device_schedule_walk + chromatic/grammar); lawcheck clean.

FOLLOW-UP, not done: the module is still called `extract_type_grammars.py` and there are no
types any more. The name is stale. Renaming touches ~9 sites including a parallel session's
imports, so it is flagged rather than taken.
