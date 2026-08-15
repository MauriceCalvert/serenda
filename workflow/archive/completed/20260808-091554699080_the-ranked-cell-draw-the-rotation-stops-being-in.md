## 2026-08-08 (09:15) — The ranked cell draw: the rotation stops being inert, and a defect three days older surfaces

Unit 2 of the S11.7c order. ONE commit on s/vm.

    aeca9e67  feat(planner)  draw ROTATING cells first, so the rotation is no longer inert

THE CHANGE. `_rotating_first` stable-sorts the already-shuffled cell pool so rotating cells are
drawn first -- a PREFERENCE, never a filter. The seeded shuffle still decides order within each
rank, every gate is untouched, and nothing can be emptied; as a hard rule the same threshold
empties the pool at 3/8. Operator-ruled, and sequenced after the seventh fix deliberately so a
failed audition could be attributed.

TWO SPEC CLAIMS DIED ON READING THEM. `seats` was cited as the ranking precedent to copy: it is a
hard FILTER, so the ordering had to be introduced rather than followed. And "7 of the 15 cells
rotate" is 5, with 10 whole-bar rather than 8 -- both sub-counts went stale at a re-mine that left
their total of 15 correct. A sub-count that survives a re-mine while its parent does not is the
shape that looks verified and is not.

IT DID NOT COMPOSE, TWICE, AND NEITHER FAILURE WAS THE RANKING'S. `_peer_step` divided the bar by
the figure's NOTE COUNT -- an average, not a note value -- so a 6-note bar produced a 1/6 peer grid
the dyadic .note writer refused. 4 of the 15 drawable cells do that, and THREE of the four are
whole-bar cells the ranking DEMOTES: any seed drawing one would have failed identically since
2026-08-05. Exposure, and for once settled by a count rather than by the story I had told four
times already. The second failure was my own: resolving the step DOWN to a note value is equally
legal and inverts the guarantee, handing a 6-note figure an 8-onset accompaniment. UP is the
direction; the failed attempt is named in the code so it is not re-derived.

THE ASSERT THAT FOUND IT. `note_decimal(value)` could name only the rule it broke, never the note
-- not the voice, not the bar, not even whether the value was an offset or a duration. Moved to the
caller, which has the whole event, and it named the failure in ONE run with no instrumentation.
Second time this session the L021 repair was the diagnostic.

RESULT, against unit 1's tip: six genres byte-identical, notes 264 -> 344, and the dashboard
verdict falls from FOUR measures out of band to ONE. notes_per_bar_var 1.64 -> 3.49 IN,
ambitus_spread 2.691 -> 5.495 IN, recurrent_bars 0.725 -> 0.675 marginally in (p90 0.6857),
shape_ratio 0.5 -> 0.611. notes_per_bar 6.6 -> 8.6 remains out -- and the drawn cell is the
LOWEST-yield rotating cell in the pool, so that is the floor of the range.

WHAT I REFUSED TO CLAIM. Recurrence's RAW recalls ROSE (34 -> 36) while its share crossed the band
by 0.011: the ranked draw did NOT reduce verbatim duplication, the campaign measured it cannot, and
a band crossing does not rewrite that. ambitus_spread closing is a different mechanism covering
unit 1's narrowing, not a repair of it. And notes_per_bar_var was predicted to stay flat and did
not -- only separating it from notes_per_bar made that visible.

chord_not_stated 6 -> 19, classified: 15 body + 4 tail, the tail IMPROVED. By role: 10 sevenths
(unit 3's), 7 root-drops (D4's cost, OPERATOR-RULED ACCEPTED at 19.4% against a structurally
predicted 16.7%, with the error bars recorded as a limit on the number rather than a hedge on the
ruling), 1 third and 1 fifth inside Bach's drop set. The bar-type split is DEGENERATE on this seed
and I recorded it as such -- it confirms the attribution without discriminating.

METHOD. Four false-green generators are now recorded as one pattern (S11.8), the fourth being the
worst: a fixture built from a spec's expected VALUES went green against an implementation that
breaks the piece, and its first replacement -- a property test that RE-DERIVED the slot count --
passed too. A test that reimplements its subject checks the reimplementation. And the volatile-
ordinal rule now covers any running count in the spec: two parallel series in one document, counted
across, put a gap at generator 4 and sent two stale ordinals into test docstrings.

Bob NOT run. Next: unit 3, option (a), soprano-led bars only -- bass-led bars already sound the
seventh and cannot change.
