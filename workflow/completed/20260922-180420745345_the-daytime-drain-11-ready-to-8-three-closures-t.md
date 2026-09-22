## 2026-09-22 (18:04) — The daytime drain: 11 ready to 8, three closures, the L010 v half built, and a ruling's scope question answered

Drained the READY queue from 11 to 8: three closures, one ruled build, and one measurement that
answers an operator ruling's own scope question.

TRIAGED ALL ELEVEN FIRST, because the drain note's own measurement says 43% of this queue's
closures close on a wrong PREMISE rather than a repaired defect. Eleven read-only reads, one per
finding, each required to verify the claim in the source before proposing anything. Result: ONE
finding's premise holds unchanged (#0415). One is refuted outright (#0515). Nine are partly
refuted -- the head states something the code no longer does while the tail already knows.

BUILT -- #0411's `v` half, the L010 amendment (operator ruling 2026-09-22).
`harmonic_planner_resolve._should_force_dominant` now upgrades a degree-5 D slot in a MINOR local
key unconditionally, through the existing forced-dominant branch, so no second mechanism (A007).
Major untouched: there the plain triad already IS the dominant, which is the 100-point asymmetry
the ruling names. The minor VII is deliberately NOT swept in -- it is D-function in both modes and
a rule keyed on `function == "D"` alone would take it. Nine-check test with FIVE reject fixtures.
Doc drift cleared at six sites plus the composer's guide.

Measured before and after on three sinfonias, same seeds, same checkout, patch recipe (never
`git stash` in a worktree): minor `V` slots minted 5 -> 9, SOUNDED 1 -> 3, and exactly ONE note
moves per affected piece. Am/1000 is bit-identical because all five of its minor V slots were
already forced. So the change converted exactly the four `Dm v` slots the finding enumerated, and
nothing else.

BOB, BLIND, FOUND THE NOTE AND SAID IT IS NOT ENOUGH. Asked last whether the D minor stretch has
an audible leading tone: *"There is ONE C-sharp in the whole of bars 13-17 ... against roughly
eighteen C naturals. So the stretch is modal and unled."* That is the honest verdict: the WARRANT
is built and the STATEMENT is what is missing, which is the stated-pivot gate this finding already
owed. His refusal is fault-scoped elsewhere -- his ranked #1 is that all seven subject entries are
on C at the octave, two F-sharps in 644 notes and both in bar 29 -- so it does not end this change,
but it does not release it as audible either.

Four of his observations verified against the file because they are measurements: 30
octave-displaced steps (he said 28) across 21 of 32 bars; both +19 leaps in bar 7; zero accidentals
in bars 1-11; exactly one thirty-second note in 644. THE FIRST ONE MATTERS BEYOND THIS FINDING --
the shared register root of `continue_code_drain.md` 3b, found by the ear in the WOVEN genre with
no knowledge of that diagnosis. That family was diagnosed on preludes, inventions and duetti; this
is independent evidence it governs the weave too.

CLOSED #0515 `superseded`. Its `scope:` names `planner.register_script_costs._material_span` -- a
symbol that exists NOWHERE in the tree. The route is gone too: `_episode_span` builds from
`episode_bands`, and `_DEFAULT_REACH` survives at exactly one live call site, the figuration WALK.
Carried forward: the two built halves with shas (65%->35%, 40%->29%), the named cure that was built
and measured a NO-OP, and the real defect underneath -- the same placeholder on the walk, which
unlike the episode's is NOT dark and reaches the notes.

CLOSED #0507 `implemented`. The ruled metre gate is built (`cell_fits_metre`, `f0714bf37`), gated
at all four call paths, 10 green tests with a reject fixture per clause, no metre emptied. The owed
Bob read was taken and he does NOT repeat the 6+6 verdict; his central fault is the top line's
absent contour, which is outside this finding's entire scope.

CLOSED #0417 `superseded`. Its title symptom is repaired on BOTH close paths (`db9bccd36`,
`aa27fa513`), both verified ancestors of master, while the head still stated the 2026-09-16
symptom. It had been re-framed in place FIVE times, which is the anti-pattern `way_of_working.md`
names by that word.

AND ITS INSTRUMENT WAS RESCUED. `tools/probe_close_band.py` existed only on the ear-refused branch
`s/f0417-close` (470a50697). Unlike `probe_ours_close_floor.py` it imports nothing from that build
-- only corpus readers that are all on master -- so it was carried across and re-run:
**76 of 76 strict-2-voice Bach movements satisfy `under_floor <= 7` AND `over_ceiling <= 4` at the
same time. Zero break either.** And `slack` is under the 11 a rigid whole-octave body needs to be
GUARANTEED a seat in 8 of 76 -- so his gestures are SHAPED to fit, not seated cleverly. That is the
sentence that decides the design, and it is now re-derivable in one command instead of lost with a
deleted branch.

THE MEASUREMENT THAT ANSWERS AN OPERATOR RULING'S OWN QUESTION. The 2026-09-22 *RE-VOICE THE FIGURE'S
ANCHOR* ruling is pasted verbatim into four findings (#0414/#0417/#0435/#0515) and asked one thing
first: does the lever sit inside `figure_register_trajectory`, or does it need its own seam? Taken:
`stamp_figure_register` is imported at exactly TWO sites in `src/` -- `device_schedule_model.py:69`
and `prelude_arch.py:91`, both FIGURATION forms. So it sits inside, and his STOP condition (giving
the DP the figure) is NOT triggered. **But it reaches the figuration genres only.** An invention, a
duetto and a sinfonia are `form: imitative` and never call it -- and #0414's and #0435's populations
are imitative. **And `figure_register_trajectory` is in none of the four findings' `scope:` lines;
the nearest owner is #0415.** One of them must be named the owner or four sessions will each go
looking for a build that happens in a fifth.

TWO FIGURES CORRECTED, both stated as wholes where they were subsets. #0417's invention lower-voice
`gather` is -21.94..-2.70, median -9.98 -- not -13.9..-21.9, so "~16 semitones under the body's
mean" overstated by about 6; it is about 10. And `continue_code_drain.md` 3b's "sequence_walk p99 =
10 is the only one of the five MINED bounds below 12" is false -- `exchange` is 7.53. Its conclusion
survives on the EFFECTIVE bounds `reach_bounds` computes, which floor exchange at continuation's 13.
Say effective, never mined.

GATES. Lawcheck green on every changed `.py` by explicit path with the exit code checked (it found
one L028 in the function I restructured; byte-identical at master, fixed with the same
coordinate-fold justification the file already carries two functions down). M008 measured DIRECTLY
rather than trusted from a green run: `harmonic_planner_resolve` is 75 against the cap of 80, up
from 69. Targeted band 352 passed, and it includes four tests named for the OUTPUT rather than for
the changed module -- `compose_brief_output`, `note_writer_contract`, `register_trace`, `tracer` --
which is the hole section 1 of the drain note names.
