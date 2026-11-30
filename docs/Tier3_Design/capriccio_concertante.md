# Capriccio concertante for two harpsichords

**Status:** The contrapuntal exhibition is ready for audition in E♭ major, 12/8. The compact preset is F major in 6/8.

A single-movement contrapuntal exhibition for two players. H1 starts alone with the subject in augmentation. H2 answers and sets the pulse. The two keyboards trade the lead as a descending-fifths journey gathers speed, briefly settles in minor, and reaches a stretto climax. The penultimate station brakes over the dominant. H2 recalls the augmented opening as the tonic returns.

The planner checks the required overlaps and each hand's compass and recovery. Rhythmic diminution and the thinning over the dominant carry the tempo effect at a shared performance tempo.

## Four hands

| Hand | Opening assignment | Later role |
| --- | --- | --- |
| H1 RH | Solo subject in augmentation at twice the reference note values | Trades subject entries with H2 and supplies counterpoint when H2 leads |
| H2 RH | Answer at reference speed, using the answer type the material supports | Takes the first countersubject (CS1) after the answer releases, then leads the tonic return |
| H1 LH | Second countersubject (CS2) enters in a gap once the answer is clear | Trades inner material and takes the bass during the minor-key handoff |
| H2 LH | Walking bass once the answer is recognizable | Takes the subject head at the minor arrival, temporarily handing bass duty to H1 LH |

Schedule the answer and CS1 sequentially on H2 RH. Seat H1's following thematic entry so CS1 has a subject or answer to accompany. Reserve a later four-part window where subject, CS1, CS2, and bass are all heard. At each handoff, the incoming lead relinquishes its previous job. A walking bass stays in the lowest sounding function and links planned bass anchors by step.

Each keyboard is a separate body with two explicit hand actuators. Keep part-to-hand bindings stable while thematic and bass roles move between parts. Check compass, reach, hand collisions and recovery within each keyboard. Price crossings between keyboards for audibility and use distinct playback positions so the exchanges are easy to hear.

## First case in E♭ major, 12/8

| Station | Harmonic job | Musical event |
| --- | --- | --- |
| E♭ | Establish I | Let H1 RH establish the augmented subject alone. Introduce the answer, CS2, and walking bass in stages. |
| A♭ | Visit IV | Set the circle in motion. Trade a fragment between keyboards while the bass connects the stations. |
| D7 → G minor | Use the D root in the circle as V7 of iii | Raise F to F♯ in D7 and resolve it to G. Thin the texture, bring the subject head into H2 LH, and let H1 LH support it. Give G minor a short phrase to register. |
| C minor | Continue through vi | Restore the forward pulse. Trade fragments and move from reference speed toward diminution. |
| F minor | Reach ii and the apex | Tighten the overlapping entries. Prefer a certified stretto in diminution if the whole four-part window supports it. Keep one hand on a clear bass pulse. |
| B♭ | Brake at the penultimate station, V | Stop the stretto, lengthen the note values, thin the texture, and let a dominant pedal hold the remaining tension. Ease the performance tempo if a shared tempo change has been verified. |
| E♭ | Resolve to I | H2 RH recalls the augmented head at the tonic return. H1 replies briefly. End with a clear authentic close and room for the final sound to decay. |

The roots are E♭, A♭, D, G, C, F, B♭, E♭. D7 connects the circle to the brief G minor excursion. Give the harmonic stations unequal lengths and keep intermediate closes light enough to sustain momentum.

Count four dotted-quarter beats per bar. Build the acceleration with shorter values, more active hands, and closer entry spacing. Three eighths per beat can give way to selected runs of six sixteenths per beat. Keep some space around subject attacks at the peak. A temporary reduction in density marks the minor excursion. The B♭ brake should be audible from the longer values and thinner texture alone. Any additional tempo changes belong to a single plan followed by the score and the performance, with the score video synchronized to the performance.

## Reusable data and planning

| Rule owner | Declares |
| --- | --- |
| Genre | Single-movement imitative exhibition, required handoffs, descending-fifths route, short minor excursion, peak before the dominant, and an augmented recall led by the answering player |
| Formation and consort | Two keyboard bodies, four hand assignments, compass, reach, and playback seating |
| Key and metre preset | Tonic and mode, beat grouping, subdivisions, compatible attack positions, and cadence placements |
| Harmonic and pacing policies | Eligible minor destinations and their connectors, station-length ranges, bass anchors, and stage targets for density, register and entry spacing |
| Subject and device facts | Reference rhythm, answer, CS1, CS2, permitted transformations, and compatibility facts for the proposed overlaps |
| Resolved plan | Station locations, cadences, entries with lead and treatment, handoffs, bass anchors, rhythmic and register targets, and tempo marks when supported |

Express the key journey in relative functions. The first case follows I → IV → applied V of iii → iii → vi → ii → V → I. Derive the connector and its resolution from the local destination. Another eligible tonic or metre must recompute its pitches, phrase lengths, rhythmic cells, and entry spacing from the same policies. The seed can choose original subject material, lengths, figuration, and register within those policies. Keep the E♭ route and 12/8 settings in the first preset. All pitches and rhythms are derived from the selected material and the rules.

The Duetto is a precedent for exhibiting certified devices. Its pairwise certificates can screen candidates. Before accepting this plan, check the actual simultaneous parts for the augmented opening overlap, the later subject with both countersubjects, and the stretto at speed. Include bass-anchor continuity, each hand's playable register and travel, and the available rhythmic grid. A successful two-line certification alone gives no assurance about the complete window.

Follow the shared plan–execute contract. The planner selects and seats the events and the plausibility check verifies the required windows before execution. The executor realizes that plan left to right. If a planned seat cannot carry a required event, choose a feasible alternative at planning time. A missing required event in the finished score is a fidelity defect.

## Acceptance

- Trace and score agree on the H1 RH solo augmentation, normal-speed answer, both countersubjects, and walking-bass entrance. Every hand has a playable assignment.
- The applied D7 resolves into G minor. The excursion has an audible change of leader and rejoins the circle.
- At least one stretto can be heard at the peak. Trace records the realized parts, transforms and delays. The listener can still follow the pulse and distinguish the two keyboards.
- The peak precedes the B♭ brake. H2 RH brings back the augmented head at the final E♭ arrival, and the cadence releases the remaining tension.
- The finished score passes the error gate. A second eligible key and metre exercise the same design with different resolved material.

## Compose and inspect

```powershell
.venv\Scripts\python.exe tools\compose.py --genre capriccio_concertante --seed 1000
.venv\Scripts\python.exe tools\compose.py --genre capriccio_concertante --variant compact --seed 1001
```

The `thematic_itinerary` form places transformed subject and countersubject lines on fixed hands. It resolves the Roman-numeral route, lays a beat-relative schedule, and seats each required window before emission. The walking line connects to the next resolved bass anchor. The score and MIDI use the same four parts, and both hands of each harpsichord share its playback position.

The first auditions established the form.

| Preset and seed | Applied dominant and minor handoff | Diminished stretto | Pedal brake and recall | Checker |
| --- | --- | --- | --- | --- |
| E♭, 12/8, 1000 | D7 in bar 7, G minor in bar 8 | Bar 12, one felt beat apart | B♭ in bar 14, E♭ recall in bar 15 | 0 errors, 9 warnings |
| F, 6/8, 1001 | E7 in bar 13, A minor in bar 14 | Bar 22, one felt beat apart | C from bar 27, F recall in bar 30 | 0 errors, 7 warnings |

The trace gives each sounding role, part, onset, duration multiplier and pitch sequence. The warning counts include parallel perfects and a cross-relation in the applied-dominant bass approach. The score and MIDI verify the placement and rhythm. Audibility and the pacing of the exchanges remain questions for listening.

## First showpiece audition

The revised E♭ take spans 60 bars at dotted quarter = 116. Each extended station has an internal chord progression. Both keyboards trade scale and broken-chord runs drawn from the selected subject and the local harmony. The free left hand crosses the beat with pickups and contrary runs, while the bass walks into each chord window.

D7 resolves into G minor in bars 16–17. Ten self-stretto waves start in bars 30–48, with the leading keyboard alternating and the F-minor station moving through its internal harmonies. The dominant pedal occupies bars 50–51. H2 recalls the augmented head in bar 52, followed by the coda and authentic close. The score passed with zero errors and 87 warnings, chiefly parallels and chromatic cross-relations.

## Pacing audition

The E♭ revision spans 72 bars at dotted quarter = 116. The exposition gives the subject and answer room and introduces two short eighth-note ornaments. The first semiquaver burst comes in bar 14, about 28 seconds in. Later runs last a beat apiece. Their spacing tightens from one burst per harmonic window towards the climax, and the independent left-hand runs enter during the C-minor build.

The D7 connector leads to six bars in G minor from bar 24, at about 0:48. H2 LH takes the head at three times its reference note values. The minor phrase proceeds through iv and V to i over slower bass motion, with space between the thematic entries. C minor resumes the build at 1:00. The F-minor stretto starts in bar 40 at 1:21.

The B♭ pedal begins in bar 55 at 1:52. Its echoes lengthen as the two keyboards trade them. The augmented tonic return and measured coda settle into a full bar of dominant and a full bar of tonic, allowing the final chord to decay. The slowing comes from the written values, sparser entries and the slower bass motion. The score passed with zero errors and 38 warnings.

## Contrapuntal exhibition

The reference scan retained 32 one-bar three-line complexes with examples of the octave, tenth and twelfth exchanges and both strettos. It ranked `prize_C_1522_336` first. Its reference audition passed seven device classes, and the proposed score admitted its subject, CS1 and CS2 on the fixed hands. One common-time reference bar occupies four felt beats in the new score. The planner screens each time scale against the shared notation grid and seats the simultaneous lines before emission.

The 72-bar E♭ score states the subject in augmentation, answers at the fifth, and combines subject, CS1 and CS2 with the bass. It sounds all six orderings of the three thematic lines. The octave, tenth and twelfth exchanges begin in bars 12, 13 and 15. The G-minor excursion begins in bar 24, with the subject in contrary motion in bar 25. The diminished mirror and direct strettos begin in bars 40 and 42. The B♭ pedal begins in bar 55 and the augmented return follows in bar 60. The upper writing uses the subject, countersubjects and their transformations. The bass walks between harmonic anchors. The score passed with zero errors and 23 warnings.

Project references — [genre axes](../Tier1_Normative/axes.md), [hand binding](consort_hand_binding.md), [Duetto exhibition](duetto_genre.md), [subject legality](counterpoint_solver_legal_set.md), [planner authority](planner_authority.md), and [plan–execute contract](plan_execute.md).
