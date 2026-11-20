# Organ toccata pilot

The standalone organ toccata follows three processes identified in the corpus study of BWV 565
([R5, organ toccatas](toccata/study_2026-10-08/R5_organ_538_540_565.md)). It draws a subject from the
committed one-bar, three-line DCP frame. The first manual states its head, then plays an octave
echo, an inversion and a fragment. The pedal answers alone before the upper manual develops
the contour over changing rhythms. A head fragment takes the foreground on the second manual
in the chordal phrase. The pedal releases before this solo answer. An outer-voice cadence closes the piece.

The pilot uses authored phrase lengths and harmonic routes. The composer reads no source
score. The same subject pin can be supplied to a separate four-voice fugue in the library frame.

One organist plays up to four lines. The right hand carries the lead, the left holds the two inner
chord tones on its manual, and the feet carry one pedal line. The replies are close-set triads;
only the chordal phrase uses all four lines. Engraving uses the existing grand-staff layout.

The CLI entry point is `--genre toccata`. The first audition is D minor, seed 1000.

The default opening is the call. Select `--variant sweep` for a continuous opening over the same
four bars. The manual starts with the library head in its original rhythm, then passes through
a rising run, a two-octave descent, a renewed ascent over the dominant and a broad tonic landing.
The turn-runs follow the process in the [BWV 564 study](toccata/study_2026-10-08/R6_organ_564_566.md).
The pedal and chordal phrases use the same plan in both variants.

Select `--variant pedal_entrance` for eight solo pedal attacks after the manual call. The feet
state the subject fragment in eighth notes and run back to the tonic. The manuals reply with a
four-part chord and resume the run. The pedal stays out of the later lower-manual solo.

Select `--variant chord_flourish` for manual chords alternating with the subject-derived run.
The seed places an uninterrupted flourish in one of the two interior opening bars and chooses
how long each chord holds. A chord launches the opening and another crowns its last bar.
The later sections and harmonic route still use the pilot plan.

Select `--variant running_imitation` for a running exchange between the manuals. The seed selects
a quarter-bar or half-bar answer delay, with room reserved for the complete subject head. The
manuals answer at the octave and overlap on a brief diatonic third. The feet enter in bar 5.
