# Organ passacaglia pilot

## What the toccata and fugue established

The [October toccata study](../toccata/study_2026-10-08/_readme.md) compared keyboard and organ repertory before committing to section grammars. The keyboard campaign also recorded where transplanted counterpoint and local search failed. The [November organ pilot](../organ_toccata_pilot.md) began with a playable standalone piece. It then made the formal plan, harmony, subject transformations, and handoffs explicit. The fugue could take the same frozen subject into its own form. The [subject library](../../../data/counterpoint/subjects/_readme.md) is the source for fugue subjects. Operator ruling, 2026-11-21: subject selection scans the prizes only.

A chord-root cycle gives neither the identity of the pedal melody nor the phrase continuity of the upper parts. An independently selected texture at every repeat would also leave the succession of variations uncomposed. The passacaglia needs an invariant sounding line and a plan for how the manuals develop and hand off one idea above it.

## Corpus measurement

The preferred canonical BWV 582 record is a single 3/4 movement at 480 ticks per quarter, with six actuators. The first pedal attack is at tick 960, and the first manual attacks are at tick 12720. Actuators 4 and 5 have identical opening pitches and onsets, and actuator 6 doubles them at the octave. This measurement follows actuator 4 alone through the first eight bars. Its 14 opening attacks all recur at the same pitch and relative onset in each of the next four 11,520-tick cycles. Later windows lose some or all of those exact matches. Thus the early statement and immediate returns support a fixed ground for the initial design, while the complete corpus movement gives no reason to demand that the literal pedal line persist throughout a fugue.

BWV 582 is the sole preferred BWV work catalogued as a passacaglia in this database. Its single encoded movement fuses the passacaglia and the fugue, so the catalogue leaves that movement's genre blank ([movement genre review](../grammar_audit/movement_genre_coverage.md)). Its eight-bar pattern and triple metre are observations from one source. The four-bar descending ground in this pilot is an authored choice. The historical preset used those same four degrees before the genre roster was culled, as recorded in [finding 0249](../../../workflow/findings/archive/0249-passacaglia-ground-degrees-test-red-on-master.md).

## Score and prediction

The standalone pilot uses seven four-bar statements in 3/4 and a one-bar tonic close. An exposed pedal gives D–C–B♭–A, each lasting three beats. The first manual enters in bar 5, broadening into an eighth-note line in bar 9. The second manual takes over the motion in bar 13; the first retakes it an octave higher in bar 17. Bars 21–24 bring the animated line down into the closing statement. Bars 25–29 reduce the motion to sustained counterpoint and a single dominant–tonic close. The predicted MIDI contains seven identical pedal cycles and one additional tonic, with the first manual entry at bar 5 and the second at bar 9.

The score is an authored pilot. There is no subject draw. A fugue would be a separate form and would need its own thematic study and prize-only selection.

## Generative form

The `passacaglia` preset selects `ground_variation`. The planner freezes the natural-minor descent in the foundation's compass and draws seven to nine complete cycles. The first statement is exposed and articulated with two beats of sound and one beat of rest per bar. From bar 5, the checker certifies the full-length cycles. The first manual enters in cycle 2, the second joins in cycle 3 and takes over in cycle 4. Faster rhythms and wider spacing follow, then the motion thins across the last cycle before the common terminal cadence. The default affect is Klage, in 3/4. The Andante pace is quarter = 65 after the operator's second audition. The organ balance follows the first audition. After Manual II's full-cycle answer, Manual I carries the remaining active cycles as four-bar phrases. The broadest rise comes in the penultimate cycle. Manual II comes in after the downbeat through the build, and the fixed render balance seats it 4 dB below Manual I and the pedal 3 dB below. The seed draws the cycle count, rhythmic profile and contour direction. There is no subject draw or corpus read at compose time. The planner seats both upper gestures together within their assigned actuators' compasses. It keeps each gesture's chord members and rhythm and prefers distinct register layers and the intended contour. The frozen bass stays in its chosen octave.

The checker receives the exact planned motif and compares every event in its window with the realised score. Optional ornaments cannot modify the ground. The reservation leaves other voices and the exterior of its own voice under the full repetition rule. Predicted D minor ground: MIDI 50, 48, 46, 45 in dotted halves. Predicted C minor ground: MIDI 48, 46, 44, 43 with the same rhythm.

## Authored pilot verification

LilyPond 2.24.4 produced a one-page score and three note-bearing MIDI tracks. The MIDI matched the predicted pitch, onset and duration of all 28 pedal events and the closing tonic. Both manual entry bars and the monophony of each staff also matched.

The first check reported one error and 32 warnings. After rewriting the manual lines, the check reported one error and 21 warnings. The hard fault moved from bar 15 to bar 14. At the latter downbeat, the lower manual strikes G under the upper manual's C, creating an unprepared fourth between the two manuals under the checker. The locked C pedal and both manual lines need to enter the planning step as a single three-part sonority. A future pass should assign each bar's downbeat roles and the approach and departure of both manual lines together, then use the free subdivisions for figuration. The pedal repetition report is expected from the deliberate fixed ground. The score remains a draft at the workflow stop after the failed retry.

Bar 14 now places E above G and the C pedal. The checker reports 18 warnings and one hard fault, D019 literal_repeat on the seven intact pedal cycles. The operator authorized this render for audition with the ground intact. LilyPond generated MIDI and the score. REAPER rendered three organ parts in the Lady Chapel room.

## Generated score verification

The ground variation Form plans 7–9 complete four-bar pedal cycles in 3/4 and generates independent manual settings above them. The composed-score checker exempts that part and window from its literal-repeat check only after every attack, pitch and duration matches the formal plan. Dm/1000 (38 bars) and Cm/1001 (34 bars) have zero errors and 17 and 15 warnings, respectively. The MIDI confirms nine and eight exact cycles. Focused checker tests passed (84). Bob passed Dm/1000 and heard the one-bar exchange in bars 17–28 as a flaw. The exchange owner is selected by bar parity in the variation planner, so the ground supplies more direction than the alternating leads. The render uses the unhumanised score MIDI at A=415 in Werckmeister III.
