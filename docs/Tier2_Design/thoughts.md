# Design Thoughts — New System for Beautiful Bach-Like Imitative Music

*Persistent scratch-pad. Resume from here after any crash.*

---

## Mandate (pinned)

- This is a NEW, FROM-SCRATCH system. Andante is reference material only — useful for
  understanding what went wrong. No Andante code or data file is assumed to be reused.
  Re-use is a separate discussion, deferred.
- Genres in scope: all imitative genres — invention, fugue, ricercar, canzona, fantasia,
  toccata (imitative type), bicinium.
- Galant is EXCLUDED from the initial design but must not be architecturally prohibited.
  The design must leave a clean seam where galant can plug in later.
- The reasoning chain is: "to produce beautiful Bach-like imitative music we need A, B, C"
  — then ask what A, B, C leave unaddressed.

---

## Session 1 — Initial Analysis

### What I Have Read (Andante — for diagnosis only)

- conductor.md, docs/knowledge.md, docs/codebase_knowledge.md
- docs/Tier1_Normative/laws.md, grammar.md, vocabulary.md
- docs/Tier2_Architecture/architecture.md
- docs/Tier3_Guides/imitative_design.md, learnings.md, technique_roadmap.md
- docs/improve.md
- All files under data/

---

## Why the Current System Produces Boring, Mechanical Music

### Surface faults (improve.md)

1. Dead pedal (bars 19-22) — no tension, no approach
2. Parallel octaves in bars 4-6
3. Answer truncation — head gesture missing
4. Spacing collapse — voices below 10 semitones separation
5. Lockstep homophony — both voices same rhythm bars 7, 9, 13
6. 52% oblique motion — voices take turns, not dialogue
7. Rhythmic predictability — motif always on same beat position
8. Beat-1 gaps in bars 17-18

These are symptoms. The causes are architectural.

---

### Root Cause 1: Path search is the wrong engine for counterpoint

Searching for the cheapest path through a cost landscape finds the
absence of errors, not the presence of music. A melody is a directed
line with shape, direction, harmonic implication, and a relationship
to the other voice. A companion voice produced by cost minimisation
is technically valid but melodically inert: no shape, no direction,
no character. A sentence written by avoiding grammatical errors:
every word correct, nothing said.

### Root Cause 2: Episodes have no invariant

A Bach sequence: one fragment, one transposition interval, fixed
imitation offset. The listener predicts the third arrival after two.
Predictability IS the pleasure.

The current system chains different kernels per episode. The ear has
nothing to track. technique_roadmap correctly calls this "the root
cause of the current aimlessness."

### Root Cause 3: The countersubject is not fixed

CS is regenerated per entry by Viterbi. It changes between entries.
The defining feature of invertible counterpoint is that it is the SAME
material working in both orientations. A CS that changes is per-entry
harmonic filler, not invertible counterpoint.

### Root Cause 4: No phrase shape (harmonic dimension)

A phrase has three zones:
  Opening (~30%): stable, consonant, establishing key
  Middle (~40%): active, building tension, sequences
  Cadential approach (~30%): directed, intensifying, approaching arrival

The Viterbi has a melodic contour target. Contour is not phrase shape.
Phrase shape is harmonic: harmonic rhythm accelerates approaching the
cadence; dissonance density increases. Without this, phrases are
melodically shaped but harmonically flat.

### Root Cause 5: Cadences appear but are not approached

Cadence templates are dropped in. The bars before them do not prepare.
A cadence needs:
  Bar 1: pre-dominant (IV or ii6), soprano descending
  Bar 2: V->I, soprano 2->1 or 4->3 suspension at V

Without this the cadence is a stop, not an arrival.

### Root Cause 6: Continuous motion is not enforced

In a two-voice invention: when one voice holds, the other must fill.
No bar may have both voices holding or resting simultaneously except
at structural arrivals. The current system does not enforce this.
Result: dead air.

### Root Cause 7: Character variation across entries is absent

Bach's subject sounds different in every entry. The current system
stamps the same material identically every time.

---

## What A Good System Needs (A through F — necessary)

### A. Pre-composed invertible countersubject with fixed harmonic skeleton

CS composed ONCE, satisfying:
  - Consonant at all strong-beat onsets: subject above CS (orientation 1)
  - Consonant at all strong-beat onsets: CS above subject (orientation 2)
  - No parallel 5ths or 8ves in either orientation
  - Rhythmically independent: semiquavers in subject -> quarters in CS

What is fixed across entries: the strong-beat pitch skeleton, transposed
to the local key. This is what guarantees invertibility in every entry.

What may vary: passing tones and ornaments on weak beats; rhythmic
surface decoration between skeleton pitches. These do not affect the
invertibility proof and can be freely embellished or simplified.

What may be omitted: development entries may replace the CS with free
invertible counterpoint where the CS does not fit (e.g., stretto entries,
or a third voice arriving in a fugue exposition). Free counterpoint in
those entries must still satisfy invertibility constraints at strong beats.

The current Andante system violates the skeleton invariant by regenerating
the CS entirely from scratch via cost-minimising search on each entry.

### B. Sequential episodes: one fragment, one interval, fixed offset

One 2-4 note fragment from subject head (or CS tail), transposed by
a fixed diatonic interval each bar, with voice 2 imitating at a fixed
time offset.

Transposition = round(total_diatonic_steps / episode_bars).
If 0, use +/-1. If abs ~= 4 or 5, use circle-of-fifths (-4).

The listener hears bars 1, 2, 3 and predicts bar 4. That is what
makes episodes feel directed rather than aimless.

### C. 2-bar cadences with pre-dominant

PAC: 2 bars.
  Bar 1: pre-dominant (IV or ii6), soprano descending by step
  Bar 2: V->I, soprano 2->1, optional 4->3 suspension at V

HC: 1-2 bars arriving on V. Soprano arrives on 2 or 5.

### D. Direct rendering of thematic entries — no search when both voices have predetermined material

When subject and CS are both predetermined, render directly.
Cost-minimising search cannot be used here: it optimises toward the
cheapest path, not toward the composed CS.

Free generation used only for: pedal point accompaniment, brief
linking material where neither voice has predetermined material.
The algorithm for free generation is an implementation decision,
not a design decision.

### E. Textural continuity — genre-specific rule

The general principle: no bar may go texturally dead without structural
justification. What counts as dead and what counts as justified varies
by genre.

  Invention (2 voices): at least one voice attacks every quaver.
    With only two voices, any gap is immediately audible. No exceptions
    except at cadential arrivals.

  Fugue (3-5 voices): individual voices may rest freely — a voice
    entering after a rest is a structural event. The texture as a whole
    must not go silent except at structural arrivals.

  Ricercar: sustained notes are idiomatic; the slow subject demands
    breathing space. Continuous quaver motion would be a stylistic error.

  Canzona: rhythmic punctuation (short rests, hocket between voices)
    is a characteristic feature, not a gap to be filled.

  Bicinium: rests governed by species-counterpoint conventions.
    A rest ends a phrase; it is not a gap. Both voices resting
    simultaneously is forbidden except at the final cadence.

The rendering engine enforces the genre-appropriate variant.
    Attempting one universal rule would produce the wrong result in
    most genres.

### F. Register breathing within phrases

Each phrase traces a register arc:
  Opens in middle register (stable, establishing)
  Rises to apex (~60-70% through phrase)
  Returns to cadential register (approach, typically lower)

Hard pitch target at the apex, derived from the overall dramaturgy
(where is the climax bar in the piece?), not from Viterbi contour.

---

## What A-F Does NOT Address — The Missing Pieces

### G. Phrase shape (harmonic dimension)

A-F shape phrases melodically. Harmonic shape is absent. Beautiful
phrases have stable tonic prolongation at the opening, passing
harmonies in the middle, and accelerating harmonic rhythm in the
final two bars. Without G, phrases are melodically shaped but
harmonically flat.

### H. Motivic saturation of every bar

A-F ensure entries and episodes are motivic. But what about the bars
between? In Bach, every bar is derivable from the subject material.
There are no "free" bars with generic counterpoint.

### I. Suspension placement

A-F produce consonant counterpoint. Beautiful counterpoint uses
planned suspensions. Without I, every strong beat is immediately
comfortable. No lean, no release. Correct but lifeless.

Key types: 7->6, 4->3, 9->8.
Suspensions need to be planned, not passively incentivised.

### J. Character differentiation across entries

A-F render every entry identically. Beautiful inventions vary:
exposition plain, development fragmented/inverted/parallel-10ths,
final culminating.

Entry treatment vocabulary (defined from musical first principles):
  statement: subject + CS direct, both voices
  imitation: bass delayed imitation
  stretto: tight imitation offset
  inversion: inverted subject
  augmentation: augmented values
  diminution: faster values
  fragmentation: head only
  head_sequence: head with sequential transposition
  tail_development: tail fragments
  voice_exchange: swap material mid-phrase
  dialogue_invert: inverted CS with delay

The design must plan a sequence of treatments deliberately.

### K. The "inevitability" feeling

Consistent sequence transposition, rhythmic momentum, harmonic logic,
landing exactly on the expected pitch at episode end. Achieved by
B + G + C, plus rhythmic consistency: the fragment length must be
fixed; the bar count adapts, not the fragment.

### L. Second-voice completeness

When subject is in soprano, the bass (CS) must be a complete
independent melody, not harmonic support. Has its own apex, phrase
shape, direction. Test: would the CS make sense heard alone?

### M. Idiomatic bass patterns in non-subject passages

Bach bass lines use: leaping tonic-dominant arpeggio at phrase
openings, stepwise chromatic descent approaching cadences, walking
bass filling thirds with passing tones.

These patterns must be specified explicitly in the correct structural
contexts, not generated freely.

### N. Subject excellence is prerequisite

A mediocre subject produces mediocre music regardless of the system.
Subjects will be hand-selected from a composed library.
The subject generator produces candidates; the composer selects.

---

## CS Generator Invertibility Analysis

For invertible counterpoint at interval d (in diatonic steps):
For each candidate vertical interval c (mod 7), check that
(d_mod7 - c) % 7 is also a consonance = {0, 2, 4, 5}.

Results:
  Octave (7):   d_mod7=0, valid = {0, 2, 5}  unisons, thirds, sixths
  Tenth  (9):   d_mod7=2, valid = {0, 2, 5}  same set
  Twelfth (11): d_mod7=4, valid = {0, 2, 4}  unisons, thirds, fifths

The new system supports all three. Strong-beat constraints are hard;
weak-beat passing tones are checked as needed (Bach's own practice).

---

## What Andante's Data Files Reveal (diagnosis only — not design commitments)

### Schema system is a category error for imitative music

Andante's galant schemas are melody-bass structures for homophonic
style, architecturally incompatible with imitative writing. The new
system does not inherit this structure. It defines its own formal
grammar for imitative music from scratch. When galant is added later,
it sits beside imitative as a sibling path, not above or below it.

### Lessons from Andante's musical vocabulary

Andante's data files contain musical thinking that the new design
should reproduce from first principles:

- Entry treatments: the vocabulary is correct. The new system must
  plan these deliberately in sequence.

- Cadence structure: 2-bar PAC, 1-bar HC. Standard Fux/Rameau.
  The new system adopts it because it is musically correct.

- Counterpoint constraints: any correct baroque system arrives at the
  same rules. The new system derives them from Fux and Kirnberger,
  not from Andante files.

- Diminution figures: interval-indexed ornamental fills for episode
  figuration. The new system defines its own vocabulary; Andante's
  is a cross-check only.

- Rhetoric: dispositio sections and affect->mode mapping are standard
  music-rhetoric theory (Mattheson, Forkel). Adopted because correct.

In every case the justification is musical, not "Andante has it."

---

## Architectural Starting Point for the New System

The new system is built from scratch.
The question is not "what do we change?" but "what does a system that
produces beautiful imitative music look like?"

### Imitative genres in scope

All share the same generative skeleton:
  - A melodic subject with a composed countersubject (invertible)
  - A formal plan: entry sequence, episode sequence, cadence sequence,
    key journey
  - Direct rendering of entries from the subject/CS pair
  - Sequential episode construction from a fixed fragment

Differences between genres are in scope, voice count, formal scale,
and treatment vocabulary:

  Invention:  2 voices, ~20 bars, 2-3 key areas, compact entry plan
  Fugue:      3-5 voices, longer, real/tonal answer, extended episodes
  Ricercar:   2-4 voices, slow subject, augmentation emphasis
  Canzona:    2-4 voices, dance-like, shorter subject, frequent episodes
  Fantasia:   2-4 voices, freer structure, more development freedom
  Bicinium:   2 voices (sung), stricter species-counterpoint rules
  Toccata:    imitative section embedded in free/toccata framing

The core engine — SubjectPair, FormalPlan, EntryRenderer,
EpisodeRenderer, CadenceRenderer — is shared across all genres.
Genre-specific behaviour lives in the planner (how it builds
FormalPlan) and in genre configuration (voice count, treatment
weights, key journey conventions).

### Galant seam

Galant is a different structural animal: melody-bass with schema
sequences rather than invertible counterpoint with entry sequences.
The new system leaves a clean seam by:
  - Making FormalPlan an abstract type (imitative plan is one subtype)
  - Making the renderer pipeline pluggable
  - Not encoding imitative-only assumptions in shared infrastructure
    (affects, key, metre, instrument, MIDI output)

No galant code is written now. The seam is architectural only.

---

## Draft Architecture Sketch (pre-discussion, subject to change)

### Two-phase structure

Phase 1: Formal planning (top-down musical decisions)
  Input: key, metre, tempo, affect, SubjectPair, genre config
  Output: FormalPlan

Phase 2: Rendering (bottom-up note generation)
  Input: FormalPlan
  Output: voice streams -> MIDI

### Core data types

SubjectPair:
  subject_degrees, subject_durations
  cs_degrees, cs_durations
  bar_length, inversion_interval (7, 9, or 11)
  vertical_intervals (at shared onsets, in both orientations)
  harmonic_annotation (Roman numeral per bar, both orientations)

EntrySpec:
  bar, local_key, lead_voice
  treatment: one of (statement, inversion, stretto, augmentation,
    diminution, fragmentation, head_sequence, voice_exchange,
    dialogue_invert)
  register_target_upper, register_target_lower

EpisodeSpec:
  start_bar, bars
  from_key, to_key
  fragment_degrees (2-4 pitches from subject head or CS tail)
  fragment_durations
  transposition_per_bar (fixed diatonic steps)
  imitation_offset (Fraction, fixed for the episode)
  lead_voice

CadenceSpec:
  bar, type (PAC / HC / IAC / DC)
  local_key
  suspension: None | "4-3" | "7-6" | "9-8"

DramaturgicArc:
  climax_bar
  tension_curve (list of float, one per bar)
  register_apex_upper, register_apex_lower

FormalPlan:
  genre, voice_count
  entries: list[EntrySpec]
  episodes: list[EpisodeSpec]
  cadences: list[CadenceSpec]
  arc: DramaturgicArc
  total_bars: int

### Renderers (one per section type)

EntryRenderer:
  Direct transposition + octave placement for each voice.
  Verify consonance at all shared onsets.
  Deterministic: no search.

EpisodeRenderer:
  Fragment repeated with fixed transposition per bar.
  Second voice imitates at fixed offset.
  Diminution figures applied to fill quaver motion.
  Deterministic: no search.

CadenceRenderer:
  2-bar PAC or 1-bar HC.
  Soprano directed to target pitch.
  Suspension inserted if spec.suspension is not None.
  Deterministic: no search.

PedalRenderer:
  Bass = held tonic. Upper voice generated by constrained search
  against the pedal (algorithm TBD at implementation).

### Answers to open questions

1. Voice count is in the brief. A 4-voice invention must be legal.
   Voice count is not genre-fixed; it is per-piece configuration.

2. Real or tonal answer both permissible; tonal is the default.
   Per-piece configuration, not per-genre.

3. Post-render passes are a design smell. They indicate the planner
   made incomplete decisions and the renderer is patching them up.
   The correct approach: plan suspension sites and voice-filling
   explicitly in FormalPlan. The renderer executes a complete plan.
   No repair passes. EntrySpec and EpisodeSpec must carry enough
   information that the renderer has no decisions to make.
   Consequence: the planner is more complex; the renderer is simpler
   and deterministic. This is the right trade-off.

4. Free bass idiomatic patterns are derived from harmonic annotation
   in FormalPlan. Not specified separately in genre config.

5. The existing library (3 subjects, all 2-bar, major, 4/4, tonic C)
   has the right format: degrees, durations, CS with vertical intervals
   and inversion distance, tonal answer with mutation points, stretto
   quality scores, two CS alternatives. That format carries everything
   the new system needs and should be adopted.
   The library is intentionally small: well-known tunes used for
   listening tests so quality judgements are grounded. The generator
   can produce a practically unlimited library when needed. No action
   required before design is written.

---

### Instruments

The system must support any imaginable instrumentation from the start.
This is not a MIDI-channel problem; it is a range, transposition,
and idiomatic writing problem.

The instrument model must carry:
  - Written range (lowest and highest playable pitch, as MIDI)
  - Sounding range (for transposing instruments: written != sounding)
  - Transposition interval (e.g. Bb clarinet sounds a tone lower)
  - Idiomatic constraints: what is awkward or impossible on this
    instrument (large leaps on bassoon, certain intervals on horn)
  - Clef (for any notation output, though not needed for MIDI)
  - Monophonic / polyphonic flag (violin = mono; keyboard = poly)

A Scoring maps voices to instruments:
  voice_id -> instrument_id + register_preference (high / mid / low)

A voice is abstract (soprano, alto, tenor, bass, or simply 1..N).
An instrument is concrete (harpsichord right hand, violin I, etc.).
The mapping is one voice -> one instrument register, or one
keyboard instrument -> multiple voices (right hand / left hand).

First piece: invention for keyboard (harpsichord or piano).
  upper voice -> right hand, range C4-C6 approx
  lower voice -> left hand, range C2-C4 approx

Later pieces: any combination. The system must not hard-code
keyboard assumptions anywhere. Range resolution, register targets,
and octave placement in the renderer must all go through the
instrument model, not through constants.

Known complications to address in design:
  - Ensemble pieces: voices that cross (violin going below viola)
  - Transposing instruments: FormalPlan works in concert pitch;
    instrument parts are transposed at output time
  - Range violations: the planner must check that every register
    target in EntrySpec and EpisodeSpec is achievable on the
    assigned instrument
  - Idiomatic bass: continuo walking and root-fifth arpeggiation
    are idiomatic on keyboard bass and on cello/bass, but not
    on a viola or a bassoon in a lyrical passage. The instrument
    model must flag this.

---

### What Andante's LOC distribution reveals

Andante planner: ~3,400 SLOC across 20 modules (~170 SLOC/module)
Andante builder: ~9,700 SLOC across 38 modules (~255 SLOC/module)

The builder is three times the size of the planner. In a correctly
designed two-phase system, the opposite ratio is expected: the
Specification layer holds the musical intelligence; the Realisation
is mechanical execution of complete decisions and should be thin.

Conclusion: Andante's builder became a second planner. It accumulated
musical reasoning because the planner left decisions unmade. The builder
grew to compensate.

Design rules for the new system:

  1. The Specification layer holds ~70-80% of the musical intelligence
     and code mass. The Realisation is ~20-30% — transposition, octave
     placement, interval checking, note writing.

  2. Each Realisation module has exactly one responsibility. The correct
     question when writing a Realisation module is: "what single thing
     does this do?" If the answer contains "and" or "or", the module
     must be split.

  3. No Realisation module may contain conditional dispatch based on
     plan content (if walking: ... elif thematic: ...). Dispatch belongs
     in the Specification. The Realisation receives a fully-typed spec
     and executes it without branching on type.

  4. No Realisation module may compute a musical decision at render time.
     If a function name contains "compute", "segment", "detect", or
     "choose", it belongs in the Specification layer.

  5. Hard LOC limit per module: 100 lines. This is the canary. A module
     approaching 100 lines is accumulating responsibility it should not
     have. phrase_writer.py at 1,142 lines is the counter-example:
     it is a planner disguised as a builder.

  6. "Orchestrator" is a forbidden word for Realisation modules. An
     orchestrator is a planner that got lost.

Three distinct artefacts, in strict order:

  DESIGN — musical and architectural thinking only. No Python.
     Describes what needs to happen and why. Reasoning is musical:
     "to produce X we need Y because Z". No function names, no class
     names, no signatures. A reader with no Python could follow it.

  SPECS — one document per module. Every module named, single
     responsibility stated, every public function with full type
     signature, every test named and its assertion stated. No
     implementation. If a test cannot be written at this stage,
     the function is not yet fully designed — stop and return to
     the design. A missing spec is a missing decision.

  FIRST CODING SESSION — writes the entire codebase as stubs.
     Every module exists, every function exists with the correct
     signature, every function body is `raise NotImplementedError`.
     The workflow runs end-to-end and the test suite is green on
     all stubs (trivially, since stubs raise). This session proves
     the architecture is coherent before a single line of music
     logic is written. Gaps and contradictions appear here, not
     six months into implementation.

  Subsequent sessions implement one module at a time, replacing
  stubs with real logic, making the corresponding tests pass.

  Andante violated this by having no Specs artefact. Implementation
  began directly from a partial Design. Decisions deferred from the
  Design accumulated as ad-hoc logic in whichever module was open
  at the time. phrase_writer.py at 1,142 lines is the result.

---

*End of session 4. All open questions answered. Instruments scoped.
LOC lesson recorded.

Next step: write the Design document only. No specs, no code.
When the Design is written, we stop and critique it before
proceeding to Specs. This is the point where Andante went wrong
every time — rushing from Design to implementation without
critique. We do not repeat that.*

---

## Critique of design.md (session 5)

An external critique identified four issues. Assessment and resolution:

### Point 1: "Verticalist Fallacy" — section 7 wording
The original wording "transposes material onto this harmonic grid" was
ambiguous and could be read as implying the notes are warped to fit a
pre-assigned harmony. The underlying design is not verticalist: the
harmonic annotation is a consequence of the subject pair, not a
container imposed on it. What gets adjusted is octave placement, never
the notes. Section 7 was reworded to make this explicit.
Resolution: wording fixed in design.md.

### Point 2: "No Search Paradox" — weak-beat passing tones
The claim of "no decisions, no search" was too absolute. Filling weak
beats with passing tones from the diminution vocabulary can produce
parallel fifths. The Realisation needs a one-step fallback rule: if
the first vocabulary entry creates a parallel, take the next entry.
This is a mechanical rule, not a musical decision or a search.
Resolution: fallback rule added to section 5.2 of design.md.

### Point 3: Fixed CS with tonal answer mutations
A CS strong-beat pitch that coincides with a tonal answer mutation
point must adjust by the same interval as the subject mutation to
preserve invertibility consonance. The design did not state this.
Resolution: one sentence added to section 3.2 of design.md.

### Point 4: Dramaturgic arc vagueness
The critique read the tension curve as ornamental metaphor. The design
already specifies concrete consequences (key distance, stretto
tightness, suspension count, register). This is a hypothesis to test
at listening time, not an architectural flaw. No change needed.

---

## What happens when the first piece is not perfect (session 6)

Three distinct failure modes, each requiring a different response:

**Rule violation** (parallel fifth, voice out of range, wrong cadence
pitch): this is a bug. Find which layer produced the error — if the
FormalPlan is wrong, fix the Specification; if the plan is correct but
the notes are wrong, fix the Realisation. The deterministic Realisation
makes every bug reproducible and locatable.

**Rules satisfied but music is dull**: not a bug — a gap in the design.
Something musically necessary was not specified. Return to this file,
identify the missing item (probably one of G through N above), add it
to design.md, then specs, then code. Do not patch the Realisation. Do
not add heuristic costs. Add a decision to the Specification that was
not there before. Every nudge added to the Realisation instead is a
deferred design decision accumulating as anonymous logic — the exact
failure mode that produced phrase_writer.py at 1,142 lines.

**Technically fine, not dull, but not Bach**: the quality that makes
Bach's music inevitable comes partly from the subject. First response:
try a better subject (see point N). If a genuinely good subject still
produces merely competent music, there is a deeper architectural gap —
probably J (character differentiation) or H (motivic saturation) —
and the response is the same as the dull case: back to design.

The improvement loop is always:
  listen → diagnose → identify the missing decision →
  add it to design.md → add it to specs → implement it.
Never: listen → add a heuristic to the Realisation.

thoughts.md and design.md are the living record of what the system
knows how to decide. Every improvement pass adds a decision to the
Specification layer, not noise to the Realisation.

---

## Resolution of Missing Pieces H, J, M (session 7)

Identified as necessary but unresolved in session 4. Decisions are
now made and incorporated into design.md sections 4.6 and 4.7.

### H. Motivic saturation of every bar

Decision: no bar in the rendered output may contain generic
counterpoint with no derivable connection to the subject or CS.
The formal plan accounts for every bar without exception:

  Thematic entries: subject + CS (or free invertible counterpoint
    drawn from the same pitch vocabulary as the subject).
  Episodes: sequential fragment derived from subject head or CS tail.
  Cadences: fixed formulae with no ad hoc material.
  Free passages: bass idiomatic patterns (design.md section 4.7)
    plus upper voice drawn from the diminution vocabulary applied
    to subject or CS fragments.

The Realisation layer has no mechanism for free note generation
independent of this material. A passage type not accounted for
in the list above is a planning gap, not a renderer freedom.

### J. Entry treatment sequence

Decision: the treatment sequence is a planned property of the
formal plan, not a render-time free choice. The planner is required
to produce a treatment for every entry in the entry sequence,
following the normative arc for the genre (design.md section 4.6).

Normative arc for a two-voice invention: exposition = statements;
development at remote keys = fragmentation or inversion; development
approaching climax = stretto or diminution; peroration = parallel
tenths or statement. Final entry = statement in home key.

Deviation requires explicit justification in the dramaturgic arc.
Arbitrary deviations are planning errors.

### M. Idiomatic bass patterns in non-subject passages

Decision: three patterns are defined and specified in design.md
section 4.7: tonic-dominant arpeggio at phrase openings, chromatic
descent approaching cadences, walking bass in middle zones.

The formal plan assigns one of these patterns to every free bass
passage. The instrument model gates the arpeggio leap: idiomatic
on keyboard and cello, flagged as awkward on other instruments.
The planner checks instrument suitability before assigning the pattern.

The realiser has no fallback to generic search for bass content.
A free passage with no assigned bass pattern is an incomplete plan.
