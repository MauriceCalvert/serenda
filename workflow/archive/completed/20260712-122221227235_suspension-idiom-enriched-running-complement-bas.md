## 2026-07-12 (12:22) — Suspension idiom enriched: running complement bass + short chains (Bach-grounded)

Enriched the `suspension` figuration family after the operator judged the bare
skeleton "just descending, rhythm flat, boring" and directed "look how bach did
it".

BACH ANALYSIS (bach.db, main-checkout): dissected Sinfonia 11 Gm BWV797 b29-33,
Sinfonia 2 in C BWV788 b21-22, Italian Concerto Andante BWV971/ii b14-16 (locator
+ dumper in session scratchpad). Findings: (1) SOMETHING always runs -- while one
strand suspends, another runs 16ths, and the running role SWAPS between voices
(carrier-swap); (2) the bass is active/diminished, never a static whole-note;
(3) chains are SHORT (3-4 links), not octave slides. Saved as memory
bach-suspension-chain-surface.

BUILD (increment 1): the LOWER voice is now a continuous running COMPLEMENT -- a
gentle per-eighth dip figure (_RUN_PATTERN) anchored to its structural note on the
downbeat, the resolution beat, AND the last pulse (so every strong vertical and
every seam stays the 7th/6th/imperfect -- R015 + D013 by construction), dipping
below on the weak pulses. Chains capped at _MAX_SEGMENT_BARS=4 (Bach's length).
The upper suspension line is unchanged. Because the bass now MOVES (not a whole-bar
pedal), R015 genuinely checks the suspensions now (no pedal exemption).

TWO FIXES en route: literal_repeat (the first dip cell repeated within the bar ->
made the bar a single non-repeating figure), and parallel_perfect at the
span->cadence seam (the bass's last eighth made an octave with the resolved upper
-> anchored the last pulse back to the structural note = imperfect).

TESTS: 11 pass (added check_complement_bass_keeps_moving [>=4 bass notes/bar, was 1]
and check_chains_stay_short [reset <= _MAX_SEGMENT_BARS]). Sweep: 8 major+minor
keys 0-error/0-warn. lawcheck clean.

NOT YET BUILT (increment 2, offered to operator): carrier-swap -- the suspension
migrating to the LOWER voice (a 2-3 bass chain) while the upper runs -- needs the
second suspension geometry.

Re-auditioned per the render SOP: Seufzer / Bm / 100bpm / seed 1000, HUMANISED
render, delivered the mechanical .mid + .flac (no .rpp) to D:/Downloads. Still on
s/suspension-chain, uncommitted.
