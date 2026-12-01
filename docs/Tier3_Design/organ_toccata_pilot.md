# Organ toccata pilot

Follow the standalone organ route here. The figures and handoffs connect the two manuals and pedal. The corpus studies record the evidence behind those choices.

The standalone organ toccata follows three processes identified in the corpus study of BWV 565
([R5, organ toccatas](toccata/study_2026-10-08/R5_organ_538_540_565.md)). It draws a subject from the
committed one-bar, three-line DCP frame. The first manual states its head, then plays an octave
echo, an inversion and a fragment. The pedal answers alone before the upper manual develops
the contour over changing rhythms. A head fragment takes the foreground on the second manual
in the chordal phrase. The pedal releases before this solo answer. An outer-voice cadence closes the piece.

The seed sets the section lengths, and the harmonic phrase planner draws a route in the home key. The rhythm of the running bars is drawn from the same seed. The composer reads no source score. The same subject pin can be supplied to a separate four-voice fugue in the library frame.

One organist plays up to four lines. The right hand carries the lead, the left holds the two inner
chord tones on its manual, and the feet carry one pedal line. The replies are close-set triads;
only the chordal phrase uses all four lines. Engraving uses the existing grand-staff layout.

The CLI entry point is `--genre toccata`. The first audition is D minor, seed 1000.

The default opening is the call. Select `--variant sweep` for a continuous opening. The seed sets its register targets. The manual starts with the library head in its original rhythm, then passes through
rises and descents before a broad tonic landing.
The turn-runs follow the process in the [BWV 564 study](toccata/study_2026-10-08/R6_organ_564_566.md).
The pedal and chordal phases use the shared planner.

Select `--variant pedal_entrance` for eight solo pedal attacks after the manual call. The feet
state the subject fragment in eighth notes and run back to the tonic. The manuals reply with a
four-part chord and resume the run. The pedal stays out of the later lower-manual solo.

Select `--variant chord_flourish` for manual chords alternating with the subject-derived run.
The seed places an uninterrupted flourish in an interior opening bar and chooses
how long each chord holds. A chord launches the opening and another crowns its last bar.
The seed also chooses the handoff. With a pedal takeover, the interior flourish remains on one
manual, the exposed pedal takes the next bar, and the manuals reply with a full chord. With a
manual-led handoff, the interior flourish becomes an imitative exchange. The dominant at the
end of the opening carries into a second manual exchange, and the pedal enters on the following
tonic. The planner couples the choice of harmony to the choice of which part leads.

Select `--variant running_imitation` for a running exchange between the manuals. The seed selects
a quarter-bar or half-bar answer delay, with room reserved for the complete subject head. The
manuals answer at the octave and overlap on a brief diatonic third. The feet enter after the seeded opening span.

## Opening arrival contract

`data/grammars/organ_opening_handoffs.yaml` connects a continuation to its arrival and the
body's first events. An arrival can reserve the final opening root. Each body event can reserve
its own root, names the part that leads at its onset, and lists the parts allowed to accompany
it. Opening voices release by the boundary unless the arrival declares a prepared upper note. The planner fixes the declared harmony before
drawing the intervening roots. The event planner consumes the same contract and checks the parts
each operation emits.

The initial operations are a pedal fragment and run, an octave exchange, and a chordal reply.
The default row leaves the ordinary body planning in place. More elaborate carry, support and
resolution rules can extend the contract when their musical operations are implemented.

Select `--variant prepared_suspension` to prepare a 4–3 suspension into the dominant. The last
opening chord prepares the upper note for a beat. That note sounds without a second attack
over the pedal and inner voices on the dominant downbeat, then resolves down. The opening
and the entry share one score owner so the tie can cross their internal harmonic boundary.
The lower parts release before the new harmony.

Select `--variant pedal_ostinato` to repeat a tonic-octave pedal figure beneath two changing
manual harmonies. The bass borrows its initial attack lengths from the subject head, within
the pedal's playable rhythm. The arrival rule schedules the same operation over I and VI, where
the manual chord can remain consonant against the tonic pedal. A four-part reply ends the ostinato.

Select `--variant contrary_expansion` to place the contrary-motion operation at the handoff.
One manual climbs the local triad while the other descends, using a pulse derived from the
subject head. The planner checks each dyad and both compasses, then gives the widening lines
a four-part answer with pedal.

Select `--variant echo_dialogue` to pass the head from upper to lower manual at
the handoff. The first statement releases by the middle of the bar, where the
echo begins. The next bar brings in the pedal with a chordal reply.

Select `--variant manual_sequence` to give the upper manual a subject-derived
running model on the tonic and transpose it by one scale step in the next bar.
The seed chooses ascent or descent. The harmony planner reserves both roots and
the subsequent dominant, where the full chordal reply brings in the pedal.

Select `--variant pedal_solo` to start with the feet alone. The pedal states
the subject fragment with a broad first attack, then develops it through
seeded eighth-note turns within the pedal compass. Where the run has room,
a quarter note lets the pedal linger at the turn before changing direction. The last bar settles on the tonic, and both manuals
enter with the four-part chordal reply on the following downbeat.

Select `--variant tonic_pedal` to sustain one tonic under the first two bars
of subject-shaped manual arpeggiation. Each run crosses into another octave,
and the second adds a group of sixteenths while the feet hold. The pedal releases at the start of bar 3.
The manual continues alone until the full chordal reply.

Select `--variant rhetorical_pause` for a full tonic chord, followed by silence
for the rest of the first bar. The seed chooses a quarter- or half-note chord.
The upper manual starts the subject head on the next downbeat and develops it
as a continuous sweep.

Select `--variant repeated_note` to reiterate the first pitch of the subject
three times in the first beat. The order of the short and long attacks follows
the direction of the subject's first interval. The subject enters on beat 2
and leads into the seeded manual sweep.

Select `--variant trill_opening` to alternate the first pitch of the subject
with its upper neighbour across the first two beats. The trill settles on
the principal pitch on beat 3, then leaves beat 4 silent. The subject and
seeded manual sweep begin in bar 2. This gesture is present at every
ornamentation setting.

Select `--variant register_opposition` for the subject head high on the upper
manual in bar 1 and low on the second manual in bar 2. The upper manual returns
to its middle register in bar 3 to develop the head into a continuous sweep.

Select `--variant antiphonal_chords` to trade chordal attacks between the
manuals: upper triad, lower triad, and upper dyad. The direction of the
subject's first interval determines the articulation lengths. On the next
downbeat the pedal joins both manuals for the dominant reply.

Select `--variant chordal_proclamation` for a full tonic chord sustained
through bar 1. The upper manual takes over immediately on the next downbeat
with the subject head and the seeded sweep.

Select `--variant parallel_flourish` to state the subject and extend it into
a run in diatonic thirds across the two manuals. Both lines rest before the
four-part dominant reply brings in the pedal.

Select `--variant fragmented_gestures` for spaced calls and short answers
on alternating manuals. Each new bar seats the head on its harmonic root
and the seed sets how many attacks can answer. The pedal takes the head
alone at the handoff, then the manuals rejoin on a dominant chord.

Select `--variant cadential_feint` to give the manual call a full dominant reply
that turns to the sixth degree. The pedal returns to tonic a bar later with the
subject fragment, continuing the piece into its next phrase.

Select `--variant scale_chord_alternation` to frame a four-part dominant
chordal reply with two subject-derived solo runs on the tonic. The handoff
reuses the running model and chordal reply through the YAML event schedule.

Select `--variant chromatic_descent` for an exposed opening line from the
tonic octave down to the fifth, by semitone. The operation derives the endpoints
from the opening chord and chooses a legal pulse within the harmonic slot.
It holds the fifth through the end of bar 1. The subject-derived sweep begins
on the next downbeat.

Select `--variant recitative_declamation` to set subject utterances against
full chordal punctuation. The gesture moves between the ends of the bar
and alternates the head with its inversion. The seed draws chord lengths
and leaves one interior bar for the manual alone. The pedal takes the
subject fragment at the handoff.

Select `--variant abrupt_contrapuntal_entry` to put closely staggered entries
on the two manuals at the start. The first interval of the subject and its
two attack lengths determine the entry spacing. The voices overlap briefly,
with a slower pedal counterline under the first attacks of the answer. The
second manual carries into a run, then leads the second bar with the complete
head. The upper manual answers, again with a pedal counterline. The texture opens out into the manual
calls and the pedal enters alone at the handoff.

Select `--variant harmonic_crescendo` to move from a held opening tonic
to successive changes of harmony. A solo tonic run gains the second manual
on the subdominant, then the inner part and pedal enter on the dominant.
The full reply anticipates the following harmony at mid-bar. The harmonic
grid and all four parts change together. The build comes from harmony and texture.

Select `--variant arpeggiated_opening` for subject-shaped broken chords on the
manual alone. The arpeggios follow the planned harmony and widen through two
octaves before the pedal answers alone at the handoff.

Select `--variant dissonant_attack` to strike an accented fourth over the
opening tonic bass. The upper note resolves to the chord third while the
lower parts hold. A second appoggiatura follows the next planned harmony
in bar 2 and opens into a subject-shaped broken-chord answer. The solo
sweep begins in bar 3.

## Passing the lead in the body

After the opening and its entry, the seed draws a lead phrase from `lead_phrases` in
`data/grammars/organ_opening_handoffs.yaml`. The lower manual or pedal sequences the subject
across two harmonies while the other voices rest. The upper manual takes over for two bars.
The former leader sustains the harmony as the upper manual develops the subject. The running
operations fill each bar with the subject contour over two registers. The relay reuses the
opening imitation, with the answer entering before the first voice releases.

The relative-key area begins with imitation between the manuals. The subdominant area sets
moving pedal eighths against sustained manual tones, then passes the rapid figures upstairs.
The return home gathers the parts into the chordal reply and the existing close. The grouping
draws on the body of BWV 538
([R5](toccata/study_2026-10-08/R5_organ_538_540_565.md)).


### Shared sequence and runner

The pedal episode draws a diatonic step from the mined organ-trio sequence histogram.
The shared sequence planner transposes the harmonic model at that step and the same
subject-derived pedal figure follows each transposition. The organ uses one harmonic
slot per bar. The woven caller keeps its half-bar grid.

The upper manual answers in a continuous supported run. The common runner chooses
chord-tone heads and connects them by step across the planned strikes. It takes its
register limits from the assigned lead and keeps the lower manual and pedal sounding
underneath. At a change of key a new runner span starts from the preceding lead pitch.
The capriccio calls the same runner with its existing hand-reach model.

See [sequence design](../Tier4_Specs/fingerprints_w6_episodes.md) and [runner design](toccata.md#6f-s6e-under-his-2026-10-07-rulings-costs-not-vetoes).


### Extended body

The form keeps the approved opening and early development before opening out into four
additional episode groups. Each group draws one of its authored routes on the seed. The
routes choose the shape and carrier of the new idea, the direction of its transposition,
the placement of the chordal broadening, and how the return gathers speed. The opening
subject and first countersubject come from the same committed DCP row. The second idea
uses the countersubject contour and rhythm in the available relay window.

The development uses the shared sequence planner and supported runner. Each excursion now
gives the manuals the complete subject and keeps the complete CS1 on the pedal. Both lines
are augmented together to fit the pedal pace. Each excursion gives the pair three full
statements. The middle statement moves to a seeded related key, then the final statement
returns. Each statement is set over its local tonic, preserving the source harmonic frame.
The final statement of the second excursion adds the complete CS2 once. The planner applies the existing counterpoint certificate to octave placements
within the organ's actual compasses. The two manual lines exchange keyboards on a shared
attack without changing a note's pitch or duration. The seed chooses which manual starts
and breaks equally ranked seating ties. The broadening
uses held harmony and longer thematic values within the existing metre and tempo.


### Prize work

The opt-in `prize_work` variant opens with a continuous manual sweep. The body states the
full subject with CS1 and later adds CS2. The certified answer, voice exchanges and strettos
are placed within the body at the points authored in `data/grammars/organ_prize_toccata.yaml`.
The exchanges reuse the certifier's derived notes, with a restatement in a seeded related
key. The strettos get three statements with a related-key middle and return. They keep the
certified delay and CS1 continuation, with the pedal resting during the overlap.

The closing route gathers momentum through changing roots, then holds a single dominant
pedal while the shared runner changes note values. Chordal replies broaden the texture
before the shared cadence engine draws a four-voice Bach final.
