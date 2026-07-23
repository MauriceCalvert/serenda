# Axes — The Genre Parameter Model

**Tier 1, Normative.** **[target]** — the agreed design model as of 2026-07-23.
Parts are realised today (scattered across the files below); parts are the
unification target. On any **term** dispute `vocabulary.md` wins; for **encodings
and the values the code accepts today** `definitions.md` wins. This file governs
**how a genre is parameterised**: the axes, their types, and which named things
are presets rather than axes.

This is not new machinery. It **consolidates** a parameterisation that already
lives, unconsolidated, across three Tier-1 files:

- `ontology.md` — the six causal layers. This file's **dimensions** are those
  layers seen as parameter spaces.
- `definitions.md` — *Voice Generation Concepts* (Passage Function · Voice
  Expansion · Expansion Parameters · Lead Voice), the *Idiom* vocabulary,
  *Surprises*.
- `grammar.md` — `ResolvedBrief` (today's flat, un-typed axis vector) and
  `DramaturgicArc` (the tension curve).

---

## 1 · The frame

A **genre** is a point in a space of ≈20 **axes** grouped into **5 dimensions**.

- **Identity** is the *correlated signature* across all five — never any single
  axis. Two genres that share a texture still differ on the rest.
- **Flexibility**: every point is reachable by **one engine over a universal
  device library**. An invention can figurate because figuration is a value its
  surface distribution may carry, not a rival engine. No per-genre code branch
  (A002).
- **Presets** (occasion, affect, form, the treatment names) are **labels over
  the axes**, not axes (§5).

The five dimensions are four of `ontology.md`'s six layers as parameter spaces,
plus surface:

| Dimension | ontology.md layer | Governs |
|---|---|---|
| **rhetoric** | Rhetorical | the argument over time — opening, development, punctuation, length |
| **metre** | Metric | the temporal grid, gait |
| **tonality** | Tonal | mode, key trajectory |
| **counterpoint** | Textural | how the two voices relate |
| **surface** | (Textural → Notes) | the note-level manner, per voice |

`ontology.md`'s **Thematic** layer is the **material** — the operand of `figure`
/ `transform` (`vocabulary.md` §7). Genres *shape* material, but the material is
not a genre axis. The **Schematic** layer (schemas) is a **validation** layer,
not a generative axis.

## 2 · The four axis type-classes

An axis is not a uniform thing. Every axis is exactly one of:

| Class | Is | Drawn / shaped | Examples |
|---|---|---|---|
| **scalar** | one value per piece | fixed | metre, tempo, mode, length |
| **probability** | a 0..1 likelihood | sampled in planner | stretto, material-source bias |
| **distribution** | a weighted vector over a value set — **per voice** for surface — scheduled across the piece | sampled in planner | idiom, surface-rhythm, follower-transform |
| **curve** | a trajectory over time | shaped toward a target | tension (the arc), density, harmonic-rhythm |

Distributions and probabilities are drawn in the **planner** (RNG permitted,
A005); the **executor** renders the drawn schedule deterministically. The
type-class is the planner/executor seam.

## 3 · The dimensions and their axes

"defined" points at where the field lives today.

### rhetoric
| Axis | Class | Values | Defined today |
|---|---|---|---|
| opening-gambit | scalar | exordium recipe (exposition / flourish / …) | `ResolvedBrief.exordium` |
| development-strategy | distribution | sequence · fortspinnung · fragmentation · variation · episodic · periodic | Passage Function |
| cadence-architecture | curve | where + what cadences punctuate (codetta folds in) | Cadences |
| length | scalar | bars / proportion | (was `scope`) |

### metre
| Axis | Class | Values | Defined today |
|---|---|---|---|
| metre | scalar | `[n, d]` | `ResolvedBrief.metre` |
| tempo | scalar | bpm | genre YAML |
| harmonic-rhythm | curve | bar · half_bar · beat (accelerates to cadence) | `ResolvedBrief.harmonic_rhythm` |
| anacrusis | scalar | fraction or none | genre YAML |
| gait | distribution | metric-accent / agogic profile — **† no closed set yet** | (new) |

### tonality
| Axis | Class | Values | Defined today |
|---|---|---|---|
| mode | scalar | major · minor | `ResolvedBrief.mode` |
| modulation-plan | curve | ordered key targets (home → dominant → … → home); absorbs `subject_modulates` | `subject_key_path` |

### counterpoint  — per voice (§6)
| Axis | Class | Values | Defined today |
|---|---|---|---|
| material-source | probability | subject · counter_subject · accompaniment · pedal · schema · sustained | `{voice}_source` |
| time-offset | distribution | 0 · 1/4 · 1/2 · idea-length · free  (`stretto` = short) | `{voice}_delay` |
| pitch-offset | distribution | harmony-set · fixed interval · the 5th / 8ve (was `answer_interval`) | (implicit) |
| follower-transform | distribution | none · invert · retrograde · augment · diminish · head · tail | `{voice}_transform` |
| lead | scalar | upper · lower · equal | Lead Voice |

### surface  — per voice, all distributions (§6)
| Axis | Class | Values | Defined today |
|---|---|---|---|
| idiom | distribution | the 12 `VALID_IDIOMS` | Idiom |
| archetype-bias | distribution | scalar · triadic · chromatic · compound · sequence | `VALID_ARCHETYPES` |
| density | curve | notes-per-bar (rising = animation) | `notes_per_bar` |
| surface-rhythm | distribution | even · dotted · syncopated · mixed | `rhythmic_archetype` |
| contour | distribution | arch · ascending · descending · mixed | `ResolvedBrief.contour` |

## 4 · Tension — the mandatory arc (a curve objective, not an axis)

Tension is **mandatory**, and it is the project's central unsolved problem:
pieces are audibly flat. It is **not an axis you set** — it is the **arc
objective** the other axes are driven toward. It is already modelled:
`DramaturgicArc` (grammar.md) carries `climax_bar`, `tension_curve`,
`register_apex_upper/lower`. The `ontology.md` causal chain already makes it
top-down (affect → rhetorical trajectory → tonal tension points; *confutatio* =
"create tension").

Why it is inaudible today: the curve is **planned in the trace but not realised
in the notes, and never measured back from them** — the falsifiable-but-inaudible
trap. The fix is a loop, not a knob:

1. place the climax (`climax_bar`) and define `tension_curve` (rise → release);
2. push each span's point-on-the-curve **down** as a local target;
3. drive the **carriers** to hit it, coordinated to crest together — registral
   ascent, dissonance accumulation (suspension chains), rising density,
   harmonic-rhythm acceleration, harmonic distance, dominant-pedal preparation;
4. **measure the realised curve off the rendered notes** and correct.

The carriers are existing axes (density, harmonic-rhythm, modulation-plan) plus
register (compass, `vocabulary.md` §6). Flatness is what they produce
uncoordinated. The audible *arrival* of the tonal journey (a carrier) requires
**idiomatic interior cadences** (§7).

## 5 · Presets, not axes — the central principle

> **Any named category that needs special knobs is a preset over axes we have
> not named yet.**

Applied so far, these are **presets (labels / macros), not axes**:

- **occasion** — a title + a constraint-bundle (legal forms / idioms + a genre
  preset). Emergent from where the axes land.
- **affect** — a macro expanding into mode, density, surface-rhythm, contour,
  tempo-character and the tension shape (affect tables).
- **form** — **dissolved**: it is the bundle `opening-gambit +
  development-strategy + cadence-architecture + length`. Not a separate axis
  (this supersedes `form` as a chooseable class — the A002 target).
- **treatment** — the 26 Voice-Expansion values (statement, imitation, stretto,
  inversion, melody_accompaniment, pedal_tonic, parallel_sixths, …) are
  **presets over the five counterpoint axes** (material-source, time-offset,
  pitch-offset, follower-transform, lead). `definitions.md`'s *Function Map*
  (passage-function → treatment) is a preset expansion; the *Expansion
  Parameters* are the axes.

This is the A002 one-engine unification and the resolution of **finding 0188**:
`treatment` does **not** *rename* to `transform`. It **decomposes** — the
material-altering part is the `follower-transform` axis (using the §7 `transform`
primitive); the voice-configuration part is the other four counterpoint axes; the
named treatments become presets.

## 6 · Per-voice axes and their coordination

The **counterpoint** and **surface** dimensions are stated **per voice** (soprano
+ bass — strictly 2 voices, `vocabulary.md` §4; continuo the one exception). Each
voice carries its own source/offset/transform and its own
idiom/rhythm/contour/density distributions. The two voices are **not
independent**: they are bound by a **coordination constraint** — invertible
counterpoint, complementary / dovetailed rhythm, harmonic fit. Per-voice freedom
**plus** between-voice coordination; neither alone.

## 7 · Cadence, and the boredom gate  **[open]**

- **Interior cadences are permitted, but must be idiomatic — i.e. subtle**
  (elided, light, tonicised-then-spun-through), never a heavy mid-piece halt
  (operator ruling 2026-07-23, relaxing the former no-interior-cadence rule).
  This makes the tonal-journey carrier of §4 audible. Supersedes the
  `continuous_flow` framing.
- **Boredom gate [proposed]:** two consecutive bars with **no change in any
  voice** — identical, or a real / chromatic transposition (a *diatonic*
  transposition **counts as a change**) — is an error. A **floor**, not a
  driver. To be validated against real Bach before adoption; if it fires only on
  pedals / finals it folds into the literal-repeat law, else it is dropped.

## 8 · What is NOT a genre axis

| Was | Now |
|---|---|
| occasion, affect, form | presets (§5) |
| scope | → `length` |
| opening_degree | material (the operand) |
| opening_octave | register (compass, §6 canon) |
| codetta | folds into cadence-architecture |
| chromaticism | folds into tension-source + the chromatic idiom |
| subject_length_bars | material |
| subject_modulates | modulation-plan |
| tension | the arc objective (§4) |
| humanisation | performance layer (past the engraving boundary) |

## 9 · Drift to resolve

Doc drift is a defect. This file supersedes text elsewhere; the following must be
reconciled (fix in the adopting commit, or file a finding):

- `ontology.md` Layer 6 names the textural unit "treatment / transformation" —
  now decomposed (§5).
- `definitions.md` *Voice Expansion* table is retained "as-is" pending A002 —
  this file **is** that A002 design: the table becomes the **preset** layer, the
  *Expansion Parameters* the **axis** layer.
- `DramaturgicArc` exists but is not realised audibly (§4) — a build gap, not a
  doc gap.
