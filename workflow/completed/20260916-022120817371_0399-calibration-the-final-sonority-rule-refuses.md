## 2026-09-16 (02:21) — #0399 calibration: the final-sonority rule refuses 7.3% of Bach -- but half the slice was excluded by the very thing it measures

Ran #0399's corpus calibration with predictions written first. The rule is not
over-strict for Bach on what was measurable -- but what was measurable is a biased
subset, and that is the real result.

THE RULE. #0399 proposes a final_sonority fault: every upper pitch a unison/octave,
a fifth or a third above the bass; a fourth, sixth, second, seventh or tritone
refused. Its fix sketch says to run it over real Bach first.

SETUP. 318 canonical movements at most 2 actuators. Excluded and counted: 33
unbarred, 2 multi-metre, 159 double-stopped. 124 measured, 96 judged.

RESULT. The rule would refuse 7 of 96 judged movements, 7.3% -- inside P1's 0-10%
band, so P1 held and the "must bend" clause was not triggered. The seven: BWV 1075/1
and 1080/22 canons, BWV 814/1 allemande, BWV 815/4 gavotte, BWV 815/5 air, BWV 825/4
sarabande, BWV 897/1 prelude.

P3 held by a wide margin: 22.6% of movements end with ONE pitch sounding, against a
predicted 5%. A rule that demanded an interval would refuse a fifth of Bach outright,
so it must admit the single-pitch ending explicitly.

P4 FAILED. Major and minor thirds tie at 2 each; the predicted major-third dominance
is wrong. There are only FOUR thirds in 96 movements, which is itself the striking
number.

AND THE CAVEAT THAT MATTERS MORE THAN THE HEADLINE. 159 of 285 barrable movements --
over half -- were refused because an actuator sounds two notes at once. That refusal
is CORRELATED WITH THE MEASUREMENT: a final chord is exactly where a keyboard hand
plays a double-stop, so the excluded movements are disproportionately the full-triad
endings the rule exists to bless. What survived is the thin-textured tail, which is
why unison/octave is 87.5% of all upper pitches and why only four thirds appear at
all. The 7.3% is a rate over a biased subset, not over Bach's finals. Separately, 42
of 124 measured movements carry an uncollapsed ornament run.

So P1 holding is not a green light, and I have recorded it as such rather than as a
pass. Before the rule is coded the double-stop exclusion has to be addressed, and the
sketch's own answer does not work: theory.voice_line's _chord_head takes the LOWEST
member of a chord, which on a FINAL sonority discards exactly the upper members that
make the ending complete. The options are to read the final sonority from all
sounding pitches rather than per-voice lines, or to measure finals directly from the
corpus instead of through the engine's note domain. That decision belongs before the
operator's tier ruling, not after it.

Also worth noting for anyone writing a measurement from a worktree:
selection.default_corpus() resolves the repo root three levels up from its own file,
which inside a worktree points at that worktree's absent corpus/. The corpus is
main-checkout only, so a worktree script must name the main checkout or set
SERENDA_CORPUS.
