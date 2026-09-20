## 2026-09-20 (22:42) — The half-bar frame works and is not the fix: the stretto gate refuses every suspension

#0503 asked for a piece. Three duetti were composed off the never-promoted `4-4_1bar_half_bar_2v`
frame -- one genre, one key, one seed, changing only the pinned row -- and blind Bob refused all
three. The frame was installed under the PIN-ONLY `imported` root so no genre's blind draw could
reach it and nothing else moved.

THE FRAME IS NOT AT FAULT. All three times Bob read its harmony off the notes unprompted ("I for
half a bar, V for half a bar"), and 12-13 of each piece's 13 entry bars carry two different chords
on the realised grid. `harmonic_rhythm: half_bar` is a genuine single variable on the imitative
path -- that Form owns no `figuration` spans, so `harmonic_planner_clock._splits` never fires and
the trace carries no CLOCK node.

TWO ROOTS, both in `subject_dcp_stretto` rather than the library.

#0511 (new, high). `_check_verdict` REJECTS an offset outright for any 2nd, 4th, 7th or tritone on
a STRONG beat, and merely costs one on a weak beat. A suspension's dissonance falls on the strong
beat by definition, so NO certified stretto in any frame can contain one. `checker.piece_checker_dissonance`
admits exactly that figure, so the two halves of the system disagree about the same vertical. Bob
found it unaided on run 3, down to the beat: the one dissonance of real duration sits on beat 4 --
weak, hence admitted, hence unprepared. His sentence: "it never lets a dissonance last long enough
to need resolving."

#0509 (new, high). The same gate compares SEMITONE classes, so a chain of diatonic tenths
(alternating 15/16) is invisible; `detect_parallel_faults` keys on the interval being PERFECT and
never compares the previous one. Measured: a scalar head plus a delay that is a whole number of
its own note values gives parallel motion -- 4 of 4 parallel rows have a `scale(...)` head, no
non-scalar row has any.

#0511 unifies the cluster. `quality = consonant / total` plus a hard strong-beat consonance gate
means every property that removes friction survives -- a chord-tone line (#0503), a static tail
(#0497), a stalled pair (#0498), a parallel chain (#0509) -- and the one figure that creates
friction legitimately is refused before it can be scored. #0496/0497/0498 updated to say so.

ALSO: #0510 (medium), the tonal answer mutates a degree 5 that TERMINATES a stepwise rise, turning
the climb into a repeated note; the rule's measurement covered opening and passing 5s and the
arrival case falls to the mutating side by default. The pieces contain their own control -- Bob
called the same mutation on an OPENING 5 "orthodox, and right".

#0500 measured from this angle: all 500 rows fill their bar exactly, so slack is 0 and the
follower always loses the last `delay`, which on a half-bar frame is always the dominant half.
Strictly upstream of #0503's ruling. Two more independent blind detections of it.

METHOD, twice against me. My first subject screen was fooled by degree 5 (a member of both I and
V), so a tonic arpeggio closing on 5 scored a perfect "harmonic change". My second measured how
strongly each half articulates its own chord -- which selects FOR chord tones, the very property
that makes a stretto consonant. Both are the same trap the findings describe, one level down: a
measure maximised by the property that kills the music. Measure the thing you actually want.

RULING NO LONGER OWED: do not promote `4-4_1bar_half_bar_2v`. It would change what every imitative
genre draws and buy none of what it was swept for.
