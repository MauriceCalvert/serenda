# Composition Rule Synthesis

**Status: REFERENCE.** This is the single consolidated rule reference for the
engine, deduplicated and reconciled from ten Tier 6 source documents. It is a
*synthesis*, not a new design: where the sources agree it states the rule once,
with provenance; where they disagree it adopts a resolution and records the
disagreement in §7 rather than hiding it.

**Consolidated from** (each is the home of the detail this file summarises):

| Source file | Tradition / theorist | Feeds layer |
|---|---|---|
| `fux_implementation_rules.md` | Fux, *Gradus ad Parnassum* (1725) — strict species | Voice leading (§2) |
| `lester_implementation_rules.md` | Lester (1992) on Zarlino / Fux / Riepel / thoroughbass | Voice leading, harmony, form (§1–§4) |
| `counterpoint_rules.md` | CP-SAT rule taxonomy (Fux/Kirnberger/Marpurg/Rameau…) | Voice-leading weights (§2), fugue (§5) |
| `baroque_theory.md` | Master consolidation (Fux→Ratner) | Every layer |
| `partimenti_rule_of_octave.md` | Gjerdingen / Furno / Fenaroli | Rule of the Octave (§3.2) |
| `partimenti_regole.md` | Insanguine & Fenaroli, *Regole* | Harmony / moti di basso (§3) |
| `ijzerman_implementation_rules.md` | IJzerman (2018), partimento method | Harmony / schemata / cadences (§3) |
| `koch_rules_condensed.md` | Koch, *Versuch…* (1782–93) | Phrase & period (§4) |
| `contrapuntal_role_taxonomy.md` | Satzlehre + orchestration + Algomus MIR | Texture & roles (§5) |
| `cpe_bach_rules.md` | C.P.E. Bach, *Versuch…* (1753/62) | Ornament & expression (§6) |

**Verdict up front.** These ten documents are not ten rival rule-sets; they are
**six layers of one craft**, each governing a different decision the composer
makes. The synthesis is organised by those layers (§0). The one real fault line
runs *within* the harmony layer — strict counterpoint treats harmony as
*emergent from voice-leading*, while thoroughbass/partimento treats voice-leading
as *the realisation of a figured harmony*. §1 makes that seam explicit; the rest
of the document keeps the two readings side by side instead of forcing one.

---

## 0. How to read this — the layered model

A note is fixed by decisions taken at six successive layers. Each source doc
lives mostly in one layer; this file routes its rules there.

| Layer | Question it answers | Governing sources | Section |
|---|---|---|---|
| **1. Frame** | strict or galant? how are rules weighted? | Fux §12, Lester §5 | §1 |
| **2. Voice leading** | what may two lines do against each other? | Fux, Zarlino (Lester), Kirnberger | §2 |
| **3. Harmony** | what verticality does the bass imply, and how is dissonance handled? | partimenti, IJzerman, Rameau, Heinichen (Lester) | §3 |
| **4. Phrase & form** | how do bars assemble into phrases, periods, movements? | Koch, Riepel (Lester) | §4 |
| **5. Texture & role** | who is foreground, who supports, when does the lead hand off? | role taxonomy, Marpurg (fugue) | §5 |
| **6. Ornament & expression** | how is the engraved note *performed*? | C.P.E. Bach, Mattheson | §6 |

**Where the layers sit in serenda.** Layers 2–5 are *composition*: they must be
deterministic and byte-reproducible through the engraved score (law **A005**).
Layer 6 is *performance*: ornament realisation, notes inégales, dynamic
shaping and affect live in the humanisation pass, the one sanctioned place a
render-time RNG may run (operator ruling 2026-06-22). Keep that boundary —
several source docs mix composition rules and performance rules on the same page;
this file separates them.

---

## 1. The frame — two traditions, one weighting system

### 1.1 Strict counterpoint vs thoroughbass / partimento / galant

The corpus draws on two pedagogies that answer the *same* questions in opposite
order. Treat them as complementary readings of one texture, not as a choice.

| | **Strict counterpoint** (Fux, Zarlino) | **Thoroughbass / partimento / galant** (Heinichen, Fenaroli, IJzerman, Gjerdingen) |
|---|---|---|
| Primary object | the *line* (independent voices) | the *bass* + its figures (a verticality) |
| Harmony is… | emergent from correct voice-leading | given; voice-leading realises it |
| Dissonance is… | a melodic event (passing / suspension) prepared and resolved by step | a figure (7, 4-3, 6/5) attached to a bass, read in context |
| Idiom | modal (church modes), no chord *progressions*, no 7th chords *as entities* | major/minor, schema- and sequence-driven, 7th chords routine |
| Texture ideal | all voices equally important | melody-over-bass with realised middle |

**Lester's load-bearing insight** (adopted here): eighteenth-century musicians
understood dissonance **through figured-bass context, not abstract chord theory**.
The same figure means different harmonies by what precedes and follows it
(Heinichen); a 4/3 with a prepared 4th is a suspension, the *same* figure without
preparation is an "irregular fourth" (passing). Therefore the engine should track
**preparation and resolution at the figuring level** and read chord type from the
neighbouring bass — not classify a vertical sonority in isolation. This is also
the governing principle of the Rule of the Octave (§3.2) and law **D004**
(*separate melodic approach from harmonic formula*).

**Fux's own limits** (so strict rules are not over-applied): Fux is modal, admits
no accented passing tones except the *nota cambiata*, knows no seventh chords as
entities and no mid-phrase harmonic function. His rules are the *grammar of two
lines*; they are not a theory of galant harmony. Apply them strictly only where
the texture is strict (cadential approach, exposed two-voice writing) — law
**D012**: Fux-strict rules are cadence-scoped, downgraded to warnings elsewhere,
never applied uniformly across all phrase positions.

### 1.2 The weighting system (hard / soft / reward)

Every rule below carries one of four enforcement weights. This taxonomy
(from `counterpoint_rules.md` / `baroque_theory.md`) is the operational spine —
it is how a constraint solver consumes the theory.

| Class | Meaning | Action |
|---|---|---|
| **A — Hard (∞)** | absolute prohibition in strict style | reject the candidate |
| **B — Strong penalty** | legal but poor | high cost |
| **C — Moderate penalty** | affects style, not grammar | medium cost |
| **D — Reward (negative cost)** | improves quality | bonus |

The **exact** per-rule costs of this synthesis live in the §2.4 weight tables,
which are its single source of truth. They are reference weights from the
treatises; the engine's own costs are data in `data/` (for example the episode
solver's `data/episode/solver_config.yaml`, where a direct perfect costs 60). The B and C bands overlap in practice (a cheap B can cost less
than a dear C); the class names above are qualitative, not numeric ranges.

Two refinements from law and from Fux:
- **Guards detect, generators prevent** (law **D010**). The generators refuse
  parallel perfect consonances at source (the two-voice subject, seat and DCP
  gates, `TWO_VOICE_HARD_ERROR_KINDS`); the piece checker *reports* any that
  reach the surface as `parallel_perfect` warnings (logged and traced; generation
  continues via substitution), because Bach writes them too (law D012).
- **Parallels are checked at common offsets, not attacks** (law **D013**): when
  one voice sustains while another attacks, they share an offset that is not an
  attack of the sustaining voice. Checking only at attack points misses these.

Composer-specific weightings (Bach / Handel / Telemann) are in **Appendix A** —
the same rules, re-weighted, *are* a style.

---

## 2. Voice leading — the dyadic grammar

### 2.1 Interval classification (Fux / partimenti — agreed)

| Class | Intervals (semitones) | Behaviour |
|---|---|---|
| Perfect consonance | unison 0, P5 7, P8 12 | immutable; begin/end on these; no parallels |
| Imperfect consonance | m3 3, M3 4, m6 8, M6 9 | mutable; *preferred* in the body (richer) |
| Dissonance | m2 1, M2 2, P4* 5, tritone 6, m7 10, M7 11 | must be prepared and resolved (§2.3) |

\*The **perfect fourth is dissonant against the bass** but consonant between
upper voices — the single most context-dependent interval, and the reason the
4th must be reckoned by *which voice is the bass*, not by interval alone.

### 2.2 Motion rules

Three motions: **contrary** (best), **oblique** (safe), **similar** (careful),
with **parallel** as the forbidden extreme of similar for perfect intervals.
Fux's transition table:

| From → To | Similar | Contrary | Oblique |
|---|---|---|---|
| Perfect → Perfect | **forbidden** | allowed | allowed |
| Perfect → Imperfect | allowed | allowed | allowed |
| Imperfect → Perfect | **forbidden** (similar) | allowed | allowed |
| Imperfect → Imperfect | allowed | allowed | allowed |

#### Hard prohibitions (Class A)

| Code | Rule | Source | Detection |
|---|---|---|---|
| **A1.1** | Parallel fifths | Fux I.14, Kirnberger II.3 | both intervals = 7 mod 12, same direction, neither stationary |
| **A1.2** | Parallel octaves | Fux I.14 | both = 0 mod 12, same direction |
| **A1.3** | Parallel unisons | Fux I.14 | both = 0 absolute, same direction |
| **A2.1** | Direct (hidden) fifth, outer voices | Fux I.15 | similar motion into a 5th, upper voice leaps |
| **A2.2** | Direct (hidden) octave, outer voices | Fux I.15 | similar motion into an 8ve, upper voice leaps |
| **A4.1** | Voice overlap | Kirnberger II.5 | a voice crosses the *previous* position of an adjacent voice |

- **A2 exception**: acceptable if the upper voice moves by step (Fux); in inner
  voices the penalty drops to soft (B1).
- **Fux's compound-interval rule**: hidden fifths/octaves are found by examining
  the intermediate notes of a skip. Specifically avoid approaching a unison/octave
  by skip when the bass ascends by step and the upper voice descends by skip —
  *even in contrary motion*.
- **Zarlino's stricter consecutives** (Lester): consecutive *major* thirds and
  consecutive *minor* sixths are banned; consecutive minor thirds / major sixths
  "barely tolerated." Modern practice (IJzerman) frees parallel 3rds/6ths
  entirely — they are the basis of scale realisation (fauxbourdon). This is a real
  strictness gradient: see §7.
- **Cross-relation (false relation)** — avoid *Mi against Fa*: a chromatic
  contradiction (a ♮/♯ or ♮/♭ of the same letter, or a tritone) split *across two
  voices* on adjacent beats (Fux general rule). Distinct from the *melodic* tritone
  outline (B4.6) and the harmonic 4th — this is the cross-voice chromatic clash.
- **Free-style relaxation of A1.2** — parallel octaves are tolerated between the
  bass and an inner voice that merely *doubles* the melody (a reinforcement, not an
  independent voice).
- **Approach a perfect consonance from the nearest imperfect one** (Zarlino,
  Lester): reach the octave from a major 6th, the unison from a minor 3rd — the
  economy rule that underlies the cadence cores (§3.6).

### 2.3 Dissonance — the legal forms

The strict principle (all sources agree): **a dissonance is a melodic event with
a prepared approach and a stepwise resolution.** Strong-beat dissonance must be
prepared; resolution is *down* by step (except the leading tone and the bass 2-3).

| Type | Beat | Approach | Departure | Preparation |
|---|---|---|---|---|
| Passing tone | weak | step | step, same direction | none |
| Neighbour tone | weak | step | step, opposite direction | none |
| Suspension | strong | held (tied) | step down | same pitch, previous weak beat |
| Anticipation | weak | any | held (same pitch follows) | none |
| Appoggiatura | strong | leap | step down | expressive context |
| *Nota cambiata* | — | leap **from** the dissonance | resolves a step lower after the leap | licensed exception (Fux III) |

Hard violations (Class A): **A3.1** unprepared strong-beat dissonance; **A3.2**
unresolved dissonance; **A3.3** dissonance approached or left by leap (except
cambiata); **A3.4** dissonance resolved *upward* (except the leading tone).
[Fux II.1–II.3]

**Suspension resolution must not land on a perfect consonance** by being held
through (Zarlino, Lester) — the resolution tone is a fresh consonance, not a tie
into a 5th/8ve.

### 2.4 Soft penalties and rewards (Classes B, C, D)

Consolidated weights (`counterpoint_rules.md` + `baroque_theory.md`; values are
the agreed union):

**B — Strong penalties**

| Code | Rule | Cost |
|---|---|---|
| B1.1/B1.2 | Hidden fifth / octave, inner voices | 20 |
| B2.1 | Brief voice crossing (1–2 beats, for melodic continuity) | 5 |
| B2.2 | Sustained crossing (3+ beats) | 40 |
| B2.3 | Crossing by more than a third | 25 |
| B3.1 | > octave between soprano–alto | 15 |
| B3.2 | > octave between alto–tenor | 10 |
| B3.3 | > twelfth between tenor–bass | 5 |
| B3.4 | Unison between adjacent voices (non-cadential) | 30 |
| B4.1 | Augmented melodic interval | 30 |
| B4.2 | Melodic seventh | 25 |
| B4.3 | Leap larger than an octave | 30 |
| B4.4 | Two leaps in the same direction | 15 |
| B4.5 | Leap not balanced by a contrary step | 10 |
| B4.6 | Tritone outlined within four notes | 20 |
| B5.1 | Same pitch > 3× consecutively | 15 |
| B5.2 | Same rhythm pattern > 4 bars | 10 |
| B5.3 | Static bass > 2 bars (non-pedal) | 20 |

Brief crossing that *completes a melodic line* is acceptable and even desirable;
sustained crossing destroys voice identity. The octave leap is free if followed
by contrary motion; leaps of a third are free.

**C — Moderate penalties**

| Code | Rule | Cost |
|---|---|---|
| C1.1 | All voices similar motion | 12 |
| C1.2/C1.3 | Parallel thirds / sixths > 3 beats | 8 |
| C1.4 | All voices leap simultaneously | 15 |
| C2.1–C2.3 | Voice outside / at extreme of range; bass above tenor | 10 / 15 / 20 |
| C3.1–C3.3 | Chord change on weak beat only; static or over-active harmonic rhythm for tempo | 8 / 5 / 5 |

**D — Rewards**

| Code | Rule | Reward |
|---|---|---|
| D1.1 | Contrary motion, outer voices | −12 |
| D1.2 | Oblique motion | −4 |
| D1.3 | Stepwise motion | −10 |
| D1.4 | Complementary rhythm (one moves, one holds) | −8 |
| D2.1 | Leading-tone resolution up by step | −15 |
| D2.2 | 4-3 suspension at cadence | −12 |
| D2.3 | 7-6 suspension chain | −10 |
| D2.4 | Bass moves by fifth at cadence | −10 |
| D3.1 | Voice carries a subject fragment | −20 |
| D3.2 | Voice carries a countersubject fragment | −15 |
| D3.3 | Sequential repetition (down a step) | −10 |
| D3.4 | Imitation at octave / unison | −15 |
| D3.5 | Imitation at fifth / fourth | −12 |
| D4.1 | Distinct rhythm per voice | −8 |
| D4.2 | Staggered entries | −6 |
| D4.3 | Melodic climaxes at different points | −5 |
| D5.1 | Two voices imply a coherent third voice | −25 |
| D5.2 | Alternating register implies polyphony | −20 |
| D5.3 | A voice pair interlocks to fill the harmonic space | −15 |

The D5 "compound melody" rewards are Bach's signature device and the highest
bonuses in the table — a single line that implies several.

### 2.5 Voice ranges (MIDI)

| Voice | Comfortable | Extended |
|---|---|---|
| Soprano | C4–G5 (60–79) | A3–C6 (57–84) |
| Alto | G3–D5 (55–74) | E3–F5 (52–77) |
| Tenor | C3–G4 (48–67) | A2–C5 (45–72) |
| Bass | E2–C4 (40–60) | C2–E4 (36–64) |

These are SATB vocal ranges; instrumental tessiture (the engine's `tessitura`
targets, derived per contrapuntal role) override them — see §5 and
`baroque_tessiture.md`.

### 2.6 The species ladder (Fux) — the pedagogy, compressed

The five species are a *difficulty ladder* over one cantus firmus, not five
styles. Each adds one rhythmic/dissonance freedom.

| Species | Ratio | New freedom | Dissonance allowed |
|---|---|---|---|
| 1st — note against note | 1:1 | — | none; begin/end on a perfect consonance; no repeated notes |
| 2nd — two against one | 2:1 | a weak-beat note | passing on the weak beat; no repeats on consecutive strong beats |
| 3rd — four against one | 4:1 | running notes | beats 2–4 passing/neighbour; *nota cambiata*; **or** notes 2/4 consonant with note 3 dissonant (filling a third) |
| 4th — syncopation | tied | the suspension | strong-beat dissonance, prepared + resolved down |
| 5th — florid | mixed | all of the above | every legal type; variety of rhythm essential |

Fux's per-context detail worth keeping:
- **Penultimate bar**: CF in lower part → major 6th into the octave; CF in upper
  part → minor 3rd into the unison.
- **Second species**: avoid consecutive third-leaps in similar motion — they
  expose hidden 5ths/8ves.
- **Fourth-species resolutions** (CF lower): 2→unison, 4→3rd, 7→6th, 9→8ve.
  (CF upper): 2→3rd, 4→5th, 7→8ve, 9→10th. "Discords are retardations of
  concords — resolve by falling one degree." The **2-1 and 2-3 suspensions are
  legal in the upper voice only.** **Forbidden** syncopations: unison→2nd and
  8ve→9th (they sound parallel).
- **Fifth species**: avoid two crotchets at a bar's start without syncopation
  (it sounds like an ending); keep continual motion.
- **Syncopation density by tempo** (Fux Ch. 45): common time → dissonance on the
  1st (accented) only; presto → 1st and 3rd; adagio → every crotchet.
- **Three/four parts**: introduce the full harmonic triad each bar where possible
  (5th below, 3rd above the octave's natural division); in 3+ parts the strict
  rules "cannot always be observed" — accept the lesser irregularity (this is the
  textual root of law D012's cadence-scoping).

### 2.7 Invertible (double) counterpoint

A counterpoint that stays correct when the voices swap register. The dominant
case is **at the octave**; the 10th and 12th are also practical.

| Original | Inverts to (at 8ve) |
|---|---|
| unison 1 | octave 8 |
| 2nd | 7th |
| 3rd | 6th |
| 4th | 5th |
| 5th | **4th** |
| 6th | 3rd |

**The 5th becomes a 4th (a dissonance) on inversion** — so avoid 5ths as stable
intervals in a passage meant to invert (all sources agree: Fux, IJzerman, Lester,
baroque_theory). By the same algebra, a 7-6 suspension inverts to 2-3, and a
3-2-3 to 6-7-6. Invertibility is what licenses role rotation in §5 (a
countersubject must work *above or below* the subject).

---

## 3. Harmony — the vertical grammar

### 3.1 Figured-bass signatures (Heinichen / C.P.E. Bach / Lester — agreed)

| Figure | Chord | Bass is the… |
|---|---|---|
| 5/3 (blank) | root-position triad | root |
| 6 or 6/3 | first inversion | third |
| 6/4 | second inversion (**dissonant**, resolves) | fifth |
| 7 | seventh chord | root |
| 6/5 | first-inversion 7th | third |
| 4/3 | second-inversion 7th | fifth |
| 4/2 or 2 | third-inversion 7th | seventh |

Dissonance figures name the *moving* voice: **9-8, 7-6, 4-3** (an upper voice
resolves down); **2-3** (the *bass* resolves up). Lester's **"9 vs 2"
distinction**: figure 9 = an upper voice resolves; figure 2 = the bass resolves.
Heinichen's context rule: the *same figure* is different harmony by context —
e.g. "Mi in the bass" (3rd/7th degree) routinely takes 6.

**Doubling priority** (C.P.E. Bach):
1. double the bass if it is the root; 2. else double the root; 3. else double the
fifth; 4. **never** double the leading tone; 5. **never** double a chromatically
altered tone; 6. **never** double the seventh.

**Per-figure doubling** (the same priority, applied figure by figure): 5/3 →
double the root; 6/3 → double the third or the root; **6/4 → double the fifth**
(= the bass); every seventh chord (7, 6/5, 4/3, 4/2) → leave the seventh
undoubled.

### 3.2 The Rule of the Octave (RO) — context harmonisation of a scalar bass

**The principle (Gjerdingen, adopted as canonical):** the harmony of a bass note
is fixed by the notes *around* it, not the note alone. Stable degrees **①⑤⑧**
take 5/3; unstable degrees take 6/3 (③ is *semi-stable* — still 6/3, but a
candidate for a passing 5/3); a dissonance is added to the degree that *precedes*
a stable one (the 4̂ before 5̂, the 7̂ before 8̂). **Direction matters** — the same
degree differs ascending vs descending.

**Canonical full RO** (Furno via Gjerdingen; matches `baroque_theory.md`):

| Degree | Ascending | Descending |
|---|---|---|
| ① | 5/3 | 5/3 |
| ② | 6/3 (opt. 6/4/3) | 6/4/3 |
| ③ | 6/3 | 6/3 |
| ④ | **6/5/3** (dissonance → ⑤) | **6/4/2** (dissonance from ⑤) |
| ⑤ | 5/3 | 5/3 |
| ⑥ | 6/3 | **♯6/4/3** (raised 6 = leading tone to ⑤) |
| ⑦ | **6/5/3** (dissonance → ⑧) | 6/3 |
| ⑧ | 5/3 | 5/3 |

**Minor mode**: ascending ⑥ and ⑦ raised; descending ⑦ and ⑥ natural — to avoid
the augmented 2nd between ♭⑥ and ♯⑦.

**Furno's context departures** (the RO is a norm, not a law): 4̂ *not* descending
from 5̂ may take a simple triad; 6̂ left by leap may take a simple triad; if the
bass **leaps**, abandon the RO and use the moti di basso (§3.4) instead.

**Three hand positions** (Fenaroli): every RO is realised in three right-hand
voicings — 3-5-8, 5-8-3, 8-3-5 (low→high) — practised in all keys.

> **Reconciliation (see §7.1).** IJzerman's *three-part* RO reduces the dissonant
> degrees to plain 6/3 (the added 7th of 6/5/3 drops out when only three voices
> sound); the partimenti `Regole` express the same RO as interval-sets above the
> bass with optional dissonances. These are **texture-density reductions of one
> rule**, not contradictions: realise the full figure where the voice count
> affords it, the plain 6/3 where it does not.

### 3.3 Suspensions — preparation and resolution (partimenti / IJzerman / Lester)

General: dissonance on the strong beat, **prepared by a consonance on the
preceding weak beat**, **resolved stepwise down** on the following weak beat. The
4th, 7th and 9th each have their own preparation latitude:

| Suspension | Prepared by | Must be accompanied by | Resolves to |
|---|---|---|---|
| **4th** | *any* consonance | the **5th** (cannot stand above a bass that takes no 5th) | the 3rd |
| **7th** | *any* consonance | the **3rd** | 3rd (bass rises 4th / falls 5th) or 6th (bass holds) |
| **9th** | the **3rd or 5th only** | the **10th** (3rd) | 8ve (bass holds), 3rd (bass falls 3rd), or 6th (bass rises 3rd) |

Two-/three-part patterns (IJzerman): **7-6** and **2-3** progressions occur in
**descending** motion only; 7-6-8 and 2-3-1 are their compound-cadence forms;
three-part forms include 5/3→7/5/3→6/3 (ascending Monte), 5/3→7/3→6/3 (7-6
fauxbourdon), 5/3→4/2→6/3 (tied bass). The **6/5 chord's fifth is itself treated
as a suspension** that must resolve (Lester).

### 3.4 Moti di basso — harmonising a moving bass (partimenti / IJzerman)

When the bass moves in a recognised pattern, it carries stock accompaniment
options. This is the partimento alternative to the RO (used when the bass is
sequential rather than scalar). Detection order: **sequential pattern → tied bass
→ chromatic motion → fall back to the RO**.

| Bass pattern | Degrees (example) | Plain | Dissonant options |
|---|---|---|---|
| Up 3rd, down step | ①③②④③⑤ | 5/3 ↔ 6/3 | 4-3 on each down-step; or 7-6 throughout |
| Down 3rd, up step | ①⑥⑦⑤⑥④ | 5/3 ↔ 6/3 | 5/3 ↔ 6/5/3; or 7-6 / 9-8 |
| Up 4th, down 3rd | ①④②⑤③⑥ | all 5/3 | 9-8 on the 4ths; 7-4-3 (major only) |
| Down 4th, up step | ①⑤⑥③④① | all 5/3 | 4-3 / 9-8 alternating |
| Up 5th, down 4th | ①⑤②⑥③⑦ | all 5/3 | 4-3 suspensions |
| **Up 4th, down 5th (circle of 5ths)** | ①④⑦③⑥②⑤① | all 5/3 | 9-8 suspensions; or 7-3-7-3 chain |
| Up 6th, down 5th | ①⑥②⑦③ | 5/3 ↔ 6/3 | 7-6 on the 6th ascents |

**Isolated bass leaps** (the case Furno's RO defers to — a single leap, not a
sequence): *up a 3rd* → keep the first note's chord; *up a 4th* → 5/3 on each, or
a 4-3; *up a 5th* → 5/3, or 7-6 / 9-8; *up a 6th* → 3,6 ↔ 3,5, or 7-6; *up a 7th*
→ 5/3 on each. *Down a 3rd, up a step* → 5,6 on the descent / 3,5 on the ascent;
*down a 4th* → 5/3 or 4-3; *down a 5th, up a 4th* → 5/3 or a **7-6 chain**.

**Tied (suspended) bass.** A tied bass note takes the 4th and 2nd (i.e. 4/2),
resolving as the bass steps down. *Returns to the same key*: major 2nd + perfect
4th. *Modulates*: major 2nd + **augmented 4th** + major 6th (the ♯4 rises to the
6th, passing harmony to the key of the dominant). In a chain of ties the **last
4th must be augmented** to effect the modulation; a stepwise-descending tied bass
runs ①⑦⑥⑤④③ as 4/2 ↔ 6 and cannot descend below 4̂.

**Chromatic bass.** Ascending chromatic (major) treats each ♯ note as a local
7̂→8̂ (6/5 → 5/3). Ascending/descending chromatic (minor) offer a **7-6 chain** or
a **contrary-motion** realisation. The descending chromatic tetrachord 8-♯7-7-♯6-6-5
is the **Lamento** (grief affect).

### 3.5 Galant schemata — stock phrase templates (Gjerdingen / IJzerman)

A schema binds a bass, a melodic outline (scale degrees as ❶…❼ in the upper
voice), a metric placement, and a function. Catalogued by role in the phrase:

**Opening gambits**
- **Romanesca** — a descending third-progression in the bass, core **①-⑦-⑥-③**
  (baroque_theory), realised either *stepwise* (bass 8-7-6-5-4-3-2-1, chords
  alternating 5/3–6/3) or *leaping* / Pachelbel (bass 1-5-6-3-4-1-4-5, 5/3
  throughout) — the two related by invertible counterpoint. Melody ❶/❺.
- **Do-Re-Mi** — melody ❶-❷-❸ over bass ①-(⑦/⑤)-①; easily inverted; the favourite
  imitative opening.

**Ripostes**
- **Prinner** — the relaxing answer to an energetic opening. Melody (upper voice)
  **❻-❺-❹-❸** over bass **④-③-②-①** in parallel 10ths; ends on a weak cadence.
  **Distinctive feature**: a 5/3 on 4̂ where the *three-part* RO would give 6/3
  (§7.1). (The IJzerman source labels the lines inversely — bass 6-5-4-3, upper
  4-3-2-1; since an "upper" voice below the bass would be voice-crossing, that
  reading is a slip — the 6-5-4-3 descent is the melody, on top. §7.6.)

**Sequences**
- **Monte** — ascending stepwise, chords alternating 5/3–6/3 (the 5-6 pattern
  avoids parallel 5ths); **Fonte** — a digression-and-return down a step
  (minor → relative major), the standard development sequence; **7-6 Fauxbourdon**
  — the descending mirror of the Monte; **Monte Romanesca** — ascending overall
  (up-4th/down-2nd), may canon the upper voices.

**Thematic / second-theme schemata**
- **Meyer** (❶-❼-❹-❸ / ①-②-⑦-①), **Sol-Fa-Mi** (adagio character, ❺-❹-❹-❸),
  **Fenaroli** — the two sources give different shapes (§7.6): IJzerman, a bass
  circling the tonic by neighbour motion (**1-7-1-2**) under an *upper pedal on 5̂*
  (when repeated, a bass↔upper canon); baroque_theory, an *ascending* stepwise bass
  (**⑦-①-②-③**) under a *moving* melody ❹/❷-❸-❼-❶.

**Cadential / framing schemata**
- **Quiescenza** — a tag over a pedal: canonically post-cadential over a *tonic*
  pedal (♭❼-❻-♮❼-❶ over a held ①), usually played twice; IJzerman also admits it
  over a 1̂ **or** 5̂ pedal and as an *opening / arrival* gesture, not only
  post-cadential. **Ponte** — an extended dominant pedal that delays resolution
  (rising contour); **Indugio** — a teasing dwell on 4̂ (often ♯4̂) leading to a
  converging cadence.

**Variation framework**
- **Folia** — minor-mode bass 1-5-1-7-3-7-1-5, one of the oldest schemata, a
  ground for variations. **Chain of dominants** — each chord the dominant of the
  next, extended tonicisation through 7th chords.

### 3.6 Cadences — three complementary axes (the reconciliation)

The sources give five *different-looking* cadence taxonomies. They are not rivals;
each describes a different **axis** of one event. A cadence is specified by
choosing one value on each of the three axes below. (See §7.2.)

**Axis 1 — harmonic identity** (what key-event it is):

| Type | Bass / harmony | Strength |
|---|---|---|
| Perfect authentic (PAC) | V–I, soprano to ①̂ | full stop |
| Imperfect authentic (IAC) | V–I weakened — soprano to ③̂ (or ⑤̂), **or** the bass not reaching the tonic (IJzerman: bass on ⑤̂, an inverted cadence) | weaker |
| Half | ends on V | comma |
| Deceptive | V–vi (bass rises a step) | interrupted |
| Plagal | IV–I | supplementary |
| Phrygian (half) | iv⁶–V in minor, bass **♭6̂–5̂** half-step | Baroque slow-movement |

(The name *Phrygian* covers two distinct cadences: the Baroque **Phrygian half
cadence** iv⁶–V above, and the **modal Phrygian** descent to the *tonic* with a
bass **♭2̂–1̂** half-step — IJzerman's framing. §7.6.)

**Axis 2 — contrapuntal elaboration** (how the voices reach it; IJzerman /
partimenti):

| Form | What it adds | Bass |
|---|---|---|
| Simple | bare consonances, leading-tone resolves | 2̂-1̂ step or 5̂-1̂ leap |
| Compound | a suspension over the dominant (7-6-8 or 2-3-1, or the 4-3 of the *cadenza composta*) | as simple |
| Double | over a dominant pedal, partimenti's **5/3 → 6/4 → 5/4 → 5/3♯** (a twofold leading-tone resolution) | 5̂ held |
| Galant | bass 4̂-2̂-5̂-1̂ with 6/4/3 on 2̂, parallel 3rds/6ths above | 4̂-2̂-5̂-1̂ |

The voice that carries the cadential resolution names the **clausula** (IJzerman's
two-part forms): **discant / cantizans** (the leading-tone 7̂-1̂ on top),
**tenor / tenorizans** (2̂-1̂), **bass / bassizans** (the 5̂-1̂ leap). Simple vs
compound vs double is *how many* suspensions decorate whichever clausula is in the
bass — these are not a separate cadence axis but the contrapuntal skeleton of
Axis 1 (§7.2).

**Axis 3 — melodic/rhythmic shape** (Koch's three-note formula): a cadence is
*preparation note* (strong beat, decorated with passing/neighbour) → *cadential
note proper* → *caesura note*. May be **rhythmically augmented** (each note a full
bar) or **rhythmically diminished** (compressed) — the rhythmic sense, distinct
from the augmented/diminished *intervals* of §2.4 / §3.4.

**Two-voice cadence cores** (Zarlino, Lester): a final **octave** is preceded by
a **major 6th**; a final **unison** by a **minor 3rd** (with chromatic
alteration). These are the contrapuntal skeletons of PAC/IAC.

**Voicing constraint** (C.P.E. Bach §36): **the fifth must never appear in the
soprano at a final cadence.** **Leading-tone** must resolve up by step; bass moves
by fifth (5̂-1̂ or 4̂-1̂).

**Evaded cadence** (*fuggir la cadenza*, Rameau via Lester): the cadential
figuration implies the goal but one voice moves on — terminating on a 3rd/5th/6th
instead of the octave, making an intermediate division rather than a full stop.
The principal device for **mid-phrase continuity**.

---

## 4. Phrase, period & form (Koch / Riepel)

### 4.1 Units (Koch)

| Unit | German | Definition |
|---|---|---|
| Incise | *Einschnitt* | incomplete segment — complete = 2 bars (can stand somewhat alone); incomplete = 1 bar (needs completion; usually in balanced pairs) |
| Basic phrase | *enger Satz* | minimum content felt as a complete section |
| Extended phrase | *erweiterter Satz* | basic phrase + clarification |
| Compound phrase | *zusammengeschobener Satz* | two+ phrases fused into one |
| I-phrase | *Grundabsatz* | caesura on the tonic triad |
| V-phrase | *Quintabsatz* | caesura on the dominant triad (with fermata, a "half cadence") |
| Closing phrase | *Schlußsatz* | contains a formal cadence |

Phrases divide melody as **punctuation divides speech** (§77): without resting
points melody cannot move the feelings.

**Phrase-function axis** (Vordersatz–Fortspinnung–Epilog, W. Fischer 1915):
orthogonal to the caesura types above, a phrase also carries a *begin → spin-out →
cadence* functional shape — the Satzlehre lineage of the fugal Fortspinnung
(§5.4). It is a phrase-architecture axis, not a per-voice role.

### 4.2 Phrase length

**4 bars** is the default — most common, most pleasing (*Vierer*); 5/6/7-bar
phrases (*Fünfer / Sechser / Siebener*) arise by *extending* a 4-bar unit or by
joining unequal segments, and must not be confused with extended 4-bar phrases —
they join differently. In **compound metre** each bar counts as two simple bars,
so the same bar-counts read differently, and a simple-metre phrase may be inserted
into a compound-metre context (Koch §92).

### 4.3 Phrase-sequence rules (critical — Koch §34–37)

| First | Second | Allowed? |
|---|---|---|
| I-phrase | V-phrase | **yes** (most common) |
| I-phrase | I-phrase | **no** (unpleasant) |
| V-phrase | I-phrase | **no** at a composition's start |
| V-phrase | V-phrase | **no** in the same key; **yes** in different keys (or exact repetition) |
| V-phrase | cadence | yes (closes the period) |
| I-phrase | cadence | yes if the first cadence is in the main key |

Neither two I-phrases nor two V-phrases may follow directly **in the same key
with different melodic content**. An opening V-phrase must be followed by a
cadence or a modulation to a new V-phrase — never directly by an I-phrase.

### 4.4 Caesura rules

Caesuras **must fall on a strong beat** (non-negotiable). The **root** of the
caesura chord is in the bass — except *incise* caesuras, which may use a 6th
chord (phrase caesuras may not). Decoration: subsidiary notes, an
appoggiatura/suspension on the downbeat, or filled space connecting to the next
phrase. A **fermata** may briefly suspend the metre at a phrase caesura.

### 4.5 Extension methods

| Method | What it does | Constraint |
|---|---|---|
| **Repetition** | repeat a phrase/segment (exact or varied) | 1 bar → same key only; a complete 2-bar incise → any key; if incomplete incises are repeated, repeat **both** |
| **Appendix** (*Anhang*) | a clarifying segment after a phrase-ending | strengthens without changing the rhythmic value; may close on a different harmony |
| **Sequence** (*Progression*) | repeat a segment on other scale degrees | ≥ 2 bars per segment; **must maintain segment equality** to the phrase end (breaking it is "unpleasant") |
| **Parenthesis** | insert incidental material between segments | 1 bar after an incomplete incise, 2+ after a complete one; preserve the balance |
| **Passage** (*passaggio*) | continue / spin out a figure already in the phrase | preserve segment equality (like the sequence, but figure-*continuation*, not transposition) |

**Riepel's expansion/contraction** (Lester): the *same* material exists at
different lengths — a 2+2-bar version and an expanded 4+4+4-bar version, each with
its own integrity, related as a thoroughbass progression is to its elaboration.
Longer versions add motivic parallelisms, sequential extensions, prefix/suffix
material, and contrasting middles. The most abstract level is just letter names
(C-G-C = the key scheme). Named Riepel transformations include reversing the
cadence order (tonic↔dominant), repeating the closing material, and inserting a
contrasting phrase **in the parallel minor**.

### 4.6 Period & modulation

**16-bar standard**: First period (8 bars) = phrase 1 (I- or V-phrase) + phrase 2
(cadence in I or V); Second period (8 bars) = phrase 3 (modulation / development)
+ phrase 4 (cadence in I). Compound-phrase fusions: **suppression**
(*Tacterstickung* — overlap the first caesura with the second downbeat),
**entanglement**, **interpolation**.

**First-period cadence**: major key → V; minor key → v or III (relative major).
Second period returns to the tonic through passing modulations. Related keys:
V, vi, IV, ii (major); III, v, iv, VII (minor).

### 4.7 Metrical stress (Koch — load-bearing for accompaniment)

Once the metre is set, the ear accepts it and is **offended the instant the
movement is interrupted**. Therefore: **accompanying voices must maintain metric
motion when the melody rests or ties** — at most **two consecutive tied
subdivisions** before the accompaniment must fill the beat. Most metrical-stress
violations come from an inadequately moving accompaniment, not from the melody.
(Exception: between successive complete phrases the metric stress may lapse.)

### 4.8 Dance idiom (Koch's worked example)

Koch's one concrete dance template — the **gavotte**: 2/2 metre, settled tempo,
**begins on an upbeat of two quarters**, even-numbered rhythmic sections, the first
incise landing in bar 2. A dance idiom binds such surface constraints (metre,
upbeat figure, incise placement) *onto* the phrase grammar above — in serenda the
dance model overlays them on the Form models rather than replacing them.

---

## 5. Texture & voice-roles — who plays what (the contrapuntal-function layer)

### 5.1 The governing principles (the architecture the roles sit in)

| | Principle | Consequence |
|---|---|---|
| **P1** | **Figure vs ground** is the master split — the melody must always stand out in relief from the accompaniment (Rimsky-Korsakov). | exactly one foreground figure at a time |
| **P2** | **Role rotation / hand-off is a structural law** — the foreground passes from voice to voice; invertible counterpoint lets *any* voice take *any* role, including the bass. | the lead rotates; supports are reassigned around it |
| **P3** | **The lead is per-instant exclusive; support functions combine** — one melodic figure, but a layer may be both harmonic and static (HS = a persistent arpeggio). | M/H/S labels combine; only one layer is *the* melody |
| **P4** | **One voice occupies many roles over time** (Forsyth's cello: bass / melody / figuration). | hand-off is mechanically possible |
| **P5** | **Texture is a quantifiable structural element** (Berry, *Structural Functions in Music*) — measured by **density-number** (count of sounding components), **density-compression** (components per unit of vertical space) and **textural space** (vertical span); its computational descendants order layers by descending register, each with a function, a density, a diversity (concurrent-role count). | register order is the assignment rule; the configuration space is finite per voice-count while transitions between configurations are continuous (an engine synthesis; the continuum view itself is Huron / Berry's "textural energetics", §5.3) |

R-K's accompaniment is not one undifferentiated "filler": it splits into **three**
distinct support functions — **harmonic support**, **rhythmic support**, and
**ornamental / colouristic figuration** — which is the basis for the support-role
variety enumerated in §5.2.

### 5.2 The master role taxonomy (deduplicated across Satzlehre / orchestration / MIR)

| Role (names) | Definition | Rhythm | M/H/S | Engine function |
|---|---|---|---|---|
| **Subject / primary melody** (*Thema, dux*) | the principal thematic foreground; rotates voice to voice | active, characterful | M | `lead` |
| **Answer** (*comes*) | the subject transposed (usually to the dominant); real or tonal | as the subject | M | a key-shifted `lead` |
| **Countersubject** | a *recurring, invertible* counter-theme against the subject | a contrasting, steadier counter-rhythm (8ths vs the subject's 16ths) | M | `follower` |
| **Free counterpoint** | a *one-time* accompanying line (not reused) | independent, moderate | M | `free` |
| **Secondary melody / countermelody** | a subordinate second melodic line, slower than the lead | melodic, less active | M | `countermelody` |
| **Bass / walking bass / continuo** | the lowest moving line, defining harmony from below | walking quarters / steady | H | `walking` |
| **Pedal point / drone / static** | a sustained or reiterated harmonic anchor | sustained / fixed-repeating | **S** | `pedal` |
| **Sustained harmonic support (pads)** | held chord tones completing the harmony | sustained; re-articulate on harmonic change | H | `filler` |
| **Repeated chords / broken-chord (Alberti) / ornamental figuration** | profile variants of harmonic support | repeated / arpeggiated / interstitial | H or HS | `filler` / `free` variants |
| **Rhythmic support** | pure rhythmic articulation, no defined pitch line | rhythmic | (rhythm) | — (out of scope for a one-pitch-per-voice consort) |
| **Doubling (reinforcement)** | a voice reinforcing another at unison/8ve/3rd-6th | mirrors the doubled line | modifier | a density>1 modifier, not a role |

The distinction between **countersubject** (reused, must be invertible — works
above *or* below the subject) and **free counterpoint** (heard once) is the
sharpest and most useful for generation. Subject characteristics (Marpurg) vs
countersubject: subject slow/ascending/pausing/strong-accent, countersubject
fast/descending/moving/weak-accent — and the countersubject must fill the gaps in
the subject's rhythm.

### 5.3 Co-occurrence & rotation rules (directly usable)

- **Exactly one foreground figure per phrase** (P1); every other voice takes a
  *distinct* support role. Two simultaneous figures only as an explicit dialogue
  (subject + answer in stretto; subject + recurring countersubject).
- **The lead rotates across phrases** (P2); supports are reassigned around it.
- **Support functions combine on a layer** (P3); register order is the assignment
  rule (P5).
- **Hand-off is gradient, not a snap** — a real competing school (Huron, Berry)
  treats texture as a continuum; role transitions should interpolate. (Caveat
  from the taxonomy doc §6: the per-phrase configuration space is finite, but
  transitions between configurations are continuous.)

### 5.4 Fugue / imitation structure (Fux, Marpurg)

- **Subject** stated alone in the tonic, then sounds successively in each voice;
  characteristic rhythm, outlines the key (begins/ends on tonic or dominant),
  singable — usually within a tenth.
- **Answer** at the 4th/5th: **real** (exact transposition) or **tonal** (altered
  to keep the key — V↔I adjusted at the boundary). If the subject spans a 5th the
  answer is confined to a 4th, and vice versa; entries begin only on key-defining
  intervals (unison, 5th, 8ve).
- **Imitation** (looser than fugue): *not* confined to the key, may begin on **any**
  interval, and suits the *middle* of a piece — the freer regime the strict fugal
  answer is the special case of (Fux).
- **Countersubject**: invertible at the octave, contrasting rhythm, complementary
  (contrary) contour.
- **Episode / Fortspinnung**: a modulatory *whole-texture state* (no voice holds
  the full subject), built from fragmented, sequenced imitations of the subject;
  its function is to transition to the next entry. 70–80% subject-derived,
  20–30% free (scales, arpeggios); 2–4 bars; thinner texture; circle-of-fifths
  motion.
- **Stretto**: overlapping entries at a distance that creates no forbidden
  parallels; later strettos closer; placed near the end.
- **Cadence plan** (Fux): first cadence on the 5th of the key; resume the subject
  at a different interval; second cadence on the 3rd; stretto; final cadence on
  the tonic.

### 5.5 Mapping to the engine

> **Corrected 2026-09-15 — this mapping describes excised machinery.** The per-voice
> contrapuntal-function set (`lead / follower / walking / filler`, its `FUNCTIONS` constants and
> `data/texture/*.yaml`) was excised at `86f059ca` as the failed direction, its design doc
> `contrapuntal_function_model.md` was retired at `6d27e2b8`, and #0113 is
> `disposition: superseded`. The taxonomy and `contrapuntal_roles.md` stand as reference; D011
> stands as law.

The engine's per-voice contrapuntal-function set realises the taxonomy: each
function is a **distinct generative path** with its own rhythm computed from the
harmonic/motivic budget (law **D005** — compute patterns, don't predefine), *not*
one figuration generator at varied density. The realised functions are
`lead / follower / walking / filler` (cost shapes data-driven in
`data/texture/functions.yaml`, law A003), with `countermelody / free / pedal` in
the taxonomy; tessitura targets are derived per role (`lead`→foreground,
`walking`→low, `filler`→the inner gap, `follower`→near the lead). Generation is
voice-agnostic — a voice is defined by its **role and its pair(s)**, not its register
name (law **D011**). Full design: `contrapuntal_function_model.md` (retired at `6d27e2b8`) /
`contrapuntal_roles.md`; build `#0113`.

---

## 6. Ornament & expression — the performance surface (C.P.E. Bach / Mattheson)

**Boundary note.** Everything in this section sits **past the engraving boundary**.
Ornament realisation, notes inégales and dynamic shaping belong to the
humanisation performance pass (the A005-sanctioned RNG); they do not alter the
byte-reproducible score. Affect and key-character inform *planning* (they are
choices the composer makes), but their *realisation* is performance.

### 6.1 Ornaments (C.P.E. Bach, *Versuch*)

| Ornament | Core rules |
|---|---|
| **Appoggiatura** | takes ½ of a duple principal note, ⅔ of a triple one; longer before a cadential fermata, short before a trill; held until released by the following tone (slurred to it); louder than its resolution. Duple: downbeat or upbeat; triple: downbeat only, before a relatively long note. |
| **Trill** | by default **from the upper note** (§5) — the *descending*-context trill is the exception, beginning on the principal note; practise slowly then faster but *always evenly*; the suffix as fast as the trill proper; a short separation before the following note when trilling dotted notes (§14); the ascending trill needs a long note; **no trill on an augmented 2nd** (§19/20). |
| **Mordent** | **never on a descending second** (§4); seldom on descending leaps; for short notes, detached passages, bass notes; use a trill instead on long notes; may be shortened in very slow tempo. |
| **Turn** | over a note (sustained), after a note (before a rest/tie), over a dot (dotted rhythms), snapped (quick passages). **Avoid** in rapid descending passages and congested textures; a sustained affettuoso note is *ruined* by a turn inserted merely for length. |
| **Slide / Snap** | the snap is always rapid, only before quick detached notes (brilliance + fill); the two-tone slide fills a leap, its held first tone delaying the next chord. |

### 6.2 Slow-movement (adagio) expression

| Element | Principle |
|---|---|
| Touch | broad, sustained, never sticky |
| Ornaments | sustain the tone; conceal the keyboard's decay |
| Dynamics | express the affect; **soften resolutions** |
| Tempo | avoid dragging; don't rush |
| Character | cantabile — "from the soul" |
| Space | fill empty gaps without excess |

Expression rules: the performer **must feel every affect** he hopes to arouse
(§13); **remove accompanying parts from the hand that plays the melody** so it
moves freely (§11); vary repeats — a caressing ornament, then a brilliant one,
then plain (§10); the more tones in an ornament, the longer the principal note
must be (§19); use ornaments sparingly, in the right place, without disturbing the
affect (§8). **Notes inégales**: short notes following dotted ones are always
shorter in execution than notated (§23).

### 6.3 Affect & key character (Mattheson — *Affektenlehre*)

Compositional choices flow from the intended affect; keys carry character
(planning input, not a tuning instruction):

| Key | Character | Key | Character |
|---|---|---|---|
| C major | pure, innocent | C minor | sweet, sad |
| D major | sharp, martial | D minor | devout, tranquil, grand |
| E major | piercing, sorrowful | E minor | pensive, profound |
| F major | tender, calm | G minor | serious, magnificent |
| G major | persuading, brilliant | A minor | tender, plaintive |
| A major | affecting, radiant | | |
| B♭ major | magnificent, diversions | | |

### 6.4 Free fantasia (C.P.E. Bach)

Establish a key to begin and end in; when time is short, do not wander into remote
keys; employ diversified figuration and all attributes of good performance. (For
serenda's fantasia handling on the 1/16 grid — virtuosity as continuous motion +
tempo, ornaments deferred to humanisation — see the operator ruling 2026-06-25.)

---

## 7. Source reconciliation — where the sources disagree

A synthesis that hid these would be dishonest. Each is a genuine inter-source
disagreement and the resolution this document adopts.

### 7.1 The Rule of the Octave differs by texture density
`partimenti_rule_of_octave.md` / `baroque_theory.md` give the **full** RO with a
dissonant 6/5/3 on the 4̂ and 7̂ (ascending). `ijzerman_implementation_rules.md`'s
**three-part** RO gives plain 6/3 on those degrees. `partimenti_regole.md`
expresses the RO as interval-sets with the dissonance optional.
**Resolution:** one rule at two densities — realise the full figure where the
voice count affords it, the plain 6/3 where it does not. Ascending 4̂ actually has
**three** readings, not two: full **6/5/3** (resolving to ⑤), plain **6/3**
(three-part reduction), and root-position **5/3** when 4̂ does *not* go to ⑤ (the
*Regole*'s default and Furno's departure, §3.2). The *principle* (stable degrees
5/3, unstable 6/3, dissonance before a stable degree, direction-sensitive) is
invariant; only the realised voice count and the resolution context change.

### 7.2 Cadence taxonomies are different axes, not rival lists
Five sources give five taxonomies (authentic/half/deceptive… vs simple/compound/
double vs the clausula types tenor/discant/bass vs Koch's 3-note formula vs
Zarlino's two-voice cores). **Resolution:** they map onto the **three** orthogonal
axes of §3.6 — harmonic identity × contrapuntal elaboration × melodic-rhythmic
shape. The clausula types and Zarlino's two-voice cores are *not* a fourth and
fifth axis: they are the contrapuntal-skeleton *expression* of axes 1–2 (which
voice resolves, reached from which interval). A concrete cadence picks one value
on each of the three axes; none of the five source taxonomies is wrong.

### 7.3 Strictness of consecutives and hidden fifths is a tradition gradient
Zarlino bans consecutive major 3rds / minor 6ths and *selectively approves*
hidden 5ths in two-voice writing (Lester); Fux is more restrictive on hidden
5ths/8ves; IJzerman frees parallel 3rds/6ths entirely (fauxbourdon).
**Resolution:** the engine follows the **galant/modern** latitude (3rds/6ths
free) for body texture, and applies the **strict** hidden-5th/8ve rules
**cadence-scoped** (law D012) — strict where the texture is exposed, relaxed in
the interior. This is not a contradiction to resolve but a register to choose by
phrase position.

### 7.4 Strict vs galant dissonance ontology
Fux/Zarlino treat dissonance as a melodic event (passing/suspension); thoroughbass
treats it as a figure read in context (Lester's key insight, §1.1). **Resolution:**
both are true at different layers — voice-leading owns the melodic event (§2.3),
harmony owns the figured-context reading (§3.1, §3.3); D004 keeps melodic approach
and harmonic formula separate so neither overrides the other.

### 7.5 Superseded implementation references
Several source docs (`lester_…`, `ijzerman_…`, `baroque_plan.md`, `motif_study.md`,
the `partimenti_*` notes) cite module paths — `voice_checks.py`, `harmonization.py`,
`planner/schemata.py`, `figured_bass.py` — and an "Andante" project, and
`counterpoint_rules.md` carries Andante's "ComposerMind" profiles (Appendix A). These are **predecessor-project
references and do not exist in current serenda `src/`**; they are retained in the
source docs as historical pointers only. This synthesis cites serenda concepts by
*concern* (and by law id), not by stale path. The live contrapuntal-function
vocabulary and its YAML cost data (`data/texture/functions.yaml`) are confirmed
present. *(Corrected 2026-09-15: no longer true — that vocabulary and `data/texture/*.yaml` were
excised at `86f059ca`; see §5.5.)*

### 7.6 Galant-schema source divergences
Two source docs describe three constructs differently; the engine must pick one
form, not blend them. §3.5/§3.6 record both readings — collected here:
- **Prinner.** baroque_theory: melody ❻-❺-❹-❸ over bass ④-③-②-① (parallel 10ths,
  the descent on *top*) — **adopted**. IJzerman labels the lines inversely (bass
  6-5-4-3, upper 4-3-2-1), which would put the "upper" voice below the bass; read
  as a slip.
- **Fenaroli.** IJzerman: bass 1-7-1-2 (tonic neighbour) under a 5̂ upper pedal.
  baroque_theory: ascending bass ⑦-①-②-③ under a moving ❹-❸-❼-❶ melody. Genuinely
  different shapes — not two notations of one pattern.
- **Phrygian cadence.** Baroque *Phrygian half cadence* iv⁶–V (bass ♭6̂–5̂,
  baroque_theory) vs *modal* Phrygian descent to the tonic (bass ♭2̂–1̂, IJzerman).
  One name, two cadences; §3.6 lists the half-cadence form.

---

## Appendix A — ComposerMind weight profiles

The same rules, re-weighted, are a style. A profile value **overrides** the §2.4
base for that composer (e.g. the hidden-fifth-inner base of 20 relaxes to 15 for
Bach, 8 for galant Telemann). (From `counterpoint_rules.md`; ComposerMind was the
predecessor Andante project's profile mechanism, and Serenda expresses style through
its genre and affect data instead, `data/genres/` and `data/rhetoric/affects/`.)

| Knob | Bach | Handel | Telemann (galant) |
|---|---|---|---|
| parallel-fifth penalty | 100 (the profile's stand-in for the §2.4 hard ∞) | 100 | 100 |
| hidden-fifth-inner penalty (§2.4 base **20**) | 15 | 10 | 8 |
| brief voice-crossing | 3 (very tolerant) | 8 | 2 |
| subject-fragment reward | 25 (high) | 15 | — |
| implied-voice reward | 30 (master of compound melody) | — | — |
| homophonic / clear-harmony bonus | — | 10 | — |
| sequential bonus | — | — | 20 |
| parallel-thirds bonus | — | — | 5 |
| leap tolerance | steps preferred (0.8) | high (0.9) | tuneful (1.2 singability) |

---

## Appendix B — Quick-reference tables

**Interval classification**

| Interval | Semitones | Type |
|---|---|---|
| unison / octave | 0 / 12 | perfect |
| m2 / M2 | 1 / 2 | dissonant |
| m3 / M3 | 3 / 4 | imperfect |
| P4 | 5 | dissonant *against the bass* |
| tritone | 6 | dissonant |
| P5 | 7 | perfect |
| m6 / M6 | 8 / 9 | imperfect |
| m7 / M7 | 10 / 11 | dissonant |

**Motion priority**: contrary (best) → oblique (safe) → similar (careful) →
parallel (forbidden for perfect intervals).

**Doubling priority**: bass-if-root → root → fifth; never the leading tone, a
chromatically altered tone, or the seventh.

**Harmonisation decision order** (a moving bass): sequential pattern (moti di
basso §3.4) → tied bass → chromatic motion → Rule of the Octave (§3.2) → apply
dissonance by phrase position.

---

## Appendix C — Section → source map

| Section | Primary sources |
|---|---|
| §1 Frame | `fux_…` §12, `lester_…` §1/§5 |
| §2 Voice leading | `counterpoint_rules.md`, `baroque_theory.md` Part I/IX, `fux_…`, `lester_…` §1/§5/§6 |
| §3 Harmony | `partimenti_rule_of_octave.md`, `partimenti_regole.md`, `ijzerman_…`, `baroque_theory.md` Part II/III/V, `lester_…` §2/§4 |
| §4 Phrase & form | `koch_rules_condensed.md`, `baroque_theory.md` Part IV, `lester_…` §3 |
| §5 Texture & roles | `contrapuntal_role_taxonomy.md`, `counterpoint_rules.md` (fugue), `fux_…` §7, `baroque_theory.md` Part VII/X |
| §6 Ornament & expression | `cpe_bach_rules.md`, `baroque_theory.md` Part VI/VIII |
| §7 Reconciliation | all (conflict points) |

---

*Synthesised 2026-06-28 from the ten Tier 6 reference documents listed in the
header. This file deduplicates and reconciles; the source files retain the full
detail and the verbatim citations.*
