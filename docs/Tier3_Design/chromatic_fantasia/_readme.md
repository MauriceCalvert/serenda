# Chromatic fantasia

## Authored pilot

The first piece is a 36-bar authored harpsichord pilot. It develops one opening call through a short recitative, a remote-key episode and a return. The [toccata corpus study](../toccata/study_2026-10-08/R3_916_903_904_906.md#bwv-903--chromatic-fantasia-and-fugue-in-d-minor) records the figurative runs, arpeggiations and recitative of BWV 903. The preferred fantasia is a single stream in the canonical database. The pilot uses those changes of texture with its own notes and harmonic route.

Bars 1–8 establish the opening arpeggio and land on B♭. Bars 9–14 slow into a punctuated recitative. Over G, the upper notes D♭–F♭–G–B♭ suggest the leading-tone seventh of A♭ minor. Bar 15 hears the same pitches as C♯–E–G–B♭ above A, the dominant bass of D minor. Bar 16 confirms that tonic. In bars 17–24 the figuration returns, and B♭ serves first as VI of D minor and then as a local tonic, prepared by F7. Bars 25–32 turn its major triad toward E♭ minor and enlarge the opening figure. The highest note arrives in bar 32. Bars 33–36 broaden into the close.

The home key deliberately carries six flats. The semitone turn to D minor lets the same diminished sonority acquire new spellings and functions. The tempo changes give the 36-bar score a measured duration of 1:51 before the reverb tail. The render uses the existing English harpsichord at A=415 in Werckmeister III. The pilot treats chromatic spelling as part of the harmonic plan, which a sectional generator would need to carry into the score.

The original 36-bar audition had 490 notes and 121.023 seconds of notated time. Reported zero checker errors and 30 warnings. Bob passed the score and flagged the repeated bass tread in bars 25–32. The renderer takes only the first MIDI tempo, so the audition render resamples the score MIDI events to a fixed 60 BPM clock at 9,600 ticks per quarter, using the five original tempo segments to place the attacks and releases in elapsed time. The delivered audio preserves the sectional pacing and uses Werckmeister III at A=415.

The operator heard the recitative as too slow. Bars 9–16 now move at quarter = 76 (from 59), and bars 17–24 at 79 (from 70). All 490 note records are byte-identical to the first audition. The checker again reported zero errors and 30 warnings. The performance MIDI preserves all five tempo segments, and the new render lasts 1:54 including the room tail.

The operator asked for a stronger chordal left hand. Dyads and triads now articulate the harmony across all 36 bars, with single-note continuations under faster right-hand gestures. The 52 chords share onsets and durations, fit in an octave, and preserve both the right-hand line and the original bass pitches and durations. The checker returned zero errors and 30 warnings. Blind review passed, with the repeated right-hand flourishes in bars 25–32 and the B-flat over A in bar 15 as flaws. The approved tempo map is unchanged. The English harpsichord render lasts 1:54.

## Generative form

The `chromatic_fantasia` preset selects `sectional_itinerary` and names `data/grammars/chromatic_routes.yaml`. The grammar gives each route its own sequence of gestures, local keys, and alternative root plans. Sweep, recitative, reply, and cascade differ in rhythm, register, pitch vocabulary and chordal support. The seed chooses the route and root plans independently of the cadence draw. A separate content draw selects gestures and directions inside the sections. The model draws no subject and reads no source score at compose time.

At each key change the last outgoing bar states the fully diminished seventh in a second spelling. The receiving bar retains all four pitch classes above the new dominant bass, then the next bar confirms its tonic. The plan owns both chords and their pitch warrants. Each hand's pitches are confined to its compass, and the upper line stays at least a minor third above the highest lower note. The model uses the existing range-checked final cadence and chordal emitter.

The body runs on the brief's bar length in two-, three- or four-voice scorings. Inner parts take
tones from the accompaniment's original grips. Composer offers metres that have a drawable
closing cadence for the selected scoring and accepts custom metres through the same check.

The two E-flat minor confirmation seeds illustrate the scope of the draw. Seed 1002 has five sections and 35 bars, opens with a sweep, and travels through D minor. Seed 1004 has six sections and 38 bars, opens with recitative, and travels through A minor. Their scores had zero errors, with eight and three warnings respectively. A third grammar route opens with chordal replies and visits two distinct remote keys before the return.

The operator found both instances too slow and their very low bass notes clumsy. The preset now runs at quarter = 100. Each left-hand chord takes its lowest available root inside the actuator planning range rather than pulling its centre toward the sounding floor. Ebm/1002 and Ebm/1004 both move their lowest left-hand pitch from MIDI 35 to 41, and both report zero checker errors. Bob spot-checked 1002 and passed it, with repeated treble gestures near the crest still a flaw. Both were rendered on the existing English harpsichord.

### Phrase direction

Listening to seed 1004 exposed a discontinuity below the section plan. The sweep chose a new figure and a new seat at each bar, and the A-minor reply approached its dominant more than once before the piece had gathered momentum. The executor now seats each figure against the previous treble attack as well as a planned rise and descent. The final approach to the home-key hinge marks the register crest. The cascade starts in eighth notes and tightens into sixteenths. The interrupted route cuts the extra local close in the A-minor reply and replaces the home-key replies with a continuous sweep into the cadence.

The left hand now answers written treble rests in the recitative and reply and uses offbeat passing attacks through the sweep and cascade. Longer chords mark entries and landings. Ebm/1004 on clavichord moved from two to ten barwise attack patterns in the body. The confirming compose had zero errors and three warnings. The audition keeps the previous instrument setup, connected articulation and tempo.

Publication 021 recorded the approved E-flat minor clavichord seed 1004 at 100 BPM with moderate ornaments. That bundle has since been withdrawn from the collection: No. 021 is now a prelude, and the collection's chromatic fantasia is No. 005 (`publish/005_Chromatic Fantasia_C#_Minor_Harpsichord/`). To reproduce its performance, use style connected at publish intensity 0.4. For that run set the staccato entry in data/humanisation/mix/clavichord.yaml to fill 0.87 and velocity_boost 2, and set balance.duck.articulation.staccato.fill in data/consorts/clavichord.yaml to 0.87. Those mix overrides were scoped to the publication run. The note and performance MIDI match the audition byte for byte, and the decoded 24-bit FLAC samples match exactly.
