## 2026-09-21 (21:17) — Episode holes: the follower was extended only on the last repetition

#0439 class 1 is fixed at its root; #0500 and #0518 are left open on territory, both with the
reason written into the finding so it is not re-derived.

## What was wrong

`render_grids_extend._follower_rep_grid` extended the follower's grid to the repetition's end
only when `extend=frame.is_last_rep and not frame.has_free_tail`. The leader's grid is extended
UNCONDITIONALLY (`render_repetition_lines._leader_line`), and its own docstring already gave the
reason -- "a truncate-only follower runs out of material there, collapsing the texture to a
bars-long solo". The gate asked the wrong question: not *does this repetition close the episode*
but *is this repetition's material shorter than its span*. A FRAGMENTED repetition is that case
at every index -- `_build_rep_slice` takes `upper_durations[:n_notes]` and cuts the lower line to
the same span, while `_finalise_repetition` advances a WHOLE statement whatever fragment was
stated -- so the follower simply stopped for `statement_span - fragment_span`.

The last pass blamed the fragmentation x transform PRODUCT. It is fragmentation alone:
`apply_transform`'s diminish SUBDIVIDES and so preserves total duration exactly. All six measured
holes were diminished because that is what those schedules drew. The same hole was measured on an
`original/original` rep (3/16, under the 7/16 detection cut).

## The change

The `extend` parameter is deleted; the follower obeys the leader's rule. Truncation to `rep_end`
is untouched. The added positions are beat-aligned and FREE, so the solver writes a line there:
the motor THINS (sixteenths give way to crotchets), it does not HALT -- the 2026-09-19 ruling,
which is what this class was owed. No knob was turned: no seat, band, clamp, octave or weight,
and no planner value moved. Repetition counts, spans and bar layouts are identical piece for
piece.

## Measured

`tools/probe_episode_hole.py` (new) measures the longest silence per voice inside each
repetition's own SPAN, attributed to the realiser the trace names. The span is now on the `L2e
Episode bar N (rep R, ... span A-B)` line (D003) -- this finding's own fix sketch item 1, and
without it a hole cannot be attributed, because a statement span is not a bar (3/4 of one here).

Eight pieces, 218 repetitions (invention C/1336, C/1000, F/1168, Dm/1001, G/1001 and
duetto / sinfonia / prelude C/1000): rep-voices silent for a beat or more **13 -> 0**, worst hole
**8/16 -> 0/16**. Every certified path (arpeggio, exchange, compound, pedal) was already clean;
every hole in the system was on the transform path and every one is gone.

Cost: notes 488->496 / 591->601 / 562->567 (three inventions), 827->828 (duetto); F/1168, Dm/1001,
sinfonia and prelude byte-identical. Errors unchanged everywhere (one pre-existing
`literal_repeat` on F/1168). Bars moved: 3, 10, 5, 2, 1, 1, 0, 0. One warning appeared (C/1336
bar 13, `chord_not_stated`, the joint solve moving the leader's free tail A3 -> E3) and it is not
a trade: `chord_not_stated` falls 24 -> 22 over the five inventions and no other fault class moves
at all.

`tests/episode_rep_fill_test.py` pins the three properties and was PROVED falsifiable -- re-gating
the extension fails two of its three checks.

## Bob

Blind read of invention C/1336 (0 errors, 4 warnings), asked explicitly to say where the music
thins. NOT FIT, and none of it is this change. He enumerated every thin place -- bars 1, 18, 26
(pauses, "the best-judged gestures in the piece") and bars 32-35 (a fault) -- and the three bars
this change moved (13, 14, 23) appear nowhere in that enumeration, where the baseline carried half
a bar of silence at each. Target confirmed fixed by a reader hunting for exactly it.

His root is separately tracked and unreached by anything here: "two melodic words: repeat a note
and spell a chord ... there is almost no conjunct line in this piece" and the return at bar 31
that "arrives exactly as it left" -- #0496 / #0497, and #0513's class. Bars 32-35's two bass
attacks are the RULED dominant-pedal hold (#0465, implemented on the operator's own ruling) plus
the cadence final, so that is his dissent from a ruling, for the operator. One note of this change
appears in his list of three close-spacing moments (bar 23 beat 3, D4 over B3); the other two
(bars 19, 31) are untouched baseline notes, so it is the standing hand-spacing class -- #0466,
closed superseded by #0521 (wontfix) -- and reaching for a register knob to move it is a named
hard stop.

## Left open, both on territory

**#0518** -- the remaining work is PLANNER work exactly as its own Fact 3 says: a planned cadence
opening register from `CadenceSpec` (`src/common/domain_cadence.py`) or cadence spans in
`src/planner/register_script_costs.build_dp_spans`, with `_planned_entry_seam` in
`src/driver_spans.py`. Not reachable from the episode renderer. Its band share is also insensitive
to this change: 21% -> 22% over five inventions, the transform realiser flat at 4%, the arpeggio's
27% -> 29% being bar re-attribution (its bar-voice count 90 -> 96 as mixed bars fall 44 -> 42).
The reverted fix was NOT rebuilt.

**#0500** -- route 1 does not live in `episode_planner_gaps`. `_find_gaps` is a CONSUMER of
bar-valued plan data (`EntrySpec.bar` / `.entry_bars`, `CadenceSpec.bar` / `.bars`) and returns
`(start_bar, bars)`; nothing in `src/episode/` decides the unit. A time-valued window is a change
to `EntrySpec` and its planner, then to every consumer of a gap. And even with one, the entry must
WRITE past its bar (`src/entry/`), and half of all delayed entries are followed by another ENTRY,
so the episode planner is not even on the path for them. Written into the finding.

## Carried inside #0439, not filed

`rep_end` is `rep_onset + statement_span` for every non-last repetition while an augment
repetition ADVANCES two spans, so its follower is truncated at half its territory -- the same
shape of defect one level up, which this repair does not reach. Bounded: `duetto` is the only
genre with `scope: extended`, the gate augment needs. Not touched, because `rep_end` also feeds
the dominant-prep window, the leader's extension target and the cross-repetition boundary, and
because the advance reads the SCHEDULED transform while the back-off may win on the
`original/original` fallback. Needs a seed that actually draws an augment, read rather than
reasoned about. Recorded in the finding with the arithmetic.
