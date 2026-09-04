## 2026-09-04 (17:59) — Canon corpus finding + measurement harness; the build attempt binned

Session s/canon-metrics. Salvage from s/canon-journey, which the operator binned after four hours
with no ear-visible progress. His call was right and the process critique is accurate: I hit a
surprise at the first confirming compose and kept going, running five successive narrowings of one
cost term, each because another genre stopped composing (octave, contrary, fifth). way_of_working
calls the SECOND recompose on the same change a full stop; I did five. Nothing from that build
survives.

WHAT IS KEPT, all of it independent of the binned code:

1. THE CORPUS FINDING (canon_engine.md 11.9). Measured over canonical.db's nine Goldberg and four
   Art of Fugue canons, 897 bars, pair identified by lag+shift alignment. It REFUTES the premise
   #0349 carried: a canonic pair sounding all seven degrees in 56% of bars is INSIDE Bach's
   accompanied band (39.7% pooled, per movement 0.194-0.929; Goldberg 3 reads 0.929), and removing
   the bass makes his pair DENSER (0.718), not thinner. The statistic is a proxy for note density.
   Where he thins is the BEAT: on-beat NCT 0.177 against 0.379 at the bar. So "thin the pair before
   the bass can tonicise" was never the blocker.
   Where we ARE out of band is the FREE BASS, on four axes at 3.2-4.7 sd: on-beat chord agreement
   0.372 vs his 0.692; chromatic pitch classes per bar 0.000 vs 0.466 (his floor is 0.156 and none
   of the eight reads zero); 6 distinct pitches vs 12-25; a 9-semitone span vs 20-36.
   Also recorded: the engine has no harmonic plan -- three degenerate surrogates, one of which
   (canon_bass_plan.progression) holds ONE goal degree per journey phase, literally [1]x7+[5]x3+[1]x6
   for C/1000, and discards plan_journey's own `tonicises` flag.

2. THE MEASUREMENT HARNESS. canon/canon_metrics.py (pure, 14 fixtures) + tools/canon_measure.py,
   which prints every statistic BESIDE its canonical.db band. Every figure sections 11.7/11.8 judged
   the canon by came from a scratch script and none was reproducible. One of those figures was also
   WRONG: "shapes recurring at more than one pitch level, still 0" was measured at the eight-note
   figure width, which straddles the cell seam and cannot match a sequenced cell whatever the line
   does. At cell width the same piece reads 7. The claim was a property of the window; the fixture
   check_a_sequence_is_invisible_at_the_figure_width pins the correction.

3. THE OPEN PROBLEM, written for handover: docs/Tier3_Design/canon_breathing_brief.md. Bob's verdict
   on the current output is "not fit to audition -- fix the material, not the machinery", and his
   root cause is that the drawn subject is unbroken figuration, so under a strict canon no voice can
   rest, hold or punctuate; every other complaint follows mechanically. The brief carries the corpus
   bands, the three pieces of arithmetic any solution is bound by (a constraint on the generator is
   a constraint on every image through the map; a strict pair cannot carry a time-varying accidental;
   at the octave the pair is one pitch-class set and cannot dodge any degree), and a table of TEN
   approaches tried and measured to fail, with their numbers, so none is re-proposed. It names the
   first job as measuring Bach's rest density and note-value distribution -- the band that would make
   Bob's complaint falsifiable does not exist yet.

NOT DONE, and not attempted: the harmonic plan itself, breathing, and SG session 4. The two findings
closed in the binned branch (#0348, #0350) went with it and remain open.

GATE: 14 canon_metrics fixtures pass; lawcheck clean on all three new files; validate.py OK (345
findings). No engine code changed, so no compose gate applies -- the tool was verified against
master's own canon_third_accompanied C/1000 output and reports four bass numbers out of band on it.
