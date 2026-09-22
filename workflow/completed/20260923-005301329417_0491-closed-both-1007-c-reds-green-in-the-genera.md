## 2026-09-23 (00:53) — 0491 closed: both [1007-C] reds green in the generator -- the clock pinned at a marginal, the roof read two populations

#0491 closed on `s/f0491-chord`: both `[1007-C]` reds green in the generator, no band and no test touched.

**The strand red was the clock, and the mechanism on record was wrong.** `_strand_slots` never
weight-draws slot 0 (forced where pinned, excluded otherwise); the refuted "0.579/1.368 = 0.423"
text is corrected in the finding, `cello_prelude_rules_layer.md` S5, `continue_code_drain.md` and
`todo.md`. The clock pins only a CARRYING window and pinned it at the MARGINAL over every window
(0.524). Bach's conditional -- of the no-adjacency windows that carry the anchor, how many open on
it -- is 39/62 = 0.629 in BWV 1007 and 87/157 = 0.554 in 1009, the same counts under the census's bar
anchor and the chord window's lowest pitch. Strand slot 0: 0.445 -> 0.518 (floor 0.465).

**The chord red was the same population read twice.** Slot-1 chord share by window seat count put
our narrow-window share at Bach's ALL-window one (0.111 vs 0.119), not his no-adjacency one (0.066):
the roof's `window_gap` still read every window, and every BWV 1007 window narrower than a fourth
restates a pitch inside itself (4 of 4), so the weave filled those with a filler forced onto a
non-chord step. The conditional clock alone lifts slot 1 0.783 -> 0.791 (a slot after the pinned
bass is never boxed by the repeat law); the no-adjacency gap and strike histograms to 0.804 (floor
0.791).

**Built through the mines, promoted, never hand-edited:** `mine_cello_prelude_strands.py`
`stat_carrying` + `figure_level_no_adjacency`; `mine_cello_prelude_voices.py`
`filler_seats_no_adjacency`; both models re-point `clock.opens_window`, `weave.strikes_bass/top`,
`forced_share`, `two_seats_lower_share` and `top.window_gap`. Mined diffs are additions only (plus
`voices.yaml`'s stamp, 09-17 -> 09-21).

**Gates.** `solo_line_weave_test` 4 failed/8 passed -> 2/10 (both `[1009-F]`, older than #0491);
`solo_line_line_test` + `solo_line_weave_figure_test` + model test 11 failed/82 passed before and
after, same eleven; lawcheck `--new-only` exit 0 on all seven touched .py; M008 measured directly
(largest edited module 65, largest function 15); validate OK. E011: 0.731 / 0.784 / 0.463 of notes
moved on seeds 1006/1002/1013 in C, all error-clean. Blind Bob, four reads (two after, the same seeds
at the base): all refuse, on the same faults before and after -- the figure's hold and the register's
arch -- fault-scoped a PASS; 1006's bass-less stalls shrink from bars 12/20-22/31-33 to 21-22/31, and
1013's bass goes from "the ear cannot follow it" to "the only layer with direction".

**Left, in S5 ("What #0491 leaves"), none filed:** `[1009-F]` slot 0 is a per-NOTE row (281 notes
over 252 windows, double stops) read by a per-WINDOW gate -- the conditional clock puts it 0.001 over
at bass and top inside an already-red check; the roof is non-chord 0.42 of windows against the
model's 0.195 and is four fifths of the remaining chord gap (the inside-bar class table pools the
bar-line moves); the filler reads whole-slot function counts; the S22 family `opens_window` is still
the marginal; one opening rate serves pedal and free windows.
