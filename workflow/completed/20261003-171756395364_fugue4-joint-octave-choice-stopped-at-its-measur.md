## 2026-10-03 (17:17) — fugue4 joint octave choice -- STOPPED at its measurement, not landed (record s/joint-octaves-record): seam leaps are piece-level

fugue4, the JOINT octave choice (plan step 4 of nvoice_remaining; Bob: leaps at task joints 5 of 9, parts under the
bass, inner collisions) -- STOPPED at its own measurement, NOT LANDED (one attempt, the structural-wall rule). Record
branch s/joint-octaves-record 132a387e9 (do NOT ff); design + record output\octaves\design_joint_octaves.md there.

Measured first (octave_faults over fugue4 C 1-3 / Dm 3-5; Bach's 19 four-voice WTC fugues on canonical.db): struck
unisons already Bach's (ours 0.6-3.1 / 100 notes, Bach 1.7); leaps of a 7th+ 1.7-5.3 / 100 notes (Bach 2.0) and 44-75% of
them at a bar line (Bach 24%); an upper part under the bass at 0-14% of onsets (Bach median 0, p90 0.9%). Root read in the
code: every line of a block seated alone (`seat` per voice), and a march chunk's cells at their part's centre whatever
the part had just sounded.

Built (one critique round, no FATAL, four majors folded): `weave_joint_seat.ranked_seatings` -- a statement's or an
exposition step's line parts seated jointly, each part's home seat and the octave either side, the lead's subject at
home, ranked by (join misses, onsets under the sounding foundation, struck unisons, distance from home), walked in rank
under one coordinate; `weave_march_seat.chunk_shifts` -- each march chunk's weaving parts given, at their first copy, the
octave shift joining their own last pitch without crossing, HELD for the chunk. The stretto left alone (its delay
certificate is octave-dependent).

The confirming compose (fugue4 C 1, 0 errors) SURPRISED: leaps of a 7th+ rose 20 -> 27, at bar lines 15 -> 23
(predicted <= 7). The joins CHAIN: a part that joins every block follows its line and drifts -- C 1's part 1 climbed bars
7-9 (67 -> 88) until no octave in its compass could join, then fell 24 semitones at bar 10. Per-block seating, joint or
not, only moves a seam leap to where the drift meets the compass or a home-anchored block. The cure is a PIECE-LEVEL
register trajectory per part (join AND return home), i.e. the register DP -- walled (KB3.8a.4, its new basis owed: a
per-part HOME at N=3). The mechanism is kept on the record branch as the per-block executor such a plan would drive.
