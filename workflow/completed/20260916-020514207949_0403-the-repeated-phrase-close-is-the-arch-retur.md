## 2026-09-16 (02:05) — #0403: the repeated phrase close is the arch returning to base, not the per-piece variant

Traced #0403 before designing anything. The finding asked which component carries the
pitch identity of the repeated close, and marked it explicitly as an open question. It
is answered, and the answer refutes the lever the finding proposes.

REPRODUCED. sarabande Am/1003 composes clean (21 bars, 111 notes, 0 errors, 0 warnings),
so the fault is purely perceptual. The replay is exact in both voices: melody bars 7 and
18 are E4 F#4 G#4 B4, bars 8 and 19 are A4 G4 A4, with matching durations; bass bars 7
and 18 are E3 E3, bars 8 and 19 are A3 C4. The trace shows three gait spans -- bars 1-8,
9-9, 11-19 -- all stamped [variant motif=577 cad=33 peak=2/5@4].

THE RHYTHM HALF IS THE VARIANT. _phrase_rhythm writes cadence_cell into the last bar of
every span, and that cell is _cadence_candidates(...)[variant.cadence_rank % len], drawn
once per piece.

THE PITCH HALF IS NOT. _melodic_anchors anchors bar i at the chord tone nearest
mel_base[i] + _arch_offset(i, n, peak_fraction, peak_steps). At i = n-1 the arch's
else-branch computes frac = (n-1-i)/(n-1-peak) = 0, so it returns zero for EVERY
peak_fraction and EVERY peak_steps. The closing anchor is therefore just the chord tone
nearest mel_base[last], and mel_base comes from the bar's grid slot. Both closes are Am
cadential bars with the same slot, so same base, same anchor, same walk. The arch is
designed to return to base at the cadence; the replay is that design meeting two phrases
that close in the same key.

The two spans are DIFFERENT LENGTHS, 8 bars and 9, and still close identically -- which
rules out a coincidence of equal n. Their penultimate bars coincide only by arithmetic:
peak = 3 in both, and round(4 * 1/4) = round(4 * 1/5) = 1.

CONSEQUENCE. The finding's step 2 proposes a per-span planner draw of whatever carries the
close. That moves cadence_rank, hence the closing RHYTHM, and cannot move the closing
PITCH at all. Bars 8 and 19 would keep the same anchor pitch with a different note count
-- still a replay to the ear, and the finding would reopen. A pitch lever has to act on
the arch's endpoint, or on the cadential harmonic frame, or the project has to rule that
two phrases closing in one key SHOULD share pitch material. Not designed here.

STEP 1 HAS NO MINED TABLE. data/mined covers canons, inventions, preludes, motion-preludes
and sinfonias; the only shared close table is _corpus/close_shape.yaml, which is about the
FINAL close (a length CDF over 433 movements, and a dominant-interval table over 68
two-voice closes). Nothing measures how two PHRASE closes differ within one dance, so the
measurement must read canonical.db directly, as #0389 did. The corpus supports it: two-
actuator barred movements number 16 sarabandes, 18 gigues, 17 allemandes, 16 courantes,
10 bourrees and 4 gavottes. MINUET IS ZERO -- there is no minuet in the corpus at all,
which is worth noting because the design comments justify the one-identity stamp as "a
minuet keeps one identity".

Also noticed, a small D003 gap: the L2g Gait trace line prints motif, cad and peak but not
secondary_rank or rhythm_plan_rank, so which rhythm plan produced the penultimate bars
cannot be read from the trace. Not guessed.

Not traced: step 3's octaves (bars 6-7, 17-18, and the 13 bare octaves).
