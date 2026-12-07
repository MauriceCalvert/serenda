# Axes — The Genre Parameter Model

**Tier 1, Normative.** The axes describe how a genre is parameterised. They say which decisions are independent, which values are presets, and where each decision belongs. The agreed model includes both the paths already built and the target for their unification. Vocabulary owns the terms and Definitions owns the encodings and accepted values.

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
| **metre** | Metric | the temporal grid |
| **tonality** | Tonal | mode, key trajectory |
| **counterpoint** | Textural | how the voices relate |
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
| anacrusis | scalar | fraction or none | model only — the entrance-breath impl was excised 2026-08-19 (unjustified: corpus subjects state on the downbeat) |

There is deliberately no `gait` axis: it was proposed, measured three times and
excised — §3a records why, and what carries the dance accent tell instead.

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
| lead | scalar | a part (its formation index) · equal — never "upper"/"lower": a part is not a pitch rank (the parts ruling, 2026-09-28) | Lead Voice |

### surface  — per voice, all distributions (§6)
| Axis | Class | Values | Defined today |
|---|---|---|---|
| idiom | distribution | the live `VALID_IDIOMS` | Idiom |
| archetype-bias | distribution | scalar · triadic · chromatic · compound · sequence | `VALID_ARCHETYPES` |
| density | curve | notes-per-bar (rising = animation) | the genre's `base_subdivision` grain, counted by `planner.tempo` (the affect's `notes_per_bar` was retired 2026-09-21, #0440) |
| surface-rhythm | distribution | even · dotted · syncopated · mixed | `rhythmic_archetype` |
| contour | distribution | arch · ascending · descending · mixed | unassigned today: the affect `contour` key left the brief 2026-09-21 (#0440); the value set is `definitions.md` § *Contours* |

## 3a · gait — EXCISED (operator ruling 2026-07-31)

**There is no `gait` axis.** It was proposed, measured three times over eleven
months of corpus work, never produced a convincing result, and was removed —
section, axis row, closed set, measurement and all. This section is the record of
why, kept so the same axis is not proposed a fourth time.

### What it was for

`src/common/dance_readme.md` states dance identity as three things: **metre**,
**upbeat**, and the **rhythmic fingerprint / accent tell**. The first two are
axes (`metre`, `anacrusis`); the third was not, so the genre model could not tell
a **sarabande** from a **minuet** — both 3/4, both no upbeat, differing only in
that the sarabande's weight sits on **beat 2** and the minuet's is an even tread.
`gait` was to be that third axis: a distribution over a closed set (`downbeat`,
`second_beat`, `third_beat`, `half_bar`, `compound_lilt`, `hemiola_flicker`).

### The three attempts, and what each returned

1. **As first written, the measurement failed**, and this section blamed the
   corpus: with `tVoice` empty the profile aggregated every track, so bass and
   inner parts flooded the count. Gait was recorded as *blocked on voice
   separation*.
2. **Phase 3 was built to unblock it** (2026-07-28): `voice_separate` over the
   ruled `track_mono` method, run corpus-wide — 5,298 lines from 6,451 streams,
   certify green. Measured against gait, the tell got **worse**, monotonically:
   beat-2 votes fell 4/12 → 1/8 → 0/8 as the reading narrowed from all notes to
   claimed lines. `staggered_share` refuses a stream when a pitch sounds across
   another onset, which is the definition of a held note under moving parts —
   i.e. the sarabande tell itself. Phase 3 was discarded and the whole voice
   surface excised (`canonical_corpus_spec.md` §4a).
3. **The diagnosis was corrected** (finding 0209): the blocker was the statistic,
   not `tVoice` — normalise per piece, and read only `durationDoubt = 0`. That
   returned sarabande 0.360/**0.391**/0.249 against minuet 0.406/0.290/0.304, a
   separation of 0.101 with a clear beat-2 peak, and this section was rewritten as
   SATISFIED.
4. **Re-measured on `canonical.db`** (2026-07-31, finding 0224), the figures did
   not hold. Three readings, each written to this section's own recipe:

   | reading | sarabande | menuet | beat-2 separation |
   |---|---|---|---|
   | every actuator, bucketed by beat span | 0.364/0.322/0.314 | 0.386/0.310/0.305 | 0.012 |
   | every actuator, on-beat attacks only | 0.391/0.312/0.297 | 0.391/0.305/0.303 | 0.007 |
   | upper actuator only ("one part") | 0.351/0.342/0.307 | 0.394/0.306/0.300 | 0.036 |

   The direction survives under all three. Nothing else does: the best separation
   is **0.036**, and under every reading the sarabande aggregate peaks on beat
   **1**, not beat 2. Per-movement, 10 of 29 sarabandes peak on beat 2 against 2
   of 21 menuets — the sturdier statistic, and still not a classifier.

### Why excised rather than kept and weakened

- **It cannot do the job it was invented for.** An axis is a parameter of a
  *piece*. This one was only ever readable as a population aggregate — the
  per-movement majority favours beat 1 in *both* dances — so it could never have
  told one sarabande from one minuet, which is the whole reason it was proposed.
- **Defined-but-unusable is the `tVoice` mistake again.** The argument that
  retired the voice surface applies here verbatim: an empty socket invites the
  next analyst to read it, and a caveat in prose is a weaker guard than the axis
  not existing. That reasoning cost a corpus-wide build to learn once already.
- **The distinction is already carried, authored.** `dance_readme.md`'s accent-tell
  column states the sarabande's beat-2 weight in words, and the periodic/gait
  renderers realise it. It never needed to be mined to be true.

### What replaces it (operator ruling 2026-07-31)

The accent tell stays an **authored per-dance property**, not a measured axis:
hand-written in `src/common/dance_readme.md`, ear-gated, and realised by
`src/gait/*.py` (the dance surface, renamed from `figuration/gait_renderer*.py` at T12 when the
budget figure engine that shared its package was excised). Where a dance needs its accent
built rather than described, that is the dance-overlay debt already tracked on
`data/genres/sarabande.yaml` and finding #0134 — a preset, per §5's
presets-not-axes rule, not a parameter.

### Entry condition for ever re-opening this

A measurement showing the accent tell separates the dances **per piece**, not as a
population aggregate. Three attempts have produced a population statistic; none has
produced a classifier. "It ought to be measurable" is not the entry condition — that
claim has been made three times and been wrong three times.

## 4 · Tension — the mandatory arc (a curve objective, not an axis)

Tension is **mandatory**, and it is the project's central unsolved problem:
pieces are audibly flat. It is **not an axis you set** — it is the **arc
objective** the other axes are driven toward. It is already modelled:
`DramaturgicArc` (grammar.md) carries `climax_bar`, `tension_curve`,
`register_apex` (per voice). The `ontology.md` causal chain already makes it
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
- **treatment** — the Voice-Expansion values (statement, stretto, inversion,
  fragmentation, mirror_stretto; the 26 of the 2026-07 tally were pruned to these
  on 2026-09-15) are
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

The **counterpoint** and **surface** dimensions are stated **per voice** (a voice
is its role and its pair(s), keyed by body topology — `vocabulary.md` §4; the
count is the genre's — fixed (`voice_count`) or declared (`voice_counts`, N then the consort's part count) over
{1, 2, 3, 4} — §6/§8 below, with
continuo the sanctioned 3-voice texture). Each voice carries its own source/offset/transform
and its own idiom/rhythm/contour/density distributions. The voices are **not
independent**: they are bound by a **coordination constraint** — per-pair
invertible counterpoint keyed by body topology (L004/R014), complementary /
dovetailed rhythm, harmonic fit. Per-voice freedom **plus** between-voice
coordination across every adjacent pair; neither alone. (No per-voice
function-role label carries this — a voice recedes by *behaving* as support, not
by wearing a tag; #0113 is a refuted mechanism, `planner_authority_rejected.md`.)

The **number** of voices — `voice_count` — is a genre-level structural **scalar**
that *sizes* this per-voice vector: it is fixed in the genre YAML (`voice_count`) or
chosen from the genre's `voice_counts` by the consort's part count, and validated to
{1, 2, 3, 4} (`brief_resolver_genre`), known **before** the planner draws (the
exordium recipe, entry planner, and staff assignment all key on it). It is **not a
genre axis** (§8): it is the *arity* of the counterpoint and surface dimensions,
not a coordinate within any of the five, and none of §2's four axis type-classes
(each a drawn / shaped value) describes a count. This is the genre-parameter sense
of "axis" only; it does not touch `vocabulary.md` §4's separate sense in which a
voice *is* the one orthogonal (decomposition) axis.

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
| codetta | folds into cadence-architecture (the `codetta` knob itself was retired 2026-09-15, #0375) |
| chromaticism | folds into tension-source (the `chromatic` idiom was retired 2026-09-15, #0375) |
| subject_length_bars | material |
| subject_modulates | modulation-plan |
| tension | the arc objective (§4) |
| humanisation | performance layer (past the engraving boundary) |

**`voice_count` is deliberately not a genre axis** — recorded here so the omission
is a decision, not a silence (R2.2, `docs/Tier3_Design/nvoice_readiness.md`). It is
the *arity* of the per-voice counterpoint and surface dimensions (§6): a
genre-level structural scalar, validated to {1, 2, 3, 4} before any axis is drawn, not a coordinate within the
five dimensions. Making it an axis would wrongly license reading it as a drawable genre knob — the exact move
#0151 warns against (voice count *amplifies* a per-line deficiency; it is not a free dial). The voice-count ruling
(2026-09-28, `nvoice_parts.md` §2.5; built at KB3.4): a genre either FIXES one count where the count is its identity
(a sinfonia is `voice_count: 3`) or DECLARES the counts it admits (`voice_counts: [2, 3]`, the keyboard prelude), and
then N is the chosen CONSORT's part count, validated against the list — never drawn, never a brief's or a flag's. Its
per-formation keys (`texture`, `register_slice`, `metre_exclude`) are written as maps keyed by formation. Nothing
draws 2-vs-3 within a piece, or across seeds.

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

- `gait` was **not blocked** on voice separation — that diagnosis was wrong, and
  correcting it is what finding 0209 established. The axis was nonetheless
  **EXCISED on 2026-07-31** after a third measurement returned a 0.036 aggregate
  separation with the sarabande peaking on the wrong beat: not blocked, just not
  convincing. See §3a for the full record and the entry condition for reopening it.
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
  the encoding's voice count, `voice_stamp` and phase 3 were then **excised entirely** (operator
  ruling 2026-07-29, `canonical_corpus_spec.md` §4a) — superseding the interim "the
  table stays defined and empty", because an empty socket still invites filtering on
  "proper lines", which is the move that measurably made every answer worse. Spec §4's
  actuator-vs-inference distinction survives as prose and is what the removal enforces.
  **The read unit for every axis on this page is the ACTUATOR** (`tNote.actuator`).

Whatever remains blocked is a build gap in the corpus, not a defect in this model —
and it is carried by a finding rather than by this footer (D014).
