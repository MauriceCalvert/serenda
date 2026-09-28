# Ontology

This document defines the layered architecture of baroque composition.
All terminology is defined in vocabulary.md (the canonical dictionary of terms); numeric / encoding conventions and permitted values are in definitions.md.

---

## The Six Layers

Baroque composition operates on six simultaneous layers. They are not
a containment hierarchy — a schema may start mid-phrase, a cadence may
span a phrase boundary, a subject entry may cut across a schema.

### Layer 1: Rhetorical

| Aspect | Value |
|--------|-------|
| Units | Rhetorical sections (exordium, narratio, confutatio, confirmatio, peroratio) |
| Governs | Large-scale trajectory, pacing, climax placement |
| Why | Music is persuasion; structure mirrors oratory |
| Sources | Mattheson (*Der vollkommene Capellmeister*, 1739) |

| Section | Function | Musical realisation |
|---------|----------|---------------------|
| Exordium | Capture attention | Present subject, establish tonic |
| Narratio | Lay out material | Explore, modulate to dominant/relative |
| Confutatio | Create tension | Intensify, destabilise, remote keys |
| Confirmatio | Prove the thesis | Return, stretto, learned devices |
| Peroratio | Conclude | Strong cadence, tonic confirmation |

### Layer 2: Tonal

| Aspect | Value |
|--------|-------|
| Units | Key, key areas, cadences |
| Governs | Where harmony goes |
| Why | Tension and release; the listener feels the journey away from and back to home |
| Sources | Riepel, Koch, all sources implicitly |

Key distinctions: a piece has one **key** (home tonic, set once) but
visits multiple **key areas** (confirmed by cadence). All other keys
are heard relative to the home key.

Constraints: major → first goal must be V; minor → first goal
typically III; the piece must close the home key with a genuine,
distinctly audible cadence — the cadence type is free (the exact
final-cadence rule is owned by laws.md D017).

### Layer 3: Schematic

| Aspect | Value |
|--------|-------|
| Units | Schema instances (fonte, monte, prinner, romanesca, etc.) |
| Governs | How voices move together between structural points |
| Why | Schemas are proven voice-leading solutions |
| Sources | Gjerdingen (*Music in the Galant Style*), partimento tradition |

Schemas have soprano/bass degree skeletons, typical tonal effect,
preferred predecessor/successor schemas, and characteristic duration.

**Schemas are validation patterns, not generative templates.**

### Layer 4: Metric

| Aspect | Value |
|--------|-------|
| Units | Bars, beats, phrases |
| Governs | Alignment and proportions |
| Why | Breath and proportion |
| Sources | Koch (*Introductory Essay*), Riepel |

Key distinctions: a **phrase** terminates at a cadence or caesura
(Koch's *Ruhepunct des Geistes*); its length is a consequence, not
a definition. 4-bar phrases are normative; extensions are marked.

### Layer 5: Thematic

| Aspect | Value |
|--------|-------|
| Units | Subject, counter-subject, motifs |
| Governs | Material identity |
| Why | Without thematic identity the piece has no face |
| Sources | Marpurg (fugue), common practice |

The **subject** is the primary identity — what you would hum. A
**motif** is the smallest melodic unit; subjects contain motifs.

The subject is engineered: it must permit tonal answer at the fifth,
survive inversion, allow sequential treatment, and fit the opening
schema's harmonic implications.

### Layer 6: Textural

| Aspect | Value |
|--------|-------|
| Units | Voices, and how they relate (the counterpoint axes) |
| Governs | Who does what, how voices relate |
| Why | Rhetoric: imitation = learned/serious; homophony = direct/emphatic |
| Sources | Fux (counterpoint), common practice |

Key distinctions: **voice** = horizontal melodic strand, and in the
engine a voice IS a **part** = one line bound to one actuator, an
instrument or one hand (vocabulary.md §4-§5, the parts ruling of
2026-09-28); a **body** = one performer, who may play several parts (a
keyboard's two hands). The orchestral sense of "part" (everything one
performer plays) is a body's parts. A **treatment** does not rename to `transform`
— it **decomposes** (axes.md §5, finding 0188): a treatment is a
**preset** over the five counterpoint axes (material-source ·
time-offset · pitch-offset · follower-transform · lead), and the
note-altering part is the **follower-transform** axis (the
vocabulary.md §7 `transform` primitive).

---

## The Causal Chain

Layers are not independent. Each answers "why" by pointing to the
layer above:

```
Affect (emotional intent)
    ↓ implies
Rhetorical trajectory (how to structure the argument)
    ↓ implies
Tonal goals (where the harmonic tension points are)
    ↓ achieved by
Schema selection (which voice-leading patterns reach those goals)
    ↓ constrained by
Thematic deployment (subject must fit schema, appear at right moments)
    ↓ realised within
Metric structure (phrases, bars, beats)
    ↓ coloured by
Textural choices (who plays what, how voices relate)
    ↓ produces
Notes
```

This is the order of decision-making, not containment. Higher layers
constrain lower layers. Lower layers realise higher layers.

---

## Source Hierarchy

When sources conflict, apply this precedence:

1. **Counterpoint (Fux)** — always applies, never overridden
2. **Phrase structure (Koch)** — phrase boundaries, caesuras, proportions
3. **Schema (Gjerdingen)** — where a schema is active
4. **Genre conventions** — where genre is specified

More specific rules override more general, but counterpoint is never
overridden. If after all sources there is still no guidance, the
choice is free (but counterpoint still applies).

---

*This document is normative. All implementation must trace to these
layers and their relationships.*
