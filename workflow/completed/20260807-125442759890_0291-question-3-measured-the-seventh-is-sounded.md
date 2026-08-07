## 2026-08-07 (12:54) — 0291 question 3 measured -- the seventh is sounded, and the dropped tone is the fifth

#0291's question 3 was ruled "measured FIRST, before questions 1 and 2 are answered at
all" and then never measured. It is now, by `tools/mine_seventh_realisation.py` over the
same 96-prelude slice S18's draw table was mined from -- 5,755 seventh spans, 4,036 triad
spans as the control, 35-movement two-actuator subset beside them. Full tables and every
caveat in `planner_authority_measurements.md` S8.10.

**The answer is voice it. The premise the question was written on is refuted.** The seventh
is not implied in two voices: it sounds simultaneously against another tone of its own
chord in 88.7% of two-actuator seventh spans, it is in the BASS in 18.1% of them, and it
holds as much of the span's sounding time as the third does (.217 against .218). The tone
Bach actually drops from a four-note chord is the FIFTH -- absent in 20.8% of seventh
spans against the third's 13.8%, while a triad's fifth is never absent -- which answers
question 2 for free: a three-rung figure choosing three of four tones drops the fifth.

**Question 1 is narrowed, not settled.** The seventh differs from the third and fifth in
exactly one place: its approach. Leapt to 32.6% against 44.6% and 53.2%; walked into
49.6% against 23.7% and 22.0%. So converting the ladder to `slot.chord_pcs` buys the third
of Bach's sevenths an arpeggio can state and none of the half that are stepped into.
Saying otherwise would be the over-claim the finding exists to stop.

Predictions were written before the run; two were badly wrong and both are recorded as
such. I predicted the seventh would be a passing brush at 10-14% of the span's mass (it is
21.7%, a peer of the third) and that verticality would collapse in two voices to 35-45%
(it is 88.7% -- the bass is HELD under the figuration, so the seventh nearly always sounds
against it). The prediction that held exactly is the structural one: presence is 100.0%
with 0 of 5,755 exceptions, forced by `score` = weighted precision x unweighted recall,
and it is flagged in both documents as forced rather than sold as a discovery.

Two cross-checks, both clean: the mine's 5,755 + 4,036 spans equal `mine_chord_quality`'s
own 9,791 chords for the slice to the chord, and re-running that tool after its refactor
reproduced `chord_quality.yaml` byte for byte.

Also here: `analysis/io/mined_slice.py`, the staged-slice reader extracted from
`mine_chord_quality` so two mines of one population cannot hold two ideas of which
movements it contains -- and a live hole its first test found. `paths.mined_dir` guarded
with `os.sep not in slice_name`, which on Windows is the backslash alone, so a
forward-slashed `../other` walked through the one guard that exists to keep a slice name
from escaping `data/mined/`. Fixed at source, with the reject fixture.

No engine code was touched, so there is no pipeline run and no Bob/Chaz checkpoint to
report: nothing in the composer moved, and auditioning an unchanged engine would say
nothing. `tests/analysis/corpus_provenance_test.py` has one red test; it is red on a clean
worktree at the same commit and is the deliberate one on master, untouched.
