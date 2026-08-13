> **ARCHIVED 2026-08-13** — Exploratory, non-normative sectional notes; depends on the removed genre_pluralism.md. The sectional/fantasia keyboard direction is stalled. Kept for history; not current direction.

# Fantasia — Design Notes

*Exploratory notes for the sectional template family. Not normative.
Written to identify where the fantasia extends beyond the toccata
and what additional machinery it requires.*

*Depends on: toccata_notes.md (establishes the sectional template
baseline). Read that first.*

---

## 1. What a Baroque Fantasia Is

The fantasia is the genre of the unexpected. Where the toccata
displays virtuosity within conventional harmony, the fantasia
explores — remote keys, irregular phrase lengths, sudden textural
changes, harmonic ambiguity. The listener's experience is one of
being led somewhere unfamiliar and brought back.

Bach's chromatic fantasia (BWV 903) is the archetype: arpeggiated
chords dissolving into recitative, chromatic sequences that visit
every corner of the tonal universe, and a final fugue that
resolves the accumulated tension. BWV 906 opens with brilliant
figuration, threads through sequential passages, and lands in a
fugue. BWV 904 pairs a free fantasia with a separate fugue
movement.

The common thread: a fantasia *earns* its strict section. The
free material creates tension through harmonic instability. The
strict section resolves it through contrapuntal discipline. The
more extreme the exploration, the more satisfying the resolution.

"Fantasia" literally means imagination. The genre's identity is
that it sounds like the composer is inventing in real time — even
though the structure is carefully planned.

---

## 2. How Fantasia Differs from Toccata

Both are sectional. Both alternate free and strict panels. But
they differ in five ways that matter for the template design.

### 2.1 Harmonic Language

**Toccata.** Free panels use standard diatonic progressions
(I-IV-V-I, circle of fifths). The drama is rhythmic and
registral, not harmonic. A listener always knows roughly where
they are.

**Fantasia.** Free panels use chromatic progressions — chromatic
mediants (C major → Ab major), enharmonic pivots, chains of
diminished chords, augmented sixths, Neapolitan relationships.
The listener is deliberately disoriented. The home key may
disappear for 10-15 bars before a dramatic return.

This is the single largest difference. It requires a **chromatic
harmonic planner** that the toccata does not need.

### 2.2 Recitative Texture

Toccata free panels are fast — scales, arpeggios, brilliant
figuration. Fantasia free panels may be slow. The recitative
passages in BWV 903 have one voice declaiming in irregular
rhythm (long notes, sudden bursts of short notes, fermatas)
over sustained or arpeggiated chords. This is a third texture
type:

| Texture | Speed | Voices | Rhythm | Example |
|---------|-------|--------|--------|---------|
| Virtuosic (toccata) | Fast | Solo + pedal | Regular subdivisions | Scales, arpeggios |
| Recitative (fantasia) | Variable | Solo + sustained harmony | Irregular, speech-like | BWV 903 middle section |
| Strict (both) | Moderate | All voices independent | Bar-grid | Fugal exposition |

The free panel generator needs a recitative mode that produces
irregular phrase lengths, fermata points, and dramatic pauses.
This is not just a parameter change — it is a different
generation algorithm. Virtuosic figuration fills time evenly.
Recitative fills time unevenly, with rhetorical weight on
specific moments.

### 2.3 Panel Grammar

**Toccata.** Strictly alternating: free-strict-free-strict-free.
No two panels of the same type adjacent.

**Fantasia.** The grammar is looser:

```
fantasia := panel+
panel    := free | strict | recitative | dissolve
```

Rules:
- Must begin with a free or recitative panel.
- Must end with either a strict panel or a free panel
  (coda-like flourish after the final strict section).
- Two free panels may be adjacent if they differ in texture
  (e.g., virtuosic followed by recitative).
- A `dissolve` panel begins strict and gradually abandons
  counterpoint — the fugal texture fragments into free
  figuration. This is unique to the fantasia.
- Minimum: 3 panels. No fixed maximum.

The dissolve panel is architecturally significant. It is a
single region that transitions from strict to free within its
span. The renderer would need to interpolate between
contrapuntal and free generation — applying counterpoint rules
at the start, progressively relaxing them, and ending in free
writing. This is the hardest panel type to implement.

### 2.4 Tension Model

**Toccata.** Free panels have high rhetorical energy but low
harmonic tension. Strict panels build internal tension. The
overall envelope still rises to a climax.

**Fantasia.** Free panels carry *harmonic* tension — they move
to remote keys, sustain dissonances, refuse to resolve. Strict
panels carry *structural* tension — contrapuntal complexity
builds. The two tension types are independent:

```
Harmonic tension:    low → high → very high → release
Structural tension:  low → moderate → high → moderate → low
```

The climax of a fantasia is often the moment of maximum
harmonic remoteness (the furthest key from home), not the
moment of maximum contrapuntal complexity. The strict fugue
that follows is the *resolution*, not the climax. This inverts
the imitative model, where the climax is the most complex
treatment (stretto).

**Required change.** The arc model needs two independent
tension dimensions: harmonic_tension and structural_tension.
The transfer functions (textural density, rhythmic activity,
register, motivic integration) would draw from both, with
weights that differ by panel type. Free panels are driven
primarily by harmonic_tension. Strict panels are driven
primarily by structural_tension.

### 2.5 Surprise Density

A fantasia deploys more surprises per bar than any other genre.
From the definitions.md surprise vocabulary:

| Surprise | Toccata frequency | Fantasia frequency |
|----------|------------------|-------------------|
| `deceptive_cadence` | Rare (1-2 per piece) | Frequent (at panel boundaries) |
| `evaded_cadence` | Rare | Common (especially in recitative) |
| `registral_displacement` | Occasional | Frequent (dramatic leaps in recitative) |
| `sequence_break` | Rare | Common (sequences that refuse to complete) |
| `subito_forte` / `subito_piano` | Occasional | Defining feature |
| `hemiola` | Rare | Occasional |

The genre YAML needs a `surprise_budget` that allocates a
higher density of surprises to the fantasia than to other
genres. The planner distributes these across panels, with
higher concentration in free and recitative panels.

---

## 3. New Machinery Beyond Toccata

The toccata requires five new components (see toccata_notes.md
§5). The fantasia requires everything the toccata needs, plus:

| Component | Description | Effort |
|-----------|-------------|--------|
| **Chromatic harmonic planner** | Generates non-diatonic progressions: chromatic mediants, enharmonic pivots, diminished chains, Neapolitan relationships. Must navigate to remote keys and back. | Major — this is a research problem. |
| **Recitative generator** | Produces irregular-rhythm declamation over sustained harmony. Needs fermata placement, rhetorical pacing, dramatic pause logic. | Moderate new code. |
| **Dissolve panel renderer** | Interpolates between strict and free generation within a single panel. Counterpoint rules progressively relax. | Hard — rule interpolation is novel. |
| **Dual tension model** | Independent harmonic_tension and structural_tension dimensions with per-panel-type weighting. | Extension of arc_planner. |
| **Surprise allocator** | Distributes surprise events across panels according to genre budget and local tension. | Moderate — mostly planning logic. |
| **Relaxed panel grammar** | Parser/validator for the fantasia's looser sequencing rules. Adjacent free panels, dissolve panels. | Small. |

### 3.1 The Chromatic Harmonic Planner — Detail

This is the single hardest component. The diatonic key planner
works by walking the circle of fifths: dominant, subdominant,
relative. Every destination is closely related to the origin.
The chromatic planner must reach remote keys convincingly.

**Chromatic mediant relationships.** From C major, the chromatic
mediants are Ab major, A major, Eb major, E major. Each shares
one common tone with C major. The common tone is the pivot —
the voice that sustains while the other voices move by semitone.
This is the fundamental mechanism: one voice holds, the others
shift chromatically.

**Enharmonic pivot.** A diminished seventh chord (e.g., B-D-F-Ab)
can resolve to four different keys depending on which note is
reinterpreted. This gives access to keys a tritone apart — the
most remote relationship. Bach uses this in BWV 903 to leap
from D minor to Ab major.

**Return mechanisms.** Getting to a remote key is easy. Getting
back convincingly is the hard part. Standard returns:
- Circle of fifths: walk back through dominants (Ab → Eb → Bb
  → F → C). Long but reliable.
- Enharmonic shortcut: reinterpret a chord to pivot directly
  home. Dramatic but risks sounding arbitrary.
- Sequential descent: a chromatic sequence that descends by
  semitone until arriving at the dominant of home. Smooth but
  requires careful voice-leading.

The planner would need a graph of key relationships (diatonic +
chromatic mediant + enharmonic) with edge weights representing
"strangeness." The path from home to remote and back would be
planned as a weighted graph traversal, with constraints on
maximum remoteness and minimum return smoothness.

**This is genuinely difficult.** Generating chromatic
progressions that sound intentional rather than random is a
problem that challenges trained composers. A rule-based approach
would need a curated vocabulary of chromatic moves (each with
voice-leading implications) rather than a free graph search.
The vocabulary would be data (A003) in a YAML file.

### 3.2 The Recitative Generator — Detail

A recitative passage has:

- **Declaiming voice.** One voice carries the melodic line in
  irregular rhythm. Long notes on important harmonies, short
  bursts of figuration between them. The rhythm follows
  rhetorical emphasis, not metrical pulse.

- **Sustaining voice(s).** The other voice(s) hold chords or
  arpeggiate slowly beneath the declaiming voice. Chord
  changes align with the declaiming voice's strong notes.

- **Fermata points.** 2-4 per recitative panel. A fermata
  suspends the pulse entirely — the listener waits. Fermatas
  typically fall on dissonant or remote harmonies, heightening
  the sense of searching.

- **Phrase asymmetry.** No two phrases are the same length.
  A typical recitative passage might have phrases of 3, 5, 2,
  7, and 4 beats. This irregularity is the defining rhythmic
  feature.

The generator would take a harmonic spine (from the chromatic
planner) and distribute it across irregular phrases. Each phrase
gets one or two chord changes. The declaiming voice elaborates
the chord tones with passing notes and neighbour notes. The
sustaining voice holds or arpeggates.

This is implementable — it's simpler than the episode solver
because there are no contrapuntal constraints to satisfy. The
main challenge is making the irregular phrasing sound rhetorical
rather than random.

---

## 4. Genre YAML Sketch

```yaml
name:                fantasia
composition_model:   sectional
default_affect:      Sehnsucht
metre:               [4, 4]
voice_count:         2
scope:               extended
opening_degree:      1
harmonic_rhythm:     beat
codetta:             none
opening_octave:      4
answer_interval:     5
exordium:            null

# Panel grammar is looser than toccata.
panel_grammar:       fantasia     # allows adjacent free, dissolve
panel_sequence:      [free, strict, recitative, strict, dissolve, free]
panel_proportions:   [0.12, 0.25, 0.10, 0.28, 0.13, 0.12]
max_panels:          11

strict_panel:
  subject_length_bars: [2, 4]
  inversion_distances: [7]
  stretto:             optional
  archetype_bias:      [compound, chromatic, triadic]

free_panel:
  texture:             [virtuosic_solo, recitative]
  figuration:          [scales, arpeggios, broken_chords, pedal_flourish]
  harmonic_freedom:    chromatic
  harmonic_rhythm:     beat
  cadential_weight:    heavy

recitative_panel:
  declaiming_voice:    0           # soprano declaims
  fermata_density:     [2, 4]      # fermatas per panel
  phrase_length_range: [2, 8]      # beats, irregular
  harmonic_freedom:    chromatic

dissolve_panel:
  strict_fraction:     [0.5, 0.7]  # proportion that is strict
  dissolution_rate:    gradual      # gradual | sudden

harmonic_planner:    chromatic      # chromatic | diatonic
max_remoteness:      4              # max circle-of-fifths distance from home
surprise_budget:     high           # high | moderate | low

panel_keys_major:    [I, V, bVI, iii, I, I]
panel_keys_minor:    [i, III, VI, iv, i, i]

# instrument_profile retired (2026-07-10): a genre authors no instrument
# profile; physical leap + breath come from the instrument YAML.
```

---

## 5. Implementation Sequencing

The fantasia depends on the toccata. Build order:

```
1. Toccata: sectional template + free panel generator +
   per-panel subjects + panel tension model + panel key journey

2. Fantasia: chromatic harmonic planner + recitative generator +
   dissolve renderer + dual tension model + surprise allocator +
   relaxed panel grammar
```

The toccata proves the sectional architecture. The fantasia
extends it. Attempting the fantasia without the toccata
foundation would mean building everything at once.

Within the fantasia's own components, the sequencing is:

```
2a. Chromatic harmonic planner (foundation — everything else
    depends on having a harmonic spine)
2b. Recitative generator (depends on 2a for harmonic spine)
2c. Relaxed panel grammar (small, independent)
2d. Dual tension model (extension of arc_planner)
2e. Surprise allocator (depends on 2d for tension values)
2f. Dissolve renderer (hardest — do last, after strict and
    free rendering are both solid)
```

---

## 6. Risk Assessment

| Risk | Severity | Mitigation |
|------|----------|------------|
| Chromatic planner produces random-sounding progressions | High | Curated vocabulary of chromatic moves as YAML data, not free graph search. Each move has voice-leading implications attached. |
| Recitative rhythm sounds mechanical, not rhetorical | Medium | Study phrase-length distributions in BWV 903. Use weighted random with bias toward prime-number beat counts (3, 5, 7) to avoid metric regularity. |
| Dissolve panel has audible seam between strict and free | High | Define 3-4 intermediate rule sets (full rules → no parallels check → no independence check → free). Crossfade between them over 2-3 bars. |
| Surprise allocator over-applies, destroying the norm that makes surprises surprising (Principle 8) | Medium | Hard cap: no more than 1 surprise per 4 bars. Minimum spacing constraint between surprise events. |
| Dual tension model overcomplicates the arc | Low | Keep harmonic_tension and structural_tension as two floats on the arc. Transfer functions take a weighted sum. Weights are per-panel-type data in genre YAML. |

---

## 7. What This Tells Us About the Architecture

The fantasia is the acid test. If the architecture's claim to
genre-agnosticism holds, then:

- FormalPlan / FormalRegion / SectionSpec should work without
  modification.
- The rendering loop should iterate identically.
- The formal template mechanism (planner_architecture.md §9)
  should dispatch to fantasia generators without special cases.
- Laws apply within strict panels, are suspended in free panels,
  and interpolate in dissolve panels.

The new components (chromatic planner, recitative generator,
dissolve renderer) are *generators*, not architectural changes.
They plug into the existing dispatch mechanism. If implementing
them requires modifying FormalPlan or the rendering loop, that
is a signal that the architecture has a gap — not that the
fantasia is special.

The one genuine architectural extension is the dual tension
model. The current arc has one tension dimension. The fantasia
needs two. This is a change to `DramaturgicArc`, which is a
planner-level data type. It should be designed now, even if the
fantasia is years away, because retrofitting a second tension
dimension into an arc that only knows one is harder than
designing for two from the start.

---

*End of fantasia design notes.*
