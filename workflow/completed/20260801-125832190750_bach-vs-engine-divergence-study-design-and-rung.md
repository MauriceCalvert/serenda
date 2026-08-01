## 2026-08-01 (12:58) — Bach-vs-engine divergence study: design, and rung R6 measured

Scoped the operator's experiment -- take a real Bach piece, give the engine Bach's own
material, and study why its decisions diverge -- and ran its ceiling rung.

DESIGN. "Feed Bach's opening exactly and let the engine continue" is not available: there
is no continuation mode anywhere in driver, planner or any model, and given material can
only enter as a GeneratedSubjectPair. The design adopted instead is an ablation ladder
that pins Bach's decisions one ontology.md layer at a time, top-down (R0 free-running ->
R1 subject -> R2 metric -> R3 tonal -> R4 entry map -> R5 episode plan -> R6 the checker
ceiling), with the rung at which the output stops being wrong naming the layer that owns
the deficit. Two methodological commitments: the comparison is analysis(Bach) against
analysis(engine) through ONE extractor, never Bach's notes against the engine's trace;
and every divergence is labelled not-representable / representable-but-not-chosen /
chosen-but-not-realised. E008 does not block this (it is scoped to prior ENGINE output),
but the study must never become a distance-to-Bach score -- that was tried and dropped
(tools/bach_ruler.py).

The 15 two-part Inventions are the population: exactly 2 actuators each, near-monophonic
so IOI duration is real duration, monothematic, and 15 of them rather than an anecdote.

R6 BUILT AND RUN over all 15. tools/analysis/corpus_check_cli.py drives
analysis.proof.corpus_check, which puts a real movement into the engine's own Note domain
and through check_piece. Voice is assigned by REGISTER, never by tActuator.ordinal.

THE ANALYSIS LOADER WAS READING A ROTATED GRID. canonical_reader took rawOffset/bar/beat
straight from tNote, and those are anchored on the movement's first NOTE rather than on
tMovement.origin_tick. BWV 772 opens with a semiquaver rest, so its whole grid sits a 16th
early and every one of its eight most-populated beat buckets was an off-beat. New module
analysis.io.canonical_grid derives the grid from onset_tick and origin_tick through the
corpus's own metre helpers; the reader no longer touches the stamped columns. It does not
repair them -- filed as #0233 instead, with the root cause and the rebuild.

THREE FINDINGS FILED. #0233: the #0225 fix landed in _origin() only, so _quantise_movement
kept its own MIN(onset_tick) anchor and the commit's claim that "MIN(onset_tick) is gone"
is false; 443 of 1242 metred movements are rotated; certify's field rule is satisfiable by
the defect and the seven shipped checks test the pure half. #0234: mine.py rolls its own
compound-metre test that excludes 3/8, contradicting is_compound_metre's own docstring and
costing BWV 774 and 777. #0235: nothing bridges the corpus's written-out ornaments to the
engine's ornament SIGN.

R6 RESULT. 26 errors over 14 of 15 movements -- against a prediction of zero. One movement
(BWV 779) is refused outright: an actuator sounds three notes at once and the engine's
Note.voice is monophonic. That refusal is served as a query rather than asserted or
papered over, because splitting a hand into sub-voices is refused work and keeping the top
note would measure a reduction instead of the music.

All 26 errors trace to ONE cause: written-out ornaments. BWV 778's lower voice is
47 48 47 48 ... twenty-one times -- a trill -- and it produces both that movement's
literal_repeat and all four of its parallel_perfect flags, each trill step read as a
structural voice move. 19 of 19 parallels are an a-b-a-b oscillation of at most a whole
tone involving the flagged pitch. An automated backwards-looking test attributes only 15;
the four it misses are cases where the fault IS the trill's first step, and they were
confirmed by reading the passages rather than by loosening the test.

So real Bach's counterpoint PASSES the engine's checker -- six of the fourteen expressible
movements are error-free outright -- and the ceiling is not a counterpoint rule but a
note-versus-sign encoding mismatch. The same cause blocks R1: mine.py's 1/16 grid floor
rejects BWV 772 for its eighteen sub-semiquaver ornament notes. One missing pass, ornament
collapse, unblocks both rungs.

R1 NOT STARTED. Its design changed on this result (ornament collapse is now a
prerequisite), and the injection seam is still one wire short: driver.compose calls
generate_pair without subject_source and the ABC omits the parameter.

Tests: 14 new checks over the grid derivation and the R6 domain entry, each discriminating
fixture asserting the two anchors DISAGREE so it cannot pass vacuously, plus reject
fixtures for an origin after the first note, an unusable metre, a double-stopped actuator,
an off-grid duration and a mid-movement metre change. tests/analysis 177 passed 28
skipped; lawcheck clean; validate.py OK 228 findings.
