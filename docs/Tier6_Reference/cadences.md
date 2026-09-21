# Cadence Catalogue — Baroque Research Reference

The researched superset behind Sérenda's cadence engine: the cadence types,
contrapuntal substrate, galant realisation schemata, decorative "tells", and the
strength/placement hierarchy of late-Baroque / galant cadential practice.

**Status:** Reference. This document is the *theory*; it does not by itself
change behaviour. The live engine is `data/cadences/policy.yaml` +
`data/cadences/templates.yaml` (loaded by `src/cadence/`), and currently
realises a strict subset (see §9). The design notes that turn this into the
shipping policy are `docs/Tier3_Design/cadence_notes.md`; the renderer/planner
contracts are `docs/Tier4_Specs/cadence_renderer.md` and
`cadence_planner.md`.

**Companion references:** `clausulae.md` (the voice-clausula table, not
duplicated here), `partimenti_schemas.md` (the galant phrase schemata that
*approach* cadences — Prinner, Fenaroli, Indugio, Ponte).

**Notation.** Scale degrees are 1–7 in the local key. Soprano (upper) motion is
written `S: 2→1`; bass `B: 5→1`. A "clausula" is one voice's stereotyped
cadential motion (§3). Strength is a 1–5 scale, 5 = full final stop (§2),
matching `CADENCE_STRENGTH_*` in `common/constants.py`.

---

## 0. Orientation: what a catalogue is *for*

A cadence is not one object. It is the intersection of three independent
choices, and the reason the current engine sounds same-y is that the three are
collapsed:

1. **Function** — *what the cadence does to the phrase* (closes it, half-opens
   it, evades it). This is the Roman-numeral / Caplin layer (§4).
2. **Counterpoint** — *how the individual voices move* into the goal. This is
   the clausula layer (§3): a cadence is a *bundle* of per-voice clausulae, and
   the bundle's membership is what actually sets the strength.
3. **Realisation** — *the surface gesture* that dresses the function: simple,
   compound, doubled, trilled; with or without a suspension, hemiola, 6-4
   appoggiatura. This is the galant *cadenza* schema layer (§5) plus the
   decorative tells (§6).

The same function (a PAC) can wear many realisations; the same realisation
(a 4-3 suspension) can decorate many functions. Keeping the three axes
orthogonal is the whole point — it is the cadence-specific form of D004
(*separate melodic approach from harmonic formula*).

---

## 1. The two lenses: function and counterpoint

Baroque theory describes cadences twice over, and Sérenda needs both.

- **The figured-bass / Roman-numeral lens** (Rameau onward, and the partimento
  *regole*) names the harmonic motion: V–I, V–vi, IV–I, iv6–V. This is how the
  *harmonic grid* thinks, and it is what `policy.yaml`'s `roman_numerals`
  implicitly encode.
- **The contrapuntal / clausula lens** (Renaissance *clausulae*, surviving into
  Fux and the partimento *moti*) names each voice's stereotyped step:
  the soprano's 7→1, the tenor's 2→1, the bass's 5→1. A cadence "happens" when
  enough of these arrive together. Walther's *Musicalisches Lexicon* (1732)
  still defines cadences this way.

The clausula lens is the more useful generative primitive, because it is
*compositional* (you build a cadence by selecting voice motions) rather than
*analytical* (you label a chord progression after the fact). It is also what
lets a 2-voice texture be honest: a 2-voice cadence is literally *cantizans +
bassizans*, no inner voices implied.

---

## 2. Punctuation hierarchy — degrees of closure (Riepel)

Joseph Riepel (*Anfangsgründe*, 1750s; Hill trans.) frames cadences as
**punctuation**, ranked by concluiveness, exactly as Sérenda's `strength`
field wants:

| Riepel term | Punctuation analogue | Closure | Sérenda strength |
|---|---|---|---|
| *Cadenz* (vollkommen) | full stop `.` | complete: tonic close, soprano on 1 | 5 (final), 4 (strong medial) |
| *Cadenz* (unvollkommen) | semicolon `;` | authentic but weakened (IAC) | 3–4 |
| *Absatz* (half cadence) | colon `:` | open: rests on the dominant | 2 |
| *Comma* | comma `,` | light melodic breath, no real stop | 1 |
| *Caesura* | (line break) | metric articulation only | 0–1 |

The factors that **raise** closure (and so strength), cumulative:

1. **Soprano on 1** at the goal (a *perfect* close) — vs. 3 or 5 (imperfect).
2. **Both outer chords in root position** (bass 5→1, root-position I).
3. **The 3–2–1 (or 7–1) soprano descent** into the goal (Riepel: progressions
   through 3–2–1 are "more conclusive").
4. **Goal on a metric downbeat** (not beat 2 — see the live bug in
   `cadence_notes.md`'s analysis: weak finals land off the downbeat).
5. **Length / breadth** of the tonic arrival (a held dotted-minim vs. a passing
   crotchet).
6. **A preceding dissonance** resolved onto the goal (suspension, 6-4) — adds
   weight and "finish".

Strength is *inverse to distance from the end*: only the final close is a full
stop; interior joints are deliberately weakened so the music keeps moving. This
is the principle the catalogue must encode, not a fixed per-piece pattern (D005).

---

## 3. The clausula substrate (voice formulas)

Full table in `clausulae.md`; the cadence-relevant essentials:

| Clausula | Voice | Major | Minor | Role |
|---|---|---|---|---|
| **Cantizans** | upper | 7→1 (raised LT) | ♯7→1 | the "leading" voice; defines authentic closure |
| **Tenorizans** | inner/upper | 2→1 | 2→1 | melodic closure to tonic |
| **Bassizans** | bass | 5→1 (or 4–5–1) | 5→1 | harmonic root motion; the "stop" |
| **Altizans** | inner | 4→3 | 4→♭3 | the suspension voice (the 4-3) |

**Closure by combination** (the strength algebra):

| Clausulae present | Result |
|---|---|
| cantizans only | weak / rhetorical pause |
| bassizans only | harmonic stop, no melodic closure |
| cantizans + tenorizans | clear melodic closure, weak harmonic |
| **cantizans + bassizans** | **authentic cadence** (the minimum PAC/IAC) |
| + tenorizans | full cadence |
| + altizans (4-3) | heightened, "learned"; the suspension cadence |

The defining substitutions:

- **Soprano on 1 (cantizans-or-tenorizans → 1) = perfect**; soprano on 3 or 5 =
  **imperfect** (IAC).
- **Phrygian**: closure driven by the *tenorizans* over a bass ♭2→1 (or the
  bass semitone ♭6→5 of the iv6→V half close), not by a 5→1 bassizans. See §4.
- **Plagal**: the bassizans variant where the bass leaps a *descending fourth /
  ascending fifth from a third below* — historically the IV→I "amen" motion.

This is the canonical generative model: **treat each clausula as a unary
per-voice constraint; the cadence is the allowed set of simultaneous arrivals;
strength is weighted by the combination + the §2 factors.** No Roman numerals
required at generation time.

---

## 4. Functional cadence taxonomy (the catalogue spine)

Caplin's typology (*Cadence*, 2024), reconciled with the Baroque clausula names.
Caplin's top split is **formal cadences** (they can close a phrase) vs.
**cadential deviations** (they withhold the expected close): deceptive, evaded,
abandoned.

### 4.1 Perfect Authentic Cadence (PAC) — *full stop*
- **Function:** complete close. V–I, both root position, **S on 1**.
- **Clausulae:** cantizans (7→1) **+** bassizans (5→1), usually + tenorizans.
- **Soprano:** 2→1 or 7→1 (or the 3–2–1 descent). **Bass:** 5→1 (often 4–5–1).
- **Strength:** 5 final / 4 strong medial. **Position:** final close; ends of
  sections/halves.
- **Minor:** raised ♯7 (cantizans) mandatory.

### 4.2 Imperfect Authentic Cadence (IAC) — *semicolon*
Same V–I, *weakened*. Three historically distinct sub-kinds — the catalogue
should carry all three, not just the first:
- **(a) Soprano-imperfect:** S closes on **3** (mediant). The current engine's
  only IAC. `S: …→3`, `B: 5→1`.
- **(b) Soprano-on-5:** S closes on **5**. Lighter still; common mid-phrase.
- **(c) Contrapuntal / inverted:** one outer chord inverted — **V6–I** or
  **V–I6** (bass not 5→1). The "running" cadence that does not stop the bass;
  the natural *medial* authentic cadence in continuous textures.
- **Strength:** 3–4. **Position:** phrase ends that must not sound final;
  antecedents; interior joints.

### 4.3 Half Cadence (HC) — *colon*
- **Function:** open; the phrase **rests on V** (no tonic goal).
- **Clausulae:** ends on the dominant; soprano typically 3→2 or 1→2 or 4→5.
- **Bass:** →5 (often 1→5, or the *converging* #4→5, §5).
- **Strength:** 2. **Position:** antecedent of a phrase pair; pre-development.
- Galant sub-types worth carrying: **simple HC** (I–V), **Phrygian HC** (§4.4),
  and the **converging HC** (§5) approached by an Indugio.

### 4.4 Phrygian Half Cadence — *colon, minor colour*
- **Function:** open, minor-mode; the iv6→V half close.
- **Defining gesture:** the **bass semitone ♭6→5** (the "Phrygian step") against
  the soprano stepping **4→5**; outer voices converge to the octave on V by
  contrary motion. Closure is driven by the upper-voice tenorizans/half-step,
  *not* a bassizans.
- **Strength:** 2 (open). **Position:** ends of slow minor movements/sections;
  the classic approach to a following fast movement. **Minor only.**

### 4.5 Deceptive Cadence (DC) — *withheld close*
- **Function:** authentic approach, surprise goal. **V–vi** (major) / **V–VI**
  (minor).
- **Bass:** 5→6 (a step up, *not* the leap to tonic). Soprano resolves normally
  (often →1 over the vi, giving the wistful 3rd-of-vi).
- **Strength:** 1 (evades). **Position:** phrase extension; the "one more time"
  that delays the real close. Caplin: a *deviation*, not a formal cadence.

### 4.6 Evaded Cadence — *broken off* (Caplin; *fuga della cadenza*)
- **Function:** the cadential dominant arrives, then the resolution is
  **abandoned and the cadential progression restarts** — the bass leaps away
  from the expected tonic, the phrase "re-takes" the cadence.
- Distinct from deceptive: deceptive *substitutes* the goal chord; evaded
  *refuses* the goal and loops back. Historically the *fuga della cadenza*
  (Gasparini, Bernhard).
- **Strength:** 0 (no closure). **Position:** episode joints; perpetual-motion
  continuity; the engine already realises "arrival without a close" as its
  passing-modulation demotion.

### 4.7 Abandoned Cadence — *deviation* (Caplin)
- **Function:** the cadential **6-4 fails to resolve** to the root-position
  dominant (the dominant is left, the 6-4 abandoned). A weaker sibling of the
  evaded cadence, internal to the cadential progression itself.
- **Strength:** 0. Carried for completeness; rare as a generated target.

### 4.8 Plagal Cadence — *afterthought*
- **Function:** **IV–I** (or iv–I). Not an opener of closure but a *confirmation
  after* it — the "amen" tag after the real PAC.
- **Bass:** 4→1 (or the contrapuntal bassizans, a third-below leap). Soprano
  often 1–1 or 6–5 or 4–3.
- **Strength:** 2 (weak, afterthought). **Position:** **coda only** — a plagal
  coda *extends the piece past the final close*, so placing it is a form-length
  decision, not a drop-in (see §9).

### 4.9 Comma — *light breath* (Riepel)
- **Function:** the lightest punctuation: a brief melodic/harmonic pause that
  articulates a *sub-phrase* without stopping. Often a weak I–V–I or a 7→1 over
  a quick 5→1 that does not feel like a cadence.
- **Strength:** 1. **Position:** within phrases, between motifs — the rung the
  current engine is missing entirely (every interior joint is currently ≥4).

---

## 5. Galant realisation schemata (the *cadenza* family)

The functional cadence is *realised* as a surface gesture. The partimento
tradition (Durante, Fenaroli; codified by Gjerdingen and Sanguinetti) names a
graded family of authentic-cadence realisations, from plain to ceremonial. These
are the **realisation templates** — the same V–I function dressed at increasing
weight.

### 5.1 Cadenza semplice (*simple*)
- The bare cadence: bass **5→1** (or 2–5–1), one harmony per goal, **no 6-4, no
  suspension**. Soprano 2→1 or 7→1.
- One bar. The **light authentic close** — the realisation appropriate to an
  interior joint or a comma-weight close. (Template exists in the repo but is
  unwired — §9.)

### 5.2 Cadenza composta (*compound*)
- The dominant is "compounded" with the **cadential six-four**: over a held bass
  5, the upper voices sound **6-4 then 5-3** — i.e. the 6→5 and the **4→3
  appoggiatura/suspension** resolve onto the dominant proper before I.
- Soprano typically carries the **4–3** (or **3–2–1** with the suspension).
- The standard *expressive* cadence; two bars in slow-ish triple. The repo's
  default for PAC/IAC/DC.

### 5.3 Cadenza doppia (*double*)
- The strongest, most ceremonial. The dominant is **doubled** and bears **two
  successive dissonances** — classically **7–6 then 4–3** (or 9–8 … 4–3) — over
  a prolonged (often two-bar) dominant, the bass typically **4–5–5–1** or a held
  5. Soprano descends through the suspensions (4–3–2 …) to 7→1.
- Reserved for **final** and **important medial** closes. (This is the heavy
  shape the current engine over-uses everywhere — correct *for the final*,
  wrong for every interior joint.)

### 5.4 Cadenza con trillo / *trillata*
- A cadenza (usually doppia or composta) crowned by the **cadential trill** on
  scale-degree **2** (or the suspended 4) over the dominant, resolving 2→1 (or
  the 7-1-2 turn). The trill is the *tell*, not a separate function (§6).
- Brilliant register; final or sectional. The repo's `cadenza_trillata`.

### 5.5 Converging cadence
- A **half-cadence** realisation in which the **outer voices converge by
  contrary motion onto the dominant**: bass rises **#4→5** while soprano falls
  **6→5** (meeting on 5̂). The characteristic goal of the **Indugio**
  (`partimenti_schemas.md`).
- Ends open on V; strength 2. The galant idiom's most teleological HC.

### 5.6 Comma / cadenza fuggita (light & evaded realisations)
- The **comma** realises §4.9: a 1-bar light gesture, soprano 7→1 over a quick
  bass 5→1, *not* broadened.
- The **fuga della cadenza** realises §4.6: the soprano arrives at the cadential
  2 (or 7) but the bass leaps away instead of to 1, restarting.

### 5.7 Cadenza grande (grand stepwise descent)
- A long final flourish: the soprano **stepwise 6–5–4–3–2–1** descent over the
  cadential bass, landing the tonic on a full bar. A maximal final close;
  carried in the repo (`cadenza_grande`, unwired) for breadth.

### 5.8 Final-cadence clichés (carry as variants)
- **Cudworth cadence:** a galant final formula with the characteristic soprano
  feint (…5–6 over the cadential bass before the 4–3–2–1 close). A recognisable
  final-cadence "signature".
- **Mi–Re–Do (3–2–1) / Do–Ti–Do (1–7–1):** the two stock soprano clausulae for
  the close; 3–2–1 is the more conclusive (Riepel).

---

## 6. Decorative "tells" (the ornamental layer)

Tells attach to a realisation; they do not change the function. They are graded
by the cadence's strength and metre (the more final, the more dressing).

| Tell | What it is | Attaches to | Notes |
|---|---|---|---|
| **4-3 suspension** | altizans 4→3 over the dominant | strong authentic | the commonest cadential dissonance |
| **7-6 suspension** | upper-voice 7→6 over the dominant/pre-dom | composta/doppia | the first dissonance of the doppia |
| **9-8 suspension** | 9→8 over the goal | broad finals | resolves onto the tonic root |
| **2-3 bass suspension** | bass suspended, resolves down | learned style | the inverted suspension |
| **cadential 6-4** | tonic 6-4 appoggiatura over dominant bass | composta/doppia | structurally the heart of the compound cadence |
| **cadential trill** | trill on 2̂ (or 4̂) over the dominant | strong/final | selects the *trillata* realisation |
| **hemiola** | triple-metre 3+3 regrouped 2+2+2 across the cadence | triple-metre strong | broadens the approach; metric, not pitch |
| **appoggiatura** | accented non-chord step into a goal note | any | lightest decoration |

Grading principle: a *comma* takes none; a *semplice* maybe an appoggiatura; a
*composta* takes the 6-4 and the 4-3; a *doppia/trillata* final takes 6-4 +
7-6 + 4-3 + trill (+ hemiola in triple). The current bug is that the engine
attaches the full stack to *every* authentic cadence ≥ strength 4 with no
grading — see `cadence_notes.md`.

---

## 7. Metre

The same clausula re-bars across metres; the catalogue must supply each
realisation per metre, not assume one.

- **4/4, 2/2 (duple):** the reference shapes; suspensions on the half-bar.
- **3/4 (triple):** the cadenza re-bars so the tonic lands on a downbeat dotted
  minim; the **hemiola** is *native* here (the 2-bar cadential hemiola).
- **3/8 (simple triple — #0476), 6/8, 9/8, 12/8 (compound):** the dance/fast
  genres. Each needs its own re-barring of the cadenza — currently **absent**
  (only 3/4 and 4/4 exist).
- **2/4:** light dances. Also absent.

A cadence template is therefore a `(schema, metre)` pair, as the repo already
keys them — the gap is coverage, not structure.

---

## 8. Consolidated catalogue grid (the target)

Function × realisation × strength × position. ✅ = live in the repo today,
⚠️ = template present but unwired, ❌ = absent (see §9 for the audit).

| Function (§4) | Clausula bundle | Galant realisation(s) (§5) | Strength | Primary position | Metres needed |
|---|---|---|---|---|---|
| PAC | cant + bass (+ten) | semplice / composta / doppia / trillata / grande | 5, 4 | final; section/half end | all |
| IAC sop-3 | cant + bass, S→3 | semplice / composta | 4, 3 | medial; antecedent | all |
| IAC sop-5 | cant + bass, S→5 | semplice | 3 | mid-phrase | all |
| IAC contrapuntal | V6–I / V–I6 | semplice | 3 | running medial | all |
| HC simple | →5 | semplice (open) | 2 | antecedent | all |
| HC converging | #4→5 / 6→5 | converging | 2 | post-Indugio antecedent | all |
| Phrygian HC | ♭6→5 bass, 4→5 sop | phrygian | 2 | minor section end | all (minor) |
| Deceptive | 5→6 bass | composta-onto-vi | 1 | phrase extension | all |
| Evaded | dominant, bass leaps away | fuga della cadenza | 0 | episode joint | all |
| Abandoned | 6-4 unresolved | (deviation) | 0 | internal | all |
| Plagal | 4→1 (IV–I) | plagal tag | 2 | **coda only** | all |
| Comma | 7→1 over quick 5→1 | comma | 1 | sub-phrase breath | all |

Decoration (§6) is an orthogonal column: each cell selects a *graded* subset of
{appoggiatura, 6-4, 4-3, 7-6, 9-8, trill, hemiola} by strength + metre.

This grid is the **target spec**. Turning it into `policy.yaml` +
`templates.yaml` (which cells to ship, in which order, with which checkers) is
the job of the design doc, not this reference.

---

## 9. Gap analysis — research vs. the live engine

What `data/cadences/` ships today, measured against §8:

**Live (wired & reachable):** PAC, IAC (soprano-3 only), HC, Phrygian HC,
Deceptive — via 5 templates: `cadenza_composta`, `cadenza_doppia`,
`cadenza_trillata`, `half_cadence`, `phrygian_cadence`. Tells: 4-3 (rendered),
trill (selects trillata), hemiola (traced but inert).

**Present but dead (templates in the file, referenced by nothing):**
`cadenza_semplice` (§5.1 — the missing light close), `comma` (§4.9/§5.6 — the
missing light breath), `cadenza_grande` (§5.7).

**Declared but unrenderable:** `PLAGAL` is named in `policy.yaml` (the `coda`
slot) but is **not** in `CADENCE_TYPES`, has no template, and no
`CADENCE_TEMPLATE_FOR_TYPE` entry — it would assert if a model ever placed the
`coda` slot. A comment, not a cadence.

**Absent entirely:** IAC soprano-5 and contrapuntal/inverted IAC (4.2b/c);
evaded (§4.6) and abandoned (§4.7) as realisations; the converging cadence
(§5.5); the Cudworth/final clichés (§5.8); all compound and duple metres (§7);
real differentiation of the 7-6/9-8/2-3 suspensions (the renderer collapses all
suspension types to a single +1-step preparation); a working hemiola.

**Stubs:** suspension-type differentiation and hemiola realisation are both
deferred to the post-v1 harmonic grid.

The two highest-value, lowest-cost additions the research surfaces: the
**light realisations already sitting unwired** (`cadenza_semplice`, `comma`) —
which need *policy wiring*, not authoring — and a **graded tell selection** so
not every cadence wears the full ceremonial stack.

---

## Sources

**Web sources consulted (2026-06):**

- [William E. Caplin, *Cadence: A Study of Closure in Tonal Music* (OUP, 2024)](https://global.oup.com/academic/product/cadence-9780197782163) — and the [ZGMTH review](https://www.gmth.de/zeitschrift/artikel/1237.aspx); the formal-cadence vs. cadential-deviation typology (PAC/IAC/HC; deceptive/evaded/abandoned).
- [Robert Gjerdingen, *Music in the Galant Style* (OUP, 2007)](https://global.oup.com/academic/product/music-in-the-galant-style-9780195313710) ([Google Books](https://books.google.com/books/about/Music_in_the_Galant_Style.html?id=yyJnDAAAQBAJ)) — the galant cadence schemata and *cadenza* family.
- [Open Music Theory — Galant Schemata: opens and closes](https://openmusictheory.github.io/schemataOpensAndCloses) and [Galant Schemas](https://viva.pressbooks.pub/openmusictheory/chapter/galant-schemas/) — schema event/stage structure.
- [earlymusicsources.com — Cadences](https://www.earlymusicsources.com/youtube/cadences) and [Riepel](https://www.earlymusicsources.com/youtube/riepel) — clausulae (cantizans/tenorizans/bassizans/altizans), evaded cadence (*fuga della cadenza*), Phrygian.
- [Essays on Music — Clausulæ](https://essaysonmusic.com/clausulae/) — the clausula definitions and the plagal bassizans.
- [Joseph Riepel's Theory of Metric and Tonal Order (Hill trans., Pendragon)](https://api.pageplace.de/preview/DT0400.9781576472583_A42901842/preview-9781576472583_A42901842.pdf) — the *Cadenz / Absatz / comma / caesura* punctuation hierarchy.
- [Galant Schemata — Wikipedia](https://en.wikipedia.org/wiki/Galant_Schemata); [Cadence — Wikipedia](https://en.wikipedia.org/wiki/Cadence).

**Key reference works (standard, used to fill voice-leading detail):**

- Giorgio Sanguinetti, *The Art of Partimento* (OUP, 2012) — the *cadenza
  semplice / composta / doppia* grading and bass motions.
- J. G. Walther, *Musicalisches Lexicon* (1732); A. Ornithoparchus, *Musice
  active micrologus* (1517) — historical clausula terminology.
- In-repo: `clausulae.md`, `partimenti_schemas.md`, `baroque_theory.md`.
