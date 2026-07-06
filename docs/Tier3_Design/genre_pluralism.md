# Genre pluralism — the composition_model space (Baroque domain)

*Design note / thesis, opened 2026-06-22. Status: PROPOSAL, awaiting
operator ruling. The parent of
[prelude_probe.md](prelude_probe.md) (its first instance) and the
formalisation of [genre_phases.md](../../genre_phases.md). Scope:
**strictly the Baroque domain** — keyboard, chamber, vocal and
concerted — and nothing later or non-Western.*

---

## 1. The crux

Today the engine has one formal grammar. The genre YAML already names the
hook — `composition_model: imitative`
([full.genre.yaml](../../data/genres/full.genre.yaml)) — but it has
exactly one value, so every output is an invention of one flavour. The
whole of genre pluralism is: **`composition_model` is not a per-genre
label, it is a small closed set of *grammars*, and `genre` is a richer
parameter layer on top.** Many genres share one model.

A `composition_model` fixes a **spine** (the invariant given), declares
how the **surface relates** to it, and what **governs time**:

> model = (spine, relation, time-governor)

In the Baroque the time-governor is almost always the **tonal harmonic
journey** — so every in-scope Baroque model is distinguished by its
*spine* and *relation* alone. (The one model that would pivot the
time-governor — text-driven declamation, governed by prosody — is
out of scope by charter; see §1a.)

## 1a. Charter — operator rulings (2026-06-22)

GP-1 through GP-4 are ruled. The result bounds the whole programme:

- **Sérenda is a self-contained instrumental keyboard engine.** Ontology
  fixed at `notes + harmony + metre + voices`. **No text, no expanded
  forces (the harpsichord RH/LH pair stands), no borrowed external
  melodies.**
- **The outer ring is out of scope (GP-3).** That removes *text-driven*
  and the concerted cases — and also *cantus-firmus* (a chorale prelude
  exists to elaborate a tune the listener recognises; a generated cantus
  firmus loses the genre and still needs an external-tune input).
- **The Text axis is dropped (GP-1).** With it the *homophonic/continuo*
  model collapses: its genres are vocal; the instrumental remainder is a
  chordal *texture*, which lives on the Texture axis, not as a model.
- **Result: five in-scope models** (§4) — imitative (built), figuration,
  periodic, variation/ground, and *keyboard-only* sectional. The
  keyboard suite/partita endgame survives as an *assembly* (§5) over
  these, needing no surgery.
- **No A004 tension (GP-4, §9).**

## 2. Three axes, not one — and two that mark the charter boundary

[genre_phases.md](../../genre_phases.md) already named three orthogonal
axes. `composition_model` formalises the first:

- **Form** = `composition_model` — the spine-grammar (this document).
- **Texture** = voice count and contrapuntal strictness (2-voice → 3 →
  free/mixed → homophonic). Orthogonal: a 2- and a 3-voice fugue share
  the *imitative* model.
- **Idiom** = national style (French agréments, Italian diminution,
  German synthesis). Orthogonal: a French and an Italian prelude share
  the *figuration* model.

A genre is a point in (Form × Texture × Idiom × parameters). That is why
the work is bounded: **a new model is a milestone; a new genre inside an
existing model is a YAML.**

Widening past the keyboard would expose **two further axes that
genre_phases could omit because it was implicitly harpsichord-bound — and
these two axes are exactly where the charter (§1a) draws its boundary:**

- **Forces** = the instrumental/vocal scoring. Today `Scoring` is a fixed
  harpsichord RH/LH pair ([driver.py](../../src/driver.py),
  `harpsichord_scoring`). A concerto needs solo-vs-tutti; a trio sonata
  needs two trebles + continuo. **Out of scope (GP-3):** Forces stays
  fixed at the harpsichord pair.
- **Text** = an underlaid text with prosody and syllable/melisma setting.
  Absent from all keyboard music; mandatory for aria, recitative, chorus.
  **Out of scope (GP-1).**

Holding these two fixed is what keeps the ontology at `notes + harmony +
metre + voices` and confines the programme to the inner ring.

## 3. The models compose

The Baroque models are a **basis**, and real genres are often
*combinations* of them, via two combinators:

- **sectional** (§4) nests/sequences other models *inside one movement* —
  a (keyboard) French overture is a chordal slow section + an *imitative*
  fast section; a toccata threads free *figuration* through brief
  *imitative* points.
- **assembly** (§5) sequences whole *movements*, each with its own model —
  a suite or partita: a *figuration* prelude followed by *periodic*
  dances.

So a keyboard chaconne = *variation/ground* (the bass) + free
counterpoint (the varied surface). The catalogue is the alphabet; genres
are words.

## 4. The Baroque composition_model catalogue (in-scope)

The five models inside the charter (§1a). All sit in the core ontology;
none needs Text, expanded Forces, or a borrowed tune.

| model | spine | relation | governs time | keyboard genres | status |
|---|---|---|---|---|---|
| **imitative** | a subject | imitation | harmonic journey | fugue, invention, sinfonia, ricercar, canzona, capriccio | **built** |
| **figuration** | a progression | continuous figure | harmonic journey | prelude, moto perpetuo, toccata figuration | M1 — [prelude_probe.md](prelude_probe.md) |
| **periodic** | a metric gait | symmetric phrasing in binary form | binary tonal motion (I→V ‖ V→I) | the suite dances — minuet, gigue, bourrée, gavotte, sarabande, allemande, courante | M2 |
| **variation / ground** | a fixed bass/harmonic substrate | a freshly composed surface each cycle | the ground's cycle | chaconne, passacaglia, folia, partite diverse | M3 (most native; §9) |
| **sectional** | a return/contrast of blocks | alternation & return | key plan over blocks | toccata, fantasia, praeludium (*as wholes*), rondeau, keyboard French overture | M4 (keyboard-only) |

Excluded by charter (§1a): **cantus-firmus** (needs a borrowed tune),
**homophonic/continuo** (collapses to a Texture once Text is OOS),
**text-driven** (Text OOS), and the **concerted** cases of sectional
(Forces OOS).

Notes on the boundaries (to forbid category errors):

- **figuration vs homophonic** (the demoted one): figuration spins a
  self-perpetuating *figure* that *is* the content (the C-major prelude
  has no tune); homophony carries a *melody* over a subordinate bass.
  Since homophony is OOS, its instrumental shadow is just a chordal
  texture under figuration/periodic.
- **periodic vs sectional.** A binary dance is sectioned, but its
  organising principle is the *metric gait + phrase periodicity*;
  sectional proper is organised by *block contrast and return*.

## 5. Assembly is above the models, not one of them

A suite or partita is a **container**: it sequences movements, each
carrying its own `composition_model`. Assembly adds key-unity-across-
movements and deliberate inter-movement contrast — a level above this
document, not a value of `composition_model`. It is **in scope**: a
keyboard suite (a *figuration* prelude + *periodic* dances) needs no
surgery, only the in-scope movement models plus a container. The vocal/
concerted containers (cantata, concerto) are out by charter (§1a).

## 6. Cross-cutting techniques that are NOT models

> **Delivered (genre_taxonomy.md Phase 1).** This §6 ruling is now enforced in
> code: `FortspinnungModel` was retired from the `MODELS` registry and re-homed
> as the **`fortspinnung` idiom** on the figuration Form. The "surface relation"
> the ruling names is exactly the canonical **Idiom** vector of
> [genre_taxonomy.md](genre_taxonomy.md) §2 — note the terminology reconciliation:
> that plan pins **Idiom = surface manner** (fortspinnung, broken_chord, …), and
> demotes the national idioms below (the old "Idiom = national style") to a
> deferred *parameter*, not a first-class vector.

- **Fortspinnung** (motivic spinning-out) is the Baroque analogue of
  organic development, but it is a *surface relation* used inside
  imitative, figuration and ritornello — not a spine. Do not give it a
  `composition_model`. *(Enforced: it is now the `fortspinnung` idiom.)*
- **The national idioms** (French/Italian/German) are demoted to a deferred
  **`national_style` parameter** (an ornament/diminution bias), not a first-class
  vector (genre_taxonomy.md §2 terminology reconciliation). A French and an
  Italian sarabande are both *periodic*.

## 7. One ring — the charter is the boundary

The charter (§1a, GP-3) cuts the Baroque at the ontology line: only the
**inner ring** is in scope — the five §4 models, all in the
`notes+harmony+metre+voices` ontology. Each costs a planner invariant-set
+ a skeleton builder; some also move the **Texture** axis (free/mixed for
the later dances). This is the whole of solo keyboard Bach.

The **outer ring stays out**: cantus-firmus (an external tune source),
homophonic-when-sung, text-driven, and the concerted cases of sectional
all force the **Forces** or **Text** axes. Reaching them would be a new
input type and a new scoring model — a charter change, ruled against for
now, never drift.

## 8. Build economics and order

Each **model** is one milestone (invariants + skeleton + a driver
branch). Each **genre within a model** is ~a YAML. So the programme is
**four milestones** (one model is built), not ~20 genres. The ratified
order (GP-2), each changing one thing (genre_phases law):

1. **figuration** — the prelude probe ([prelude_probe.md](prelude_probe.md)).
   Nearest: reuses the episode renderer; also adjudicates #0070.
2. **periodic** — the dances. The genre_phases "form" rung; reuses the
   harmonic/cadence spine, introduces the metric-gait identity.
3. **variation/ground** — chaconne/passacaglia. The most engine-native
   model (§9), not the most fraught.
4. **sectional** — keyboard toccata/fantasia/French overture/rondeau.
   Uses the two combinators (§3) over already-built models.

After M4, the **assembly** container (§5) yields the keyboard
suite/partita — the endgame, within charter.

## 9. No A004 tension — variation/ground is the most native model (GP-4)

An earlier draft claimed A004 ("repeats are performance, not
composition") collides with variation/ground. It does not — that was a
terminology error, now retracted.

A **repeat** (A004's sense) is the *identical notes* sounded again under a
repeat sign: a performance instruction. A chaconne does not repeat in that
sense. What recurs is the **ground** — a fixed bass/harmonic substrate —
while the **upper voices are freshly composed every cycle**. The
recurrence is of a *substrate*, not of *notes*; the variations are
composition. A004 is untouched.

The distinction, kept explicit so the two never blur again:

- **Dance ‖: :‖** — identical notes again → **performance** (A004). The
  composition emits each binary half once and marks it repeated.
- **Chaconne ground** — a fixed harmonic template each variation is
  composed *against* → **composition**, not a repeat.

And a ground is exactly what Sérenda's harmonic grid already is: a fixed
harmonic substrate the surface is written over. So variation/ground is the
**most engine-native** of the five models, not the one in tension with the
laws.

## 10. Operator decisions — ruled 2026-06-22

- **GP-1 — axis framing: ADOPTED.** `composition_model` is the Form axis
  of a (Form × Texture × Idiom) space; the §4 catalogue is the closed
  Baroque model set. *Text is OOS* — the would-be Text axis is dropped.
- **GP-2 — model order: RATIFIED** (§8): figuration → periodic →
  variation/ground → sectional.
- **GP-3 — ring boundary: OUTER RING OOS** (§1a, §7). Sérenda is a
  self-contained instrumental keyboard engine; Forces fixed at the
  harpsichord pair, no borrowed tunes.
- **GP-4 — A004: NO TENSION** (§9). "Repeat" (identical notes, repeat
  sign) was conflated with "ground" (a composed substrate); retracted.
  Variation/ground is laws-clean and the most engine-native model.

## 11. Coupling, the refactor, and the data/code boundary

A code review (2026-06-22) mapped how tightly the engine is bound to the
imitative model. The finding: **invention-coupled at the top, already
model-neutral at the bottom.**

- **The spine is genre-agnostic and reused** — `arc_planner`,
  `key_planner`, `cadence_planner` (it already emits the figuration
  skeleton: interior cadences + final PAC), `harmonic_planner`, the
  episode and cadence renderers, the checker, humanisation. The keystone
  proof: `episode_renderer`'s `pair: GeneratedSubjectPair` argument is
  *dead* (read nowhere — the body renderer is already model-blind). The
  `composition_model` field is likewise inert (read in no `.py`). The seam
  was designed for and never finished; the refactor *finishes* it, it does
  not cut a new one.
- **The coupling concentrates in three seams:** ① input
  (`brief_resolver` throws on a YAML lacking the imitative knobs;
  `subject_generator.generate()` runs answer+CS+pair-gate unconditionally
  and cannot emit a bare figure seed), ② plan assembly (`formal_planner`'s
  universally-imitative invariants), ③ driver orchestration
  (`compose()` hardcodes exordium→entries→cadences→episodes). Plus one new
  capability every non-imitative model needs: a **content generator**
  (episode *placement* is agnostic, but episode *content* is a
  `PairedSkeleton` carved from the subject).

**The models are data-driven *code*, not data.** A `composition_model` is
a grammar (code: a strategy); a genre within a model is data (a YAML). The
data/code line *is* the genre/model boundary (§8). Full data-drive would
mean a composition-DSL — the over-generalisation trap
([[corpus-learning-postmortem]], Strasheela recon). The A001-clean design
is **registry dispatch** on `composition_model` (declarative strategy
selection); the branch-in-place alternative (`if composition_model == …`
through resolver/driver) is the A001 *violation*. So A001 argues for the
refactor. A data-ward sub-goal: make the plan-invariants a **declarative
registry** each model subsets — selection is data, predicate bodies stay
code.

**Staged recommendation (cost and risk both lowest in this order):**

1. **Probe 1 branch-in-place, now** — cheapest path to the one thing
   everything is gated on: does a non-imitative piece sound like a
   distinct genre?
2. **If Probe 1/2 validate → do the strategy refactor, before model #2**
   (periodic). The dividend is real because the spine is already factored;
   the risk is low because the seam half-exists. Refactoring here freezes
   the working invention path behind the interface instead of re-touching
   it four times.
3. **Models 2–4 land on clean rails.**

The refactor pays iff the programme proceeds; the programme proceeds iff
the music works — so prove the music before buying the rails.

## 12. Portability — the era boundary (keep the door open, don't build through it)

The forward test: a future *Classical* or *Renaissance* Sérenda must not
hit "model too constrained." There are two future ports and **two
different walls.**

- **Classical** is the *same functional-tonal substrate* as Baroque. The
  spine (§11) transfers untouched; the port needs only new *grammars*
  (sonata-allegro, rondo, theme-and-variations) — new `composition_model`
  code units. The strategy refactor unblocks Classical **fully**, and that
  is within our power to guarantee now.
- **Renaissance** is **modal**: no functional dominant, modal cadences,
  musica ficta, intervallic species counterpoint. Its wall is *below*
  `composition_model` — our harmonic substrate is functional-tonal to the
  bone (`HarmonicSlot` is `function ∈ {T,PD,D}` + numerals + raised
  leading tones; `harmonic_planner` builds dominant preps and V/V). No
  generality in the model port reaches it, because the era-boundary is the
  *substrate*, not the grammar.

So portability needs pluggability at **two levels**: the model level
(`composition_model` strategy) **and** the substrate level (a swappable
harmony / voice-leading provider). Two cheap rules — naming and typing
discipline, not machinery — bake in the insurance:

- **R1 — shared types carry no Baroque section vocabulary.** Today
  `FormalPlan` *enumerates* `entries`/`episodes`/`cadences` — that is the
  leak. Generalise it to **a sequence of model-defined typed sections**:
  the engine knows "sections in time," each model brings its own kinds (a
  sonata model defines *its* exposition/development as *its* types). This
  single move is what prevents "model too constrained."
- **R2 — harmony/voice-leading is reached through a provider seam,
  labelled tonal-functional, replaceable by modal.** Do not smear T/PD/D
  through the spine; route it through one provider a future modal port
  swaps. The grid is already consumed via a narrow interface (`slot_at`,
  chord context) — the rule is *do not widen the tonal assumptions past
  it.*

**Do not speculatively build Classical/Renaissance hooks** — that is YAGNI
and the same over-generalisation trap as the DSL. R1/R2 turn a Renaissance
port from *re-architect everything* into *replace one labelled provider +
add grammars*: bounded, not blocked. That is the most a responsible design
promises without guessing at music it has not met.

---

*First instance:* [prelude_probe.md](prelude_probe.md) (the `figuration`
model). *Foreshadowed by:* [genre_phases.md](../../genre_phases.md) (the
climb) and [templates/imitative.md](templates/imitative.md) (the template
structure this gives further members).
