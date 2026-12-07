# Elaboration Rhetoric

How a competent baroque composer transforms simple material into
sophisticated music. These are higher-level cognitive strategies, not
mechanical operations. Augmentation, inversion, retrograde, and
fragmentation are *vocabulary*; what follows is *rhetoric* — shaping
a musical argument.

## Formal background

Schoenberg coined the term **developing variation** to describe the
principle unifying the strategies below. He defined it as: variation
of the features of a basic unit that produces all the thematic
formulations providing fluency, contrasts, variety, logic, and unity —
thus elaborating the idea of the piece. He distinguished ornamental
variation (decorative, generating no new ideas) from developing
variation, where changes proceed toward the goal of allowing new ideas
to arise (ZKIF, 1917; Fundamentals of Musical Composition, 1967).

Though Schoenberg's terminology post-dates the baroque, the principle
itself is audible in Bach, Handel, and their contemporaries. The
strategies below are described in baroque terms, with baroque formal
types (fugue, invention, binary dance, ritornello, ground bass) and
baroque treatise sources (Quantz, C.P.E. Bach, Fux, Heinichen).

---

## 1. Diminution and melodic recomposition

**Definition.** Rewriting a melody while preserving its harmonic
skeleton and structural tones. In baroque practice this is called
**diminution**: replacing long notes with formulaic patterns of shorter
notes that outline the same harmony. The patterns are codified in
treatises (Quantz, C.P.E. Bach, Tartini) and are more stereotyped
than later free recomposition.

**Formal description.** Given a melody M over a chord progression H,
diminution produces M' such that:
- M' is consonant with H at strong beats (chord tones on beats 1 and 3).
- M' preserves the structural tones of M (first and last notes of each
  phrase, cadential arrivals).
- M' introduces non-chord tones (passing, neighbour, appoggiatura,
  suspension, échappée) on weak beats or as anticipations.
- The melodic contour of M' has greater range and more changes of
  direction than M.
- The diminution figures are drawn from a recognised vocabulary
  (scale runs, turn figures, tirata, circolo mezzo, groppo).

**Distinction from ornamentation.** Ornamentation adds decorative
figures (trills, mordents, turns) to an unchanged melody. Diminution
replaces segments of the melody itself. The skeleton is preserved;
the surface is new. Both were expected of performers in the baroque:
the written score was a framework, not a final text.

**Relevance to Sérenda.** The episode solver already prices a strong-beat
non-chord tone (`non_chord_tone_cost` in `data/episode/solver_config.yaml`),
and the realizer's construction contract keeps every strong-beat attack a
chord tone; the episode figures are Quantz / C.P.E. Bach diminutions. Melodic recomposition
would require a higher-level module that assesses the "interest" of a
melodic contour (range, direction changes, approach to structural tones)
and reshapes it while respecting the harmonic grid.

---

## 2. Harmonic enrichment

**Definition.** Replacing a simple chord progression with a richer one
that preserves phrase boundaries and cadence type but introduces
chromatic colour through suspensions, secondary dominants, and
sequences.

**Formal description.** Given a diatonic progression H (e.g. I-IV-V-I),
harmonic enrichment produces H' such that:
- H' arrives at the same cadence type (PAC, HC, Phrygian) on the
  same beat.
- H' may replace any chord with a functional equivalent:
  - IV may become ii6 (standard baroque substitution via figured bass).
  - V may be preceded by V7/V (secondary dominant), introducing a
    chromatic note that intensifies the drive toward the dominant.
  - Any diatonic chord may be preceded by its own applied dominant
    (V7/x), provided the tonicisation is brief (one or two beats).
- H' may add passing chords between structural chords, particularly
  diminished sevenths functioning as passing or neighbour chords.
- H' introduces suspensions (4-3, 7-6, 9-8, 2-3 in the bass) at
  strong beats. The suspension is the primary engine of beat-level
  tension and release in baroque counterpoint.

**Baroque-specific constraints.** The following are NOT part of the
baroque vocabulary:
- Tritone substitution (jazz).
- Augmented sixth chords as a systematic resource (the Italian sixth
  appears occasionally in late baroque but is not a standard item).
- Extensive modal borrowing from the parallel key.
- Neapolitan sixth: exists in late baroque (Corelli, Bach) but is
  used sparingly, typically in minor keys approaching a cadence.

**Relevance to Sérenda.** The cadence planner already selects cadence types.
The harmonic grid (`src/planner/harmonic_planner.py`) already carries
secondary dominants (V/V before the final, the applied dominant at a
key seam), and suspensions are live in the cadences, the episode solver
and the `spun_suspension` texture; the question is when to deploy them (Principle 8: emphasis requires
contrast).

---

## 3. Textural contrast

**Definition.** Varying the relationship between voices across sections
of a piece — alternating imitative counterpoint, parallel motion,
solo entries, and homorhythmic passages.

**The baroque texture spectrum.** Unlike later styles where a piece
might begin homophonically and develop toward polyphony, baroque
keyboard music starts polyphonic by default. A two-voice invention is
contrapuntal from bar one. The elaboration strategy is therefore not
"add counterpoint" but "vary the *kind* of counterpoint":

- **Imitative texture**: voices enter in stretto or at the octave/fifth,
  playing the same material offset in time. Subject entries in a fugue
  or invention.
- **Parallel motion**: voices move in parallel 3rds, 6ths, or 10ths,
  both playing the same rhythmic pattern. Idiomatic episode texture.
  The interval is correct by construction if chosen from the right
  scale position.
- **Free counterpoint**: voices move independently with different
  rhythmic profiles and melodic contours. The norm in episodes between
  subject entries.
- **Solo texture**: one voice drops out briefly, leaving a single line.
  Creates registral space and contrast before the next entry.
- **Compound melody**: a single voice implies two registral strands by
  leaping between high and low positions, creating the illusion of
  additional voices. Bach uses this systematically in solo violin and
  cello works, and more subtly in the inventions.

**The key distinction.** Imitative texture fuses the voices (they share
material); parallel motion blends them (they lock together); free
counterpoint separates them (they assert independence). Alternating
these across episodes is itself a major source of variety and contrast.

**Relevance to Sérenda.** `baroque_compositional_techniques.md`
distinguishes imitative from parallel-6ths episodes, and the engine
realises the parallel-sixth texture as the `spun_parallel` figure family
of the device schedule's sequences. Textural contrast between sections
is the higher-level application of this principle.

---

## 4. Rhythmic sophistication

**Definition.** Replacing square, predictable rhythmic patterns with
varied ones that create momentum, surprise, and phrase-level tension.

**Baroque rhythmic devices:**
- **Hemiola**: a passage in triple metre temporarily regrouped as duple
  (or vice versa), creating cross-rhythm tension before cadential
  resolution. Central to the courante and sarabande.
- **Dotted rhythms**: characteristic of the French overture style
  (notes inégales, double-dotting). Create a sense of pomp and gravity.
- **Suspension chains**: successive 4-3 or 7-6 suspensions create
  rhythmic displacement — each resolution becomes the preparation for
  the next suspension, producing a continuous lean-and-release pattern.
- **Rhythmic diminution of the subject**: the subject's rhythm is
  compressed (diminution) or expanded (augmentation) in later entries,
  particularly in stretto passages approaching the final cadence.
- **Harmonic rhythm acceleration**: chord changes become more frequent
  as the cadence approaches — one chord per bar in the opening, two
  per bar approaching a cadence, four in the penultimate bar. Already
  documented in baroque_compositional_techniques.md.

**Baroque constraints on phrase rhythm.** Dance forms use regular phrase
lengths (4+4, 8+8). In non-dance forms (fugue, invention) phrase
boundaries are fluid, but this fluidity comes from overlapping entries
and elided cadences, not from asymmetric phrase construction. Irregular
phrase lengths (3+5, 5+3) are not a baroque device.

**Relevance to Sérenda.** `baroque_rhythmic_cells.md` names the standard
rhythmic cells. Rhythmic sophistication at the phrase level requires
the planner to specify where harmonic acceleration occurs — this is
architectural, not local.

---

## 5. Formal implication

**Definition.** Baroque formal types create expectations that demand
fulfilment. A subject entry implies a countersubject; a first entry
implies a second in the dominant; an episode implies sequential
modulation and return; a binary first half cadencing on the dominant
implies a second half returning to the tonic. The compositional act is
not decorating material but placing it within a formal structure whose
implications generate the need for continuation.

**Baroque formal types and their implications:**
- **Fugue/invention**: subject → answer (at the fifth) → episode
  (modulating) → further entries in related keys → final entry in
  the tonic. Each entry creates the expectation of the next; each
  episode creates the expectation of an entry.
- **Binary dance form**: first reprise cadences on the dominant (or
  relative major); second reprise departs from the dominant and
  returns to the tonic. The first half is incomplete without the
  second.
- **Ritornello**: tutti statement of complete theme → solo episode
  with fragments of the theme → tutti return (possibly shortened or
  in a new key) → further alternation → final complete tutti in the
  tonic.
- **Ground bass / passacaglia / chaconne**: a repeated bass pattern or
  harmonic progression, over which the upper voices present increasingly
  elaborate variations. The repetition of the ground creates the
  expectation of variation; static repetition without elaboration
  disappoints.
- **Da capo aria**: A section → contrasting B section → return of A
  (with expected improvised ornamentation on the repeat).

**The key insight.** The difference between a competent and an
incompetent composition is not the quality of individual notes but
whether the formal plan creates implications that the music then
fulfils. A subject that implies no countersubject, an episode that
goes nowhere, a binary form whose second half merely repeats the
first — these are failures of formal implication, not of note choice.

**Relevance to Sérenda.** The arc planner (`src/planner/arc_planner.py`)
and the formal planner already operate at this level — they decide formal structure, episode placement, and key
journeys. This strategy validates that architecture: the formal plan
is where the music's coherence is determined.

---

## 6. Modulation as narrative

**Definition.** Moving to related keys and back to create a sense of
harmonic journey. Each key change functions as a shift in register;
the return to the home key creates closure.

**Baroque modulation techniques:**
- **Pivot-chord modulation**: a chord that exists diatonically in both
  the old and new key serves as the point of overlap. The most common
  technique. Example: in C major, Am (vi) can be reinterpreted as ii
  in G major.
- **Secondary-dominant modulation**: a V7/x chord introduces a chromatic
  note that prepares the new key. The standard mechanism for tonicising
  the dominant (V/V → V, then continuing in the dominant key).
- **Sequential modulation**: a melodic-harmonic pattern (typically a
  circle-of-fifths sequence) is transposed stepwise, each repetition
  establishing a new temporary tonal centre until the target key is
  reached. This is the characteristic baroque episode mechanism.
- **Direct modulation**: a new key begins at a phrase boundary with no
  harmonic preparation. Used sparingly.

**Baroque modulatory goals.** The range of destinations is narrow:
- Major key: dominant (V), relative minor (vi), supertonic (ii),
  subdominant (IV).
- Minor key: relative major (III), minor dominant (v), subdominant (iv).
- Distant keys are reached only transiently via sequential episodes,
  never as structural destinations.

**Not baroque:**
- Enharmonic modulation (diminished seventh respelling, augmented sixth
  reinterpretation).
- Chromatic mediant relations (C major to Ab major).
- Common-tone modulation to distant keys.
- Rapid traversal of many keys in quick succession (characteristic of
  later development sections, not baroque episodes).

**Modulation as structural articulation.** In a fugue or invention,
episodes modulate between entries in different keys. The key journey is
not decorative; it is the large-scale structure of the piece.

**Relevance to Sérenda.** The key planner already determines the key
journey and constrains destinations to closely related keys, which is
correct for baroque. The key journey is an expressive resource: which
keys are visited, in what order, and how the return is prepared all
shape the listener's experience.

---

## 7. Idiomatic keyboard writing

**Definition.** Realising material to exploit the specific capabilities
of the keyboard: registral separation, arpeggiated figures, walking
bass patterns, style brisé.

**Baroque keyboard idioms:**
- **Style brisé**: broken chords imitating lute texture, characteristic
  of French harpsichord music (Couperin, d'Anglebert). Notes of a chord
  are spread across beats rather than struck simultaneously.
- **Walking bass**: even crotchets or quavers in the left hand, each
  note a chord tone or passing tone, creating continuous harmonic
  motion. The foundational texture of continuo-accompanied music.
- **Arpeggiated continuo patterns**: chord tones distributed across
  the beat in a regular pattern. Less stereotyped than the later
  Alberti bass; more varied in rhythm and direction.
- **Registral separation**: placing voices far apart (two or more
  octaves) for acoustic clarity in two-voice writing. Bringing them
  together creates tension; separating them creates space.

**Not baroque:** Alberti bass (named after Domenico Alberti, characteristic
of the later galant and Classical styles). Hand-crossing as a routine
device (exists in Scarlatti but is exceptional).

**Relevance to Sérenda.** The pair design already addresses registral
separation. The principle of exploiting registral contrast — wide
spacing for clarity, narrow spacing for intensity — applies directly.

---

## Summary: the hierarchy of elaboration

| Level | Strategy | Operates on |
|-------|----------|------------|
| Token | Augmentation, inversion, retrograde | Individual motifs |
| Phrase | 1. Diminution / recomposition | Melody within a phrase |
| Phrase | 2. Harmonic enrichment | Chord progression |
| Phrase | 4. Rhythmic sophistication | Rhythm within a phrase |
| Texture | 3. Textural contrast | Voice relationships |
| Section | 6. Modulation | Key relationships |
| Form | 5. Formal implication | Formal structure |
| Surface | 7. Idiomatic writing | Instrumental realisation |

The token-level transforms (row 1) are necessary but not sufficient.
The higher levels are where material becomes music.

---

## Key references

- Schoenberg, A. *Fundamentals of Musical Composition* (1967).
  Defines developing variation and provides worked examples.
- Schoenberg, A. "Brahms the Progressive" (1947) and "Bach" (1950)
  essays in *Style and Idea*. Articulates the principle.
- Frisch, W. *Brahms and the Principle of Developing Variation* (1984).
  Historical analysis tracing the technique back to Beethoven.
- Fux, J.J. *Gradus ad Parnassum* (1725). The foundational treatise
  on species counterpoint; governs dissonance treatment.
- Quantz, J.J. *On Playing the Flute* (1752). Codifies diminution
  figures and baroque ornamentation practice.
- Bach, C.P.E. *Essay on the True Art of Playing Keyboard Instruments*
  (1753/1762). Ornamentation, diminution, and figured-bass realisation.
- Heinichen, J.D. *Der General-Bass in der Composition* (1728).
  Comprehensive baroque figured-bass and harmonic practice.
- Aldwell, E. & Schachter, C. *Harmony and Voice Leading*. Standard
  reference for modulation techniques (pivot chord, chromatic,
  sequential).
