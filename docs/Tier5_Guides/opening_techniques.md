Beyond the standard imitative exposition (subject → tonal answer), baroque repertoire uses quite a few distinct opening strategies. Here's a practical taxonomy:

**Imitative openings (variations on what you have)**

- **Stretto exposition** — entries overlap before the subject completes. Bach uses this in WTC II F♯ minor fugue. The answer enters early, creating tension from bar one.
- **Double/triple fugue (type 1)** — two subjects presented simultaneously from the start. Each voice pair states both subjects together. Bach's Art of Fugue Contrapunctus IX.
- **Double fugue (type 2)** — first subject gets a full exposition, then second subject gets its own exposition, then they combine. More sectional.
- **Inverted answer** — answer is the inversion of the subject rather than the standard tonal transposition. Rare but it exists.
- **Canon at the unison/octave** — stricter than fugue; the follower is an exact copy at a time delay. Two-part inventions sometimes approach this.

**Homophonic/chordal openings**

- **French overture** — slow, stately dotted rhythms in block chords, all voices together. Gravitational, majestic. Typically leads into a fast fugal section. Handel overtures, Bach orchestral suites.
- **Chorale harmonisation** — straightforward four-part hymn texture. All voices move together in largely note-against-note style.
- **Sarabande style** — dignified, all voices enter together, emphasis on beat 2 in triple time. Homophonic but with some inner voice motion.

**Figurative/pattern-based openings**

- **Arpeggiated prelude** — a single accompanimental pattern established in one voice, harmony changes above/below it. WTC I Prelude in C major is the archetype. No theme as such; the pattern *is* the material.
- **Moto perpetuo** — continuous running semiquavers or similar from beat one, typically one voice, with a slower counterpoint entering later. Many Bach preludes and Scarlatti sonatas.
- **Style brisé** — broken-chord texture imitating lute, arpeggiated but irregular. Some Bach keyboard preludes.

**Ground bass / ostinato openings**

- **Chaconne/Passacaglia** — a bass pattern (4–8 bars) stated plainly, then variations accumulate above it. The bass comes first, alone or with simple harmonisation. Bach Passacaglia in C minor.
- **Lament bass** — descending chromatic tetrachord (tonic down to dominant) as the foundation. Purcell's Dido's Lament. Specific case of ground bass.

**Ritornello openings**

- **Concerto ritornello** — full consort states a complete thematic block (8–16 bars), then soloist enters with related or contrasting material. Vivaldi/Bach concerto form.
- **Aria ritornello** — instrumental introduction states the main melodic material before the voice enters. Da capo arias.

**Free/improvisatory openings**

- **Toccata** — virtuosic, rhapsodic passage work with no strict metre initially. Often alternates free sections with brief fugal episodes. Bach toccatas.
- **Fantasia** — similar to toccata but often longer and more exploratory. Can mix free passages, imitative sections, and recitative-like writing.
- **Unmeasured prelude** — French harpsichord tradition. Whole notes on the page, performer chooses rhythm entirely. Couperin, Louis Couperin.

**Dance-specific openings**

- **Anacrusic** — gigue (dotted upbeat), bourrée (one-crotchet upbeat), gavotte (half-bar upbeat). The character of the upbeat *defines* the dance.
- **Downbeat** — allemande often starts with a very short ornamental upbeat (single semiquaver) then lands firmly on beat one. Menuet typically starts squarely on beat one.

---

For your system, the practical question is which of these are tractable to generate. I'd group them by implementation complexity:

**Straightforward extensions of what you have** — stretto exposition, inverted answer, double fugue type 1 (you already generate subjects; generating a compatible countersubject and presenting both together is the main new work).

**Pattern-based (no real "subject")** — arpeggiated prelude, moto perpetuo, ground bass. These are arguably *easier* than fugue because they're driven by harmonic rhythm over a repeated pattern rather than contrapuntal voice-leading.

**Homophonic** — French overture, chorale, sarabande. These need four-part harmony generation but not imitative counterpoint. Different skill set from fugue.

**Free** — toccata, fantasia. Hardest to formalise. These rely heavily on idiomatic keyboard gesture and performer intuition. Probably last priority.

---

## Implementation

The imitative opening techniques above are implemented as YAML
recipe files in `data/exordia/` (standard, inverted-answer, stretto,
three-part and four-part expositions). See `data/exordia/_readme.md` for
the recipe schema, symbolic onset vocabulary, material vocabulary,
and the genre reference mechanism (the live schema reference; the old design in `docs/archive/exordium_design.md` is historical). The non-imitative openings are the
business of other Forms: the prelude's device schedule (pattern-based),
the capriccio's free sweep on the `sectional` Form, the organ toccata's
openings on `manual_pedal`, and the ground on `ground_variation`.

