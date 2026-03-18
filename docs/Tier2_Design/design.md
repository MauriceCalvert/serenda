# Design: A System for Beautiful Baroque Imitative Music

*This document contains musical and architectural thinking only.
No code, no function names, no class names, no signatures.
A reader with no programming knowledge should be able to follow it.*

---

## 1. The Goal

To produce music that a skilled musician would say could well be by Bach.
Not a statistical imitation of Bach's note frequencies. Not the absence
of rule violations. Music with shape, direction, inevitability, and
character — music that sounds composed, not generated.

The scope is all imitative baroque genres: invention, fugue, ricercar,
canzona, fantasia, bicinium, and the imitative sections of toccatas.
Galant music is not in scope but must not be architecturally prohibited.

---

## 2. Why Imitative Music Is a Tractable Problem

Baroque imitative music is highly constrained by its own nature. A Bach
invention is not a free composition. It is the systematic working-out
of a single melodic idea — the subject — through a fixed set of
structural operations: statement, answer, episode, development, return.

This tractability is the opportunity. Because so much is determined by
the subject and the formal plan, a system that gets those two things
right has very little remaining work to do. The surface follows from
the structure. The structure follows from the subject.

The failure mode is to treat this as a freedom rather than a constraint
— to fill the underdetermined surface with search-generated notes. That
produces music that is technically legal but structurally incoherent.
The new system never generates freely where the structure determines the
answer.

---

## 3. The Subject Pair

Everything in an imitative piece derives from the subject. The system
therefore begins with a subject pair: a subject melody and a
countersubject composed against it.

### 3.1 The Subject

A subject is a short melodic statement, typically one to four bars,
with a recognisable rhythmic and melodic identity. It must have:

- A clear head gesture (the opening figure, which will be recognised
  on every subsequent entry)
- A tail that can be fragmented (the episode material comes from here
  or from the countersubject tail)
- A harmonic implication (it implies a starting key and a cadential
  direction)
- A rhythmic character that is consistent with the intended genre and
  affect

Subjects are composed by the generator and selected by the composer.
The library stores selected subjects. Three subjects are currently
held for listening-test purposes; the generator produces more on demand.

### 3.2 The Countersubject

The countersubject is co-designed with the subject as part of a single
unit called the **pair**. A subject alone is half a design. Every quality
metric, every constraint, every design decision applies to the pair, not
to either voice in isolation. A subject that scores well on solo metrics
but produces a weak CS is a bad subject.

The CS is composed once against the subject and is fixed for the entire
piece. It is not regenerated per entry.

The CS is **derived from the subject by transformation**, not invented
independently. The listener should hear the connection. The preferred
derivation is inverted augmentation (contrary motion at half speed),
which guarantees both pitch independence (contrary motion) and rhythmic
independence (augmentation). See pair_design.md §5 for the full
transformation catalogue and safety ranking.

What makes a countersubject:

- **Transformation-based derivation**: the CS kopfmotiv is a recognisable
  transformation of the subject's kopfmotiv. This is the CS's brand —
  the listener must identify it on every recurrence.
- **Motivic liquidation**: the degree of closeness to the subject's
  material decreases through the CS's three zones (kopfmotiv,
  fortspinnung, kadenz). The kopfmotiv is the most strict; the kadenz
  may use conventional cadential formulae unrelated to the subject.
- **Rhythmic independence**: the two voices must not compete rhythmically.
  Complementarity (fraction of CS onsets falling between subject onsets)
  must be at least 0.3; 0.5 is preferred.
- **Contrary motion tendency**: where the subject rises, the CS tends to
  fall. This is the primary source of melodic independence.
- **Its own harmonic trajectory**: the CS outlines a harmonic path
  complementary to the subject's. The two trajectories together form a
  complete harmonic progression.
- **Its own melodic shape**: the CS must be a complete and interesting
  melody in its own right. Test: does it make musical sense heard alone?

The full treatment is in pair_design.md (design guide) and pair_rules.md
(consolidated rules: 23 hard, 16 soft, 16 preference).

### 3.3 Invertibility

The countersubject must be invertible against the subject: that is, it
must sound correct both when it is below the subject (orientation 1)
and when it is above the subject (orientation 2). This is formalised
using Taneyev's vertical shift index Jv (pair_design.md §6).

At Jv = -7 (invertible counterpoint at the octave), a fifth becomes a
fourth under inversion, which is dissonant above the bass. Therefore
fifths between the voices are forbidden on strong beats. The safe
intervals are: unison/octave, third, sixth.

Suspension compatibility is constrained by the Jv value. At Jv = -7,
only 7-6 and 2-3 suspensions survive inversion. The 4-3 suspension is
forbidden because its resolution moves to a more dissonant interval
under inversion.

When multiple Jv values are required simultaneously (e.g., octave and
tenth for a 3-voice fugue), the allowed intervals are the intersection
of all interval tables.

What is preserved across entries: the pitch at every strong beat,
transposed to the local key. These strong-beat pitches are the
invertibility skeleton — changing any of them may break the harmonic
logic in one orientation.

What may vary: passing tones and ornamental figures on weak beats.
These do not affect the invertibility guarantee and may be
embellished or simplified freely from entry to entry. This is what
gives Bach's countersubject a sense of freshness across a piece without
losing its identity.

What may be replaced: in certain development entries — particularly
stretto, augmentation, or three-or-more-voice passages — the
countersubject may not fit. In those entries it is replaced by free
invertible counterpoint that still satisfies the strong-beat
consonance requirement.

One further exception to CS skeleton invariance: if a CS strong-beat
pitch coincides with a tonal answer mutation point — a note altered
in the answer to preserve key sense — that CS pitch is adjusted by the
same interval as the subject mutation, to maintain the invertibility
consonance. This is the only case where the strong-beat skeleton
changes between entries; it is a mechanical consequence of the tonal
answer, not a musical decision.

Invertibility is supported at three distances: the octave (Jv = -7),
the tenth (Jv = -9), and the twelfth (Jv = -11). Which distance is used
for a given piece is determined when the subject pair is composed. For
compound Jv (multiple distances required simultaneously), the allowed
intervals are the intersection of all interval tables — the most
restrictive set governs.

### 3.4 The Answer

When the subject is stated in the tonic, the answering voice responds
in the dominant (a fifth higher). This transposition sometimes requires
a small adjustment where the subject touches the fifth degree, to
preserve the key sense. This is a tonal answer. A real answer transposes
literally with no adjustment. Tonal is the default; both are supported.
The choice is stored in the subject pair.

---

## 4. The Formal Plan

A formal plan is the complete structural description of a piece before
any notes are generated. It contains every musical decision. Nothing
is left to be decided at note-generation time.

The formal plan has five components: the key journey, the entry
sequence, the episode sequence, the cadence sequence, and the
dramaturgic arc.

### 4.1 The Key Journey

Baroque imitative music travels through a small set of closely related
keys. For a major-key piece: tonic (I), dominant (V), relative minor
(vi), and occasionally subdominant (IV). For a minor-key piece: tonic
(i), relative major (III), dominant (v), and occasionally the minor
dominant (v minor).

The key journey is a planned sequence of key areas with bar numbers
where each key is established. Keys are not drifted into — they are
arrived at by cadence. The cadence sequence (section 4.4) formalises
the arrivals.

The key journey is determined by the overall length and genre. An
invention visits two or three keys. A fugue visits three or four. A
ricercar may stay closer to the home key.

### 4.2 The Entry Sequence

An entry is a statement of the subject (or a thematic treatment of it)
in one or more voices. The entry sequence lists every entry in the
piece with: its bar number, the key it is in, which voice carries the
subject, and its treatment type.

Treatment types:

  Statement — subject in one voice, countersubject in another, both
    in their original forms (transposed to the local key). The plain,
    unadorned entry. Used in the exposition.

  Imitation — subject stated in one voice; the other voice follows
    at a fixed time offset, typically at the bar or half-bar, at the
    interval of a fifth or octave. The classic two-voice canon texture.

  Stretto — the imitating voice enters before the leading voice has
    finished the subject. Produces compression and intensification.
    Used in development or peroration.

  Inversion — subject stated upside down (all rising intervals
    become falling intervals and vice versa). The harmonic implications
    change character, often giving a more relaxed or wistful effect.

  Augmentation — subject stated with all durations doubled. Makes
    the subject sound monumental. Used in ricercar and in fugue
    perorations.

  Diminution — subject stated with all durations halved. Creates
    urgency. Used in development.

  Fragmentation — only the head of the subject is stated. The tail
    is abandoned. Suggests the material dissolving or being argued
    over. Used in development episodes.

  Head sequence — the head gesture is repeated sequentially at a
    fixed transposition interval, bar by bar. Creates strong forward
    motion. A variant of the sequential episode (see 4.3).

  Dialogue invert — the countersubject is stated with its rhythm
    inverted against the subject. Produces an intensified, mirror-image
    texture.

The entry sequence for a standard invention has the shape:
  Exposition (subject in upper voice, answer + CS in lower voice,
  then subject in lower voice, answer + CS in upper voice) →
  development entries with varied treatments in related keys →
  peroration (stretto or return to tonic, final cadence).

For a fugue with more voices, the exposition introduces one voice
per entry before the episodes begin.

### 4.3 The Episode Sequence

An episode is a passage between entries that moves the music from
one key to another using sequential repetition. Episodes are the
primary means of key change in imitative music.

A baroque episode has three fixed properties:
  Fragment — a 2-4 note figure taken from the subject head or the
    countersubject tail. Drawn from the shared cell catalogue built
    during pair generation (see subject_architecture.md §18). The
    catalogue contains every contiguous sub-sequence of 2+ notes from
    the subject, CS, answer, and all their transformations (inversion,
    augmentation, diminution, retrograde, retrograde-inversion),
    deduplicated by degree and duration pattern. The same fragment
    throughout the episode.
  Transposition interval — the number of diatonic steps the fragment
    moves each bar (or half-bar). Fixed for the episode.
  Imitation offset — the time interval at which the second voice
    imitates the first. Fixed for the episode.

These three properties are what make an episode feel inevitable rather
than aimless. After hearing the fragment twice, the listener predicts
the third arrival. The predictability is the pleasure.

The transposition interval is derived from the key distance that the
episode must cover, divided by the number of bars available. If the
result is zero, a stepwise transposition of ±1 is used. If the result
is ±4 or ±5, a circle-of-fifths transposition (-4 diatonic = descending
fifth sequence) is preferred, as it produces the strongest harmonic
motion.

### 4.4 The Cadence Sequence

Cadences are the structural arrivals that confirm keys. Every key
change is confirmed by a cadence. Cadences are fully specified in
the plan: bar number, key, type, and whether a suspension is used.

Cadence types:

  Perfect Authentic Cadence (PAC) — V to I, both voices arriving
    on the tonic. The strongest close. Used at major structural
    divisions and the final cadence.

  Half Cadence (HC) — arriving on V without resolving. Creates
    a pause and expectation. Used at phrase midpoints.

  Imperfect Authentic Cadence (IAC) — V to I, but the soprano
    does not arrive on the tonic degree. Weaker than PAC; used for
    intermediate closes.

  Deceptive Cadence (DC) — V resolving unexpectedly to vi. Used
    sparingly for expressive effect.

A cadence is two bars for a PAC (pre-dominant bar + dominant-to-tonic
bar) or one to two bars for a HC. The pre-dominant bar has one of:
IV, ii, or ii6. The soprano in the pre-dominant bar descends by step.
The soprano in the resolution bar arrives on the tonic (PAC) or the
dominant (HC).

A suspension at the dominant: the soprano (or a middle voice) holds
the fourth or seventh degree across the bar line, then resolves down
by step. Types: 4-3, 7-6, 9-8. The suspension is planned in the
cadence specification; the realisation executes it deterministically.

### 4.5 The Dramaturgic Arc


The arc describes the overall shape of the piece in terms of tension
and register. It specifies:
  - The climax bar: the point of maximum tension, typically around
    70-80% through the piece.
  - A tension curve: a value per bar from 0 (repose) to 1 (maximum
    tension). The curve rises through the development, peaks at the
    climax, then falls toward the final cadence.
  - Register targets: the overall upper and lower pitch boundaries
    for each voice across the piece, with an apex pitch at the climax.

The tension curve governs: how far from the tonic each key area is,
how tight stretto entries are, how many suspensions appear, and what
register each voice occupies in each section.

### 4.6 The Entry Treatment Sequence

The formal plan does not merely assign keys and voice assignments to
entries. It plans the treatment of each entry as a deliberate
rhetorical argument, in sequence.

Normative sequence for a two-voice invention:

  Exposition: all entries are statements — plain subject plus CS,
    direct rendering. No variation at this stage; the material is
    being introduced and must be recognisable.

  Development entries: treatments vary by position and register
    target. Entries at remote keys: fragmentation or inversion
    preferred (distance and instability). Entries moving toward
    the home key: head_sequence preferred (sequential forward
    motion). Entries approaching the climax: stretto or diminution
    (compression, urgency).

  Peroration: parallel_tenths or statement with broader register
    (full return, widened texture). Final entry: always statement
    in the home key.

The planner must produce a treatment for every entry, following this
progression. A development section where every entry is a plain
statement is a planning failure, not a rendering problem.

Deviation from the normative arc is permitted only when the
dramaturgic arc explicitly requires it — for example, an unusually
early climax may move stretto forward. Arbitrary deviations are
planning errors.

### 4.7 Idiomatic Bass Patterns in Free Passages

In free passages, pedal points, and linking bars, the bass voice
must follow idiomatic baroque patterns. Freely generated counterpoint
with no idiomatic grounding is never the correct choice.

Three patterns are defined:

  Phrase opening — tonic-dominant arpeggio: a leap from root to
    fifth or fifth to root establishes the harmony immediately
    and unambiguously. Idiomatic on keyboard bass and cello;
    the instrument model flags it as inappropriate on other
    instruments. Used at the start of a new key area.

  Chromatic approach to cadence: stepwise chromatic descent in
    the two bars before an authentic cadence. The bass descends
    by semitone toward the dominant. Produces harmonic
    intensification without harmonic ambiguity.

  Walking bass: passing tones fill the interval between structural
    bass pitches, one note per beat. Thirds are filled with one
    passing tone; fourths with two. Duration is monotone (uniform
    note lengths). Walking bass belongs in the middle zone of a
    phrase, not at openings or cadences.

The formal plan specifies which pattern applies in each free bass
passage. The realiser executes it without choosing. A free passage
with no assigned bass pattern is an incomplete plan, not a space
for the realiser to fill with generic search.

Motivic content in free passages: the upper voice in a free passage
draws from subject head or CS tail fragments in the shared cell
catalogue, not from independently generated counterpoint. In Bach,
every bar is derivable from the subject material. There are no bars of
generic counterpoint with no connection to the thematic material. Voice
exchange (Stimmtausch) — swapping material between voices — is also
available; cells in the catalogue are tagged with their original voice
and can be assigned to either voice.

---

## 5. The Two Layers

The system has two layers. The Specification layer makes every musical
decision and produces the complete formal plan. The Realisation layer
executes that plan, generating notes mechanically without making any
musical decisions.

### 5.1 The Specification Layer

The Specification layer contains all musical intelligence. It takes
as input: key, metre, tempo, affect, subject pair, voice count, and
genre. It produces as output: a complete formal plan.

The Specification layer works top-down:
  1. From affect and genre, determine overall length, tempo,
     and rhetorical structure (dispositio: exordium, narratio,
     confirmatio, peroratio).
  2. From overall length and genre conventions, plan the key journey.
  3. From the key journey, place cadences at the key arrival points.
  4. From the key journey and cadences, plan the entry sequence:
     which keys get entries, what treatments, what voice carries
     the subject.
  5. Between entries, plan episodes: derive fragment, transposition
     interval, and imitation offset from the key distance to be
     covered.
  6. From the dramaturgic arc, assign register targets to each entry
     and episode.
  7. From the arc's tension curve, decide which cadences carry
     suspensions and which entries use the plain countersubject versus
     an embellished surface.

Every decision is made here. When the Specification layer is finished,
the realisation has nothing to decide.

The LOC target for the Specification layer is 70-80% of the total
codebase. Pressure accumulating in the Realisation layer is a sign
that the Specification is incomplete.

### 5.2 The Realisation Layer

The Realisation layer receives the complete formal plan and produces
note streams — one per voice — that can be written to MIDI.

The Realisation layer works bottom-up, section by section, in the
order given by the formal plan. For each section it executes the
corresponding realisation procedure.

Entry realisation: transpose the subject degrees to the local key
and octave, transpose the countersubject degrees to the local key
and octave, verify consonance at all shared strong-beat onsets,
write the notes. No decisions. No search. Octave placement uses the
actual MIDI pitch of the previous note as context: the plan carries
scale degrees and direction hints (up/down/nearest) only; MIDI
octaves are resolved at render time, never pre-stored in the plan.

Episode realisation: take the specified fragment, repeat it at the
specified transposition interval, have the second voice enter at the
specified offset, fill weak beats with passing tones from the
diminution vocabulary, write the notes. No decisions. No search.
If a passing tone from the diminution vocabulary produces a parallel
fifth or octave with the other voice, it is replaced by the next
alternative in the vocabulary. This is a one-step substitution, not
a search: the vocabulary defines a fixed preference order, and the
first non-parallel alternative is taken. No musical decision is made;
the rule is mechanical.

Cadence realisation: select the pre-dominant harmony, direct the
soprano to the specified target pitch, insert the suspension if
specified (hold the preparation pitch, step down on resolution), write
the notes. No decisions. No search.

Free accompaniment realisation: for passages where one voice holds a
pedal and the other voice has no predetermined material (pedal points,
rare linking bars), the free voice is generated by constrained search
within the specified register and against the specified harmony. This
is the only passage where search is used, and it is bounded and brief.

The Realisation layer is deterministic given a complete formal plan.
The same plan produces the same notes every time. If a piece sounds
wrong, the error is in the Specification, not in the Realisation.

The LOC target for the Realisation layer is 20-30% of the total
codebase. A Realisation module growing large means it is making
decisions it should not be making.

---

## 6. Textural Continuity by Genre

The formal plan includes, for each bar, what every voice is doing.
There are no underdetermined bars. The continuity rules are enforced
by the Specification, not patched by the Realisation.

Invention (typically 2 voices): at any point, at least one voice
attacks every quaver. Dead air is immediately audible in a two-voice
texture. The only exception is at cadential arrivals.

Fugue (3-5 voices): individual voices may rest freely. A voice
re-entering after rest is a structural event, not a gap. The combined
texture must not go silent except at structural arrivals.

Ricercar: sustained notes are idiomatic. The slow subject and learned
style require breathing space. Forcing continuous quaver motion would
be a stylistic error.

Canzona: rhythmic punctuation — short rests, hocket between voices —
is characteristic of the genre. The dance-like character requires it.

Bicinium: rests are governed by the phrase structure. A rest ends a
phrase. Both voices silent simultaneously is forbidden except at the
final cadence. The rules follow Fux's species counterpoint conventions.

The key point: the Specification assigns a role to every voice in
every bar. There are no FREE bars in the plan. Where a voice has no
thematic material, its role is explicitly assigned as passing motion,
sustained harmonic support, or rest, depending on genre convention.

---

## 7. Harmonic Shape Within Phrases

A phrase is not a sequence of correct intervals. It has a harmonic
shape with three zones:

Opening (~30%): stable, consonant, establishing the local key.
  Harmonic rhythm is slow (one harmony per bar or more).
  The tonic is prolonged.

Middle (~40%): active, building tension.
  Harmonic rhythm accelerates.
  Passing harmonies and sequence harmonies appear.
  Dissonance density increases.

Cadential approach (~30%): directed, intensifying.
  Harmonic rhythm at its fastest (two harmonies per bar).
  Pre-dominant harmony arrived at by step in the soprano.
  Suspension prepared if specified.

The Specification assigns harmonies to every beat in the phrase. This
harmonic annotation is a description of the logic already built into the
subject pair — not a grid that the notes are fitted into. When the
subject pair is transposed to a new key, the vertical intervals between
subject and countersubject are preserved by construction; the harmonic
annotation is a consequence of the subject pair, not a constraint imposed
on it. What the Specification adjusts, when necessary, is octave
placement: if a particular octave produces a strong-beat clash with
another voice, the Specification selects a different octave. The notes
of the subject and countersubject are never altered to conform to an
externally imposed harmony. This is a Specification decision.

---

## 8. Register and Octave Placement

Every entry in the formal plan has register targets: the intended
octave range for each voice in that entry. The Specification derives
these from the dramaturgic arc.

The register arc for each voice across the piece:
  Opens in the middle of the voice's range (establishing, stable)
  Rises to an apex around the climax bar
  Descends toward the final cadence

When the subject is transposed to a new key, it may be placed in
different octaves. The Specification checks that the chosen octave
keeps the voice within its range and within the register target for
that section. If no valid octave placement exists, the Specification
must revise either the register target or the entry key.

For keyboard instruments, the two hands share no range: the right
hand and left hand have separate ranges that do not overlap by
convention (crossed hands are possible but unusual). The Specification
checks this.

For ensemble instruments, voices may cross. The Specification permits
crossing but tracks it, because excessive crossing produces muddy
ensemble balance.

---

## 9. Instruments

A voice is abstract: it is a melodic line with a register target and
a textural role. An instrument is concrete: it has a playable range,
a sounding range (which may differ from the written range for
transposing instruments), idiomatic constraints, and a monophonic or
polyphonic capability.

The mapping from voices to instruments is the scoring. The scoring
is specified per piece, not per genre. The same genre may be scored
for keyboard, for string duo, for wind trio, or for any other
combination.

The instrument model carries:
  Written range: the lowest and highest notatable pitch.
  Sounding range: the lowest and highest sounding pitch (equal to
    written range for non-transposing instruments).
  Transposition: the interval between written and sounding pitch
    (e.g. a Bb clarinet sounds a major second lower than written).
  Idiomatic constraints: intervals or passages that are technically
    possible but awkward or uncharacteristic for the instrument.
  Monophonic flag: whether the instrument can sustain more than
    one simultaneous pitch.

The Specification works entirely in concert pitch. Transposition to
written pitch for transposing instruments is applied at MIDI output
time. The musical logic never sees transposing instruments; it sees
only sounding pitches.

The first piece will be scored for keyboard (harpsichord or piano),
with two voices assigned to right hand and left hand respectively.
The system must not hard-code any keyboard assumption. Every range
check, every register target, every octave placement decision goes
through the instrument model.

Idiomatic bass patterns — continuo walking bass, root-fifth
arpeggiation — are derived from the harmonic annotation in the
formal plan. The Specification checks whether the assigned bass
instrument supports the idiom: walking bass is idiomatic on keyboard
and cello but not on a horn or a flute doubling the bass line.

---

## 10. Multiple Voices Beyond Two

The core engine handles any voice count from two upward. The formal
plan carries a voice count; the Specification and Realisation both
work with N voices, not with hardcoded soprano and bass.

For three-voice pieces: soprano, alto (or tenor), bass. The third
voice enters after the two-voice exposition and has its own entry
assignments in the entry sequence. During episodes it carries the
continuation of the sequential fragment in a third strand.

For four-voice pieces: soprano, alto, tenor, bass. The exposition
has four entries before the first development episode. This is the
standard four-voice fugue exposition.

Voice count is specified in the brief, not fixed by genre. A four-voice
invention is legal. A two-voice fugue is legal. The system places no
constraints on voice count beyond what the instrument scoring makes
physically possible.

---

## 11. Genre Differences

All imitative genres use the same engine. Genre differences are in
configuration, not in architecture.

Invention: 2-4 voices, compact formal plan, 15-30 bars typical,
  2-3 key areas, treatment vocabulary leans toward statement and
  head sequence, continuous quaver motion in 2-voice texture.

Fugue: 3-5 voices, extended formal plan, 30-80 bars typical,
  3-4 key areas, full treatment vocabulary including stretto and
  augmentation, real or tonal answer, formal exposition before
  first episode.

Ricercar: 2-4 voices, slow subject, augmentation and inversion
  prominent, few episodes, learned counterpoint style, major key
  areas close to tonic.

Canzona: 2-4 voices, lively dance-like subject, frequent short
  episodes, imitation close, episodic structure more prominent
  than thematic development, rhythmic punctuation idiomatic.

Fantasia: 2-4 voices, freer formal plan, more chromaticism
  permitted, development section may use multiple subjects or
  countersubjects, register extremes more pronounced.

Bicinium: 2 voices (typically voices, not instruments),
  species-counterpoint conventions govern rests and passing tones,
  subject tends to be syllabic and lyrical, short formal plan.

Toccata (imitative section): the imitative section is planned and
  realised exactly as an invention or fugue. The framing toccata
  sections (preludial, cadential) are outside scope for now.

---

## 12. The Galant Seam

Galant music is architecturally different. It is melody-bass music
organised by harmonic schemas (bass patterns with characteristic
soprano figures over them) rather than by invertible counterpoint.
The planning logic, the entry and episode machinery, and the
countersubject concept do not apply to galant music.

The galant seam is preserved by:

  Making the formal plan an abstract structure with a declared type.
  An imitative formal plan is one type. A galant formal plan (schema
  sequence, figured bass, soprano line) would be another type.

  Making the Specification layer pluggable. The imitative Specification
  is one implementation. A galant Specification would be another.

  Keeping the shared infrastructure — key, metre, tempo, affect,
  instrument model, MIDI output — free of imitative-specific
  assumptions. These are used by both imitative and galant music and
  must make no assumptions about which one is in use.

No galant code is written now. The seam is left clean for later
addition without requiring changes to the imitative engine.

---

## 13. What This System Does Not Do

Explicitly out of scope, to be addressed when they become relevant:

  Counterpoint beyond two simultaneous voices: handled by the pair
  design's compound Jv system. When `inversion_distances` has two
  entries (e.g., [9, 11] for a 3-voice fugue), triple counterpoint is
  computed automatically — all three pairwise Jv values are checked
  simultaneously at strong beats. See subject_architecture.md §11.9.
  Extension to 4+ voices adds O(V) pairwise constraints; the CP-SAT
  solver handles this. No additional architectural work is needed.

  Musica ficta and chromatic alteration: the system works in diatonic
  degrees and applies standard leading-tone sharpening. Expressive
  chromaticism beyond this is deferred.

  Ornamentation: trills, mordents, turns at cadential notes. The
  system produces plain notes; ornaments are added as a post-process
  or left to the performer.

  Notation output: the system produces MIDI. Score notation is a
  separate output stage.

  Galant genres: see section 12.

---

## 14. Output Port (A006)

The domain layer (planner, renderer) must not import `midi_writer` directly.
All output goes through `output_port.py`, which defines the abstract interface.
`midi_writer.py` is the sole current implementation of that interface.

The domain calls `output_port.write(notes, path, scoring, tempo, metre)`. It
does not know whether the result is MIDI, notation, or any other format. Adding
a second output target means adding a second implementation of `OutputPort`, not
modifying the domain.

See `docs/Tier3_Specs/output_port.md` for the interface spec.

---

*End of Design document. To be critiqued before Specs are written.*
