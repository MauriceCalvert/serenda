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
| gait | distribution | **where the metric weight falls in the bar** — the 6 values of §3a | `src/common/dance_readme.md`; the periodic/gait renderers |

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

## 3a · gait — the rhythmic axis, and its closed set

**Why it exists.** `src/common/dance_readme.md` (the project's dance reference)
states dance identity as three things: **metre**, **upbeat**, and the **rhythmic
fingerprint / accent tell**. The first two are already axes (`metre`,
`anacrusis`); the third had no axis, so the model could not tell a **sarabande**
from a **minuet** — both 3/4, both no upbeat, differing only in that the
sarabande's weight sits on **beat 2** and the minuet's is an even tread. Every
dance preset in `data/genres/` compiles to "the periodic gait in <metre>", which
is exactly the collapse this axis repairs.

**What it is not.** Gait is *where the weight falls*, not *what the notes are*.
The durational cell (even · dotted · syncopated · mixed) is the existing
`surface-rhythm` axis and is not duplicated here; the two combine (a siciliano is
`compound_lilt` gait × dotted surface-rhythm).

**Closed set** (grounded in `dance_readme.md`; the exemplar is the discriminator,
not an exhaustive membership list):

| Value | The weight | Exemplars |
|---|---|---|
| `downbeat` | beat 1, plain tread; other beats unmarked | minuet, allemande, rigaudon |
| `second_beat` | beat 2 held/stressed — the beat-2 weight *is* the dance | sarabande, chaconne |
| `third_beat` | displaced, phrases cadence on the weak final beat | polonaise |
| `half_bar` | the bar splits into two equal weighted halves; phrases begin and end mid-bar | gavotte, alla-breve duple |
| `compound_lilt` | weight on the dotted-beat groups, long-short inside each | siciliano, gigue, forlane, loure |
| `hemiola_flicker` | the grouping flickers 3/2 ↔ 6/4, especially into cadences | courante (Fr), hornpipe |

**Class: distribution** (§2) — a weighted vector, because gait is *scheduled*,
not fixed: the hemiola flicker of a courante appears at cadences and nowhere
else, and a minuet that never leaves `downbeat` is the mechanical tread the
operator's ear rejects. A piece therefore carries a gait *distribution over
spans*, drawn in the planner and rendered deterministically.

**Measurement (falsifiable, and SATISFIED — corrected 2026-07-28).** The realised
gait of a line is the per-beat-position profile of (a) attack count and (b)
agogic length — mean sounding length — over the bar, read on **one part**: a
`(track, channel)` stream, taking the top note of each chord.
**This section's earlier claim — that the measurement fails and is blocked on voice
separation — is REFUTED by measurement (2026-07-28, finding 0209).** It fails as
first written; it succeeds with two corrections, neither of which involves voices.

- **Attack count is not the discriminator.** Sarabandes show 37/31/32% of attacks
  on beats 1/2/3 and minuets 37/33/30% — flat, and flat again on separated lines.
  The tell is **agogic and anti-correlated with attack count**: beat 1 takes more,
  shorter attacks; beat 2 takes fewer, longer ones. Clause (a) is diagnostic
  colour, never the test.
- **Normalise per encoding, and read only `durationDoubt = 0`.** Pooling raw mean
  lengths lets one long-note piece outvote ten others; and `Duration` is recovered
  from the IOI along a `(track, channel)` stream, so a held note under a moving line
  in the same stream carries a truncated value — which `durationDoubt = 1` names
  exactly. A sarabande's beat-2 weight *is* a held note under moving parts, so the
  doubtful population is precisely what destroys the tell.

Normalised beat weight, doubt-free, over the 3/4 canonical encodings: **sarabande
0.360/0.391/0.249** (n=11) against **minuet 0.406/0.290/0.304** (n=15). The raw gate
— an estimator belonging to the note rather than the stream — gives 0.359/0.392/0.248
and 0.410/0.288/0.302, agreeing to three decimals. The beat-2 weight is real, it is
in score-derived grid-aligned files (all 30 are `grid_class = coarse`), and **no voice
separation is needed to see it**: "agogic" here is the notated length, a half note
against a quarter, which a quantised score preserves exactly.

Two limits, stated so nobody over-reads this. The discriminator is the **aggregate**
weight, not a per-movement verdict — the per-piece majority vote still favours beat 1
in both dances (sarabande 7:3:1, minuet 14:0:1), so a gait classifier here is a
population measure or it needs a far larger sample. And voice separation makes the
profile **worse**, not better: a corpus-wide `track_mono` pass was built, measured and
written off the same day, because a filter that claims only streams which never
sustain refuses exactly the streams carrying the tell (beat-2 votes fell from 4 of 12
to 0 of 8 on its lines). The corpus therefore **has no voice surface at all** — `tVoice`,
`tNote.voice` and `tEncoding.voices` were excised 2026-07-29 (`canonical_corpus_spec.md`
§4a), so the stream is not the fallback reading here, it is the only one.

The recipe above — clause (b), normalised per encoding, doubt-free, aggregated — is
the gate; finding 0209 carries the test that guards it.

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

## 9 · Drift — resolved 2026-07-28

Doc drift is a defect. All three items are closed; each is recorded with what was
checked, so a later reader can falsify the claim rather than trust it.

- ~~`ontology.md` Layer 6 names the textural unit "treatment / transformation"~~ —
  **RECONCILED.** Layer 6 now states the decomposition outright ("a treatment does
  not rename to `transform` — it **decomposes**… a preset over the five
  counterpoint axes"), citing §5 and finding 0188. Verified in place.
- ~~`definitions.md` *Voice Expansion* retained "as-is" pending A002~~ —
  **RECONCILED.** Its *Voice Generation Concepts* block opens with a Term-deferral
  note pointing at this file's §5: the treatment table is explicitly the **preset**
  layer, *Expansion Parameters* the **axis** layer, and the retained names are
  marked as "the values the code accepts today". Verified in place.
- ~~`DramaturgicArc` exists but is not realised audibly~~ — **ESCALATED to finding
  0207** (`dramaturgic-arc-planned-but-inaudible`, severity high). D014 forbids
  parking an unresolved problem in prose with no escalation reference; a build gap
  belongs in the findings queue, not in a Tier-1 doc's footer. §4 keeps the design;
  0207 carries the work and its acceptance gate.

**Corrected 2026-07-28 — this file's "blocked on voice separation" claim was measured
and is retracted (finding 0209):**

- `gait` is **not blocked**. §3a's measurement works today on `(track, channel)`
  streams, once normalised per piece and read doubt-free.
- `contour`, `archetype-bias` and `surface-rhythm` are **not blocked**. Measured over
  all 5,049 streams of the canonical encodings, a stream's top-note interval sequence
  is as line-like when it sustains as when it does not (step share 0.56–0.60, zigzag
  0.56–0.58 across every overlap bucket). The refusal criterion fires on *sustain*,
  not on interleaving, and a melody over a held inner note still reads as a melody.
- The imitation-based **counterpoint** axes (`material-source`, `time-offset`,
  `follower-transform`) are **not blocked**. Shared interval 6-grams between streams
  separate fugues from dances 84% to 35%; the same reading on separated lines is worse
  on both sides.
- **Still unmeasured:** `idiom`, per-voice `density`, `lead`, `pitch-offset`. Nothing
  says they need separation; nothing says they do not. **Measure before asserting** —
  that assertion has already been made and been false.
- The corpus has **no voice surface**. A corpus-wide `track_mono` pass was built,
  measured against all three families above, degraded every one, and was written off
  the same day (operator ruling 2026-07-28). `tVoice`, `tNote.voice`,
  `tEncoding.voices`, `voice_stamp` and phase 3 were then **excised entirely** (operator
  ruling 2026-07-29, `canonical_corpus_spec.md` §4a) — superseding the interim "the
  table stays defined and empty", because an empty socket still invites filtering on
  "proper lines", which is the move that measurably made every answer worse. Spec §4's
  actuator-vs-inference distinction survives as prose and is what the removal enforces.
  **The read unit for every axis on this page is the `(track, channel)` stream.**

Whatever remains blocked is a build gap in the corpus, not a defect in this model —
and it is carried by a finding rather than by this footer (D014).
