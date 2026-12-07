# Tier3_Design — The Surface Algebra (a new sub-genre in minutes, not hours)

> **DORMANT / partly OVERTAKEN 2026-08-14 (VM migration, #0280).** The "nine models" inventory below is
> stale: the VM migration (commit 2bf281de) deleted the `figuration`, `fortspinnung`, `variation`,
> `sectional`, and `prelude_arch` models (and #0280 the `length_authority` scaffolding), leaving five —
> `imitative`, `periodic`, `ritornello`, `device_schedule`, `canon`. The `device_schedule` VM now owns
> per-span note-making, which realises much of this doc's thesis. Read the deleted-model path list below
> as historical.
>
> **Roster corrected 2026-09-15.** The five above is itself stale: `prelude_arch` was restored on the VM
> (`31649c63`, 2026-08-16), `ritornello` was cut entire (`76c3e711`, 2026-09-02) and `canon_engine` was added
> (`2adebc8c`, 2026-09-02). The live `MODELS` (`composition_model/__init__.py:25-42`) are `imitative`,
> `periodic`, `device_schedule`, `canon`, `canon_engine`, `prelude_arch` — so §1's "only four Forms survive"
> note is stale too. "WIRED" below means the `periodic.py:335` branch exists.
> (Corrected 2026-12-07: the 2026-09-15 roster has grown. The live `MODELS` (`src/composition_model/__init__.py`)
> are `imitative`, `periodic`, `device_schedule`, `canon`, `cantus_variation`, `canon_engine`, `prelude_arch`,
> `solo_line`, `sectional`, `manual_pedal`, `ground_variation`, `sectional_itinerary`, `phrase_exchange`; the
> `render_surface` branch is now at `periodic.py:587-607`.)
>
> **Preconditions corrected 2026-09-21 (#0372).** `render_surface` used to assert a `GaitVariant` head
> AND an `AriosoPlan` before any family dispatch, so EVERY recipe was refused for inputs four of the five
> families never read. A precondition now belongs to the primitive that READS the input: `cantabile`
> asserts the plan, `voice_led_cantabile` asserts the head and the plan, and the dispatch asserts neither.
> What that does NOT fix — and what the dance unshelving still owes — is that `voice_led_cantabile` is
> the only registered deployment and it SINGS a planner-drawn head no periodic planner draws. §7.4's table
> (line 210) gave the minuet `sequence_head` instead, wrapping `melody_fill.fill_line`; that wrapper was
> never registered and `fill_line` has no caller, so it is dead code awaiting the design decision
> (`goals: list[GoalNote]` comes from the deleted melody-core arch planner). A default head is a fallback
> and is refused.

> **REVIVED 2026-10-09 for the `scarlatti` genre (renamed `essercizio` 2026-10-11, `data/genres/essercizio.yaml`; operator ruling; the dances stay shelved).** It declares the first
> live `surface:` block -- `two_voice` / `figure_cells` / `sequence_head` / `beat_bass` / `voice_led_veto`
> (`docs/Tier3_Design/scarlatti_genre.md` S4 G3) -- and answers #0372's open question for that genre: the lead line
> is HEAD-DERIVED (the subject generator's Kopfmotiv, D020) and `sequence_head` is registered, `melody_fill.fill_line`
> rebuilt around a measured figure plan (state / restate / free per bar) with the gait's arch anchors as its goals.
> **Interface change (E002):** every DEPLOY entry takes `departure` -- the first lead pitch of the cadence stamp that
> follows the span (`render_surface(departure=...)`, computed by the periodic Form from `driver_pipeline.cadence_notes`)
> -- so a line can arrive at its cadence. New entries: RHYTHM `figure_cells`, DEPLOY `sequence_head`, ACCOMPANY
> `beat_bass` (the gait's bass-line search with a moving preference; since G3d.2p, 2026-10-10, the LEAST-WARNING legal line -- `gait.gait_bass_priced`, each note priced by the checker's `beat_octaves` / `metric_parallels` finders against the lead, `surface.surface_beat_bass_price`, a two-note state -- the motion preference ordering the least-warning lines; the gait keeps `_gait_bass_line`). The §8 "minutes" test is still not the measure
> this revival was built to: it took a corpus study, two primitives and a deployment.

Status: **BUILT & WIRED, LIVE for `essercizio`** (its one `surface:` block, `data/genres/essercizio.yaml`, since
the 2026-10-09 revival above; DORMANT 2026-08-14 to 2026-10-09, when the reconciliation below was written). Originally DESIGN
(E001 — full design before code); it has since been implemented.
Thesis: **a new sub-genre must be a DECLARATION over reusable note-making primitives,
not a new set of renderers.** Today it is the latter, and that is the entire "hours" tax.

> **Reconciliation (2026-08-14).** The design below was built. `src/surface/` carries the five
> family tables and `render_surface` (built and auditioned `6b51e93d`; the full melody-led
> family reached 5 Bob-FIT — build ledger `full-melody-led-family-line-engine-wired`), plus the
> continuo and dance specialisations. It is wired into `periodic.render_body` as a strangler-fig
> OPT-IN: `if brief.surface is not None → render_surface`, else the bespoke `render_gait`
> ([`src/composition_model/periodic.py`](../../src/composition_model/periodic.py)). **It has no
> live caller today.** The melody-led / arioso genres that exercised it were excised under D3
> (`eef62753`; `periodic.py` records *"no genre having declared idiom: arioso"*), and the
> figuration genres this doc's §5 once claimed (prelude, fortspinnung) went instead to the **VM**
> — the `device_schedule` Form + the `src/realizer/` recipe executor (VM migration COMPLETE
> `2bf281de`). The two note-making engines now split cleanly: **VM = figuration + contrapuntal;
> surface algebra = homophonic / melody-led / dance / continuo.** The surface algebra's
> acceptance test (§8) is therefore unproven on a *shipping* genre. Its natural next user is the
> dance family — **currently SHELVED (operator 2026-08-14)**. Sections below are the original
> design; inline **[2026-08-14]** notes reconcile the load-bearing stale parts.

Lineage: this is not greenfield. `src/realizer/` (the recipe-driven figuration realizer,
`docs/Tier3_Design/recipe_driven_realizer.md`) is **already** a declarative primitive
library — a `_REALIZERS` table (`realize_broken_chord`/`realize_scale`/`realize_osc_axis`/
`realize_hold`), a `RealizeCtx` bundle, `pack_runs`, a `realize_companion` second voice, and
the shared `spell_and_emit` tail. It stops at **figuration figures**. The surface algebra
generalises that same pattern to the whole note-making layer, so the composition_model's
`render_body` becomes ONE recipe-driven dispatch instead of nine bespoke ones.

Owner rulings this completes: **A002** (same engine for all transforms), **A003** (rules are
data), **A001** (declarative dispatch), **D005** (compute patterns from a budget, don't
predefine variants). Spine, harmony, cadence, and spelling already obey them; the **surface
is the last unshared layer**.

---

## 1. Problem and root cause

The composition_model layer already shares everything ABOVE the notes: `plan_spine`
(key-journey + cadences), `plan_harmonic_grid`, the cadence engine, `subject_source`,
`spell_and_emit`, `find_pair_parallels`, the register-seating primitives (`_skeleton`). What
is NOT shared is **note-making**: each of the nine models has its own `render_body`
(`composition_model/{imitative,figuration,fortspinnung,periodic,variation,sectional,
ritornello,prelude_arch,device_schedule}.py`), each hand-wiring a bespoke pile of renderers
(`render_figuration`, `render_spun_span`, `render_gait`, `render_melody_core`, `render_arioso`,
`render_gait_development`, …).

> **[2026-08-14]** This inventory is the problem as it stood at design time. Since then the six
> genre-less Form families were excised (D3, `eef62753`) and figuration collapsed onto the VM, so
> only four Forms survive: `device_schedule` (the VM), `periodic`, `imitative`, `canon`.
> `render_body` is now defined once on `composition_model/base.py`; `RawNote`/`RawVoices` and
> `spell_and_emit` moved to `src/emission/emit.py`. The root-cause argument is unchanged — the
> surface remained the last unshared layer among the survivors, which is why the algebra was
> built for the homophonic/melody-led half.

**Root cause (one sentence):** the note surface is produced by **per-genre renderers**, not by
**per-genre CONFIGURATIONS of shared primitives**, so every new sub-genre re-implements —
and re-debugs — the same four things (rhythm, melodic deployment, accompaniment texture,
voicing/register), rediscovering register seating, chord-tone semantics, and voice-leading
each time. The arioso cost five new modules and a 30-minute mole-whack for exactly this
reason (build ledger: `arioso-prelude-idiom-built`; the mole-whack was register/chord-tone/
voice-leading — all things a shared primitive would own once).

---

## 2. Goal and non-goals

### 2.1 Goal
A **surface algebra**: a small library of composable note-making primitives with fixed
interfaces, and a **genre recipe** that selects them. A new sub-genre whose sound is a
combination of existing primitives is a YAML declaration (minutes). One whose sound needs a
new texture is that declaration **plus one ~40-SLOC primitive** — never five modules and a
rediscovery of the substrate.

### 2.2 Non-goals
- **Not** a rewrite of the working layers. Spine, harmony, cadence, subject generator,
  `spell_and_emit`, `find_pair_parallels`, `_skeleton`, and the entire `src/realizer/`
  figuration library stay verbatim — they BECOME the algebra's primitives.
- **Not** a big-bang migration. Strangler-fig: the recipe-driven `render_body` runs
  alongside the bespoke ones, one model migrated at a time, each ear-gated before the old
  path is deleted (A005 gives byte-reproducibility to check equivalence within a run).
- **Not** an idiom/genre-content system. The mined grammar (`device_schedule` figure recipes)
  is the **content** that parameterises the figuration primitives; the algebra is the
  **authored form** it spins through. Consistent with `mined-grammar-is-the-only-way`.

### 2.3 What the goal requires that this does NOT deliver (analysis, not deferral — D014)
- **Musical judgement stays authored + ear-gated.** The algebra makes the ENGINEERING of a
  sub-genre minutes; deciding what it should *sound* like, and the audition, remain a
  conversation (`musical-life-and-no-automated-oracle`). That is where the time SHOULD go.
- **A genuinely novel texture still costs one primitive.** The floor is ~40 SLOC + a
  declaration — minutes, not zero. Escalation: §6, the primitive-authoring discipline.
- **The contrapuntal genres do not fit the lead+accompaniment shape.** Imitative / fugue are
  a solver-voiced N-part texture, not a lead over an accompaniment. The algebra covers the
  **homophonic + figuration + melody-led** genres cleanly; imitative keeps its solver
  `render_body` (or, later, becomes a distinct `contrapuntal` accompaniment primitive). Honest
  boundary — §5.
- **Each primitive must still be built RIGHT** (the tractability lesson): a construction
  contract + a standalone isolation harness, §6. That discipline is paid once per primitive,
  not once per genre — which is the whole point.

---

## 3. Architecture — five families, one engine, a recipe

```
  GENRE RECIPE (YAML, data — A003)
    surface: {rhythm, deployment, accompaniment, voicing}      # + spine from the model
        │
        ▼
  render_surface(recipe, spec, grid, scoring, carry)   ── ONE function, replaces 9 render_body
    frame  = register_layout[recipe.register](consort, spec, grid)      # (5) register
    rhythm = RHYTHM[recipe.rhythm](span=spec, frame, metre, bl)          # (2) rhythm
    lead   = DEPLOY[recipe.deployment](cell, frame, rhythm, grid, spec)  # (3) deployment
    lower  = ACCOMPANY[recipe.accompaniment](                            # (4) accompaniment
                 lead, frame, grid, ranges, voicer=VOICER[recipe.voicing])
    grips  = GRIP[recipe.grip](lead, lower, frame, grid, ...)            # (6) grip  [2026-10-09, G3d]
    notes  = spell_and_emit({0: lead, **lower}, grid, grips)   ── shared TAIL (verbatim)
    assert_in_range(notes, scoring) ; seam_veto(notes, carry)
    return notes, carry
```

Each `RHYTHM`/`DEPLOY`/`ACCOMPANY`/`VOICER`/`register_layout` is a **declarative table**
(A001), exactly like `realize_table._REALIZERS` today. A sub-genre picks one key from each.
The three RNG-free tables are the executor; every choice they need was drawn in the planner
and carried on the spec (A005), unchanged from how `GaitVariant`/`AriosoPlan`/`MinedFigureRecipe`
already work.

---

## 4. The five frozen interfaces (E002)

All keyword-only (L020); all consume/produce the family's existing pre-spelling tuple
`RawNote = (onset, duration, natural_midi, degree)` and `RawVoices = dict[int, list[RawNote]]`
(`src/emission/emit.py` — **[2026-08-14]** was `figuration/_emit.py`; moved when figuration was
excised), so the shared `spell_and_emit` tail is untouched.

**(1) Spine** — *already exists, not new.* `CompositionModel.plan_spine` + `build_spans`
(registry-dispatched by composition_model name). Produces the key-journey, cadence plan,
figuration spans, and `HarmonicGrid`. The algebra reuses it verbatim; the recipe's `spine` IS
the composition_model + its params.

**(2) Rhythm** — a bar's duration cells.
```python
Rhythm = Callable[..., list[list[Fraction]]]      # (*, span, frame, metre, bl) -> per-bar durs
RHYTHM: dict[str, Rhythm]   # "uniform_currency" | "cantabile" | "dotted" | "gait_cell" | "alberti_pulse"
```
Existing instances to extract: `pack_runs`+mined currency (`realizer`), `arioso_rhythm`
(sustain/melisma/sigh), the gait `_phrase_rhythm`.

**(3) Deployment** — the LEAD voice's pitch line from a cell + goals + rhythm.
```python
Deploy = Callable[..., list[RawNote]]   # (*, cell, frame, rhythm, grid, span) -> lead line
DEPLOY: dict[str, Deploy]   # "broken_chord" | "scale" | "osc_axis" | "spin" | "sequence_head" | "voice_led_cantabile"
```
Existing instances: the `realize_*` figure primitives (`realizer/`), `render_spun_span`
(spin), `melody_core.fill_line` (sequence_head), `arioso_fill` (voice_led_cantabile).

**(4) Accompaniment** — the LOWER voices from the realised lead + the grid.
```python
Accompany = Callable[..., RawVoices]    # (*, lead, frame, grid, ranges, voicer) -> lower voices
ACCOMPANY: dict[str, Accompany]   # "companion" | "pulsing_triad" | "alberti" | "walking_bass" | "figure_complement" | "consonant_line"
```
Existing instances: `realize_companion` (support/peer/drone), `arioso_pulse_accompaniment`
(pulsing_triad), the gait bass (`consonant_line`), the figuration bass-complement.

**(5) Voicing + Register** — shared SERVICES injected into (4).
```python
Voicer = Callable[..., tuple[int, ...]]   # (*, candidates, prev, mel, committed) -> parallel-clean voicing
VOICER: dict[str, Voicer]   # "consonant_line" | "voice_led_veto"
register_layout: dict[str, Callable]      # "two_voice" | "keyboard_4voice" | "trio" -> per-voice ranges/frame
```
Existing instances: the gait `_gait_bass_line` consonance line (per-beat `_gait_bass_candidates`,
searched as one line over the span, #0362), the arioso `voice_led_veto`
(`candidate_voicings` ordered by voice-leading cost + `find_pair_parallels`), the
`harpsichord`/`harpsichord4` hand-range split.

**The tail is fixed, not a family:** `spell_and_emit(raw, grid)` → `assert_in_range` →
`seam_veto` (`find_pair_parallels` vs the previous span's carry). Every genre gets it free.

**[2026-10-09, G3d B2] The tail's GRIP CHANNEL** (`docs/Tier3_Design/scarlatti_grips/design.md` S3).
`spell_and_emit(raw, grid, grips=None)`: `grips` is a second `RawVoices` -- the GRIP TONES each
part strikes with its line note (same voice, onset and duration). They never enter `spell_lines`:
`emission.emit.spelled_lines` spells the lines from exactly their old input (so no line pitch can
move), and `emission.grip_emit` then mints each grip tone `Note(..., grip=True)` at its slot window's
MODE in that finished spelling (`theory.grip_spelling.grip_pitch`: the form its pitch class sounds
in the window's lines, else the slot's raise rule); its degree is its chord letter
(`theory.chord_letters`), so bII spells flat. With `grips` None or empty the tail is byte for byte
the chordless one. The `grip` family (below) is the one that passes them.

**[2026-10-09, G3d B7-B8] (6) Grip -- the SIXTH family** (`docs/Tier3_Design/scarlatti_grips/design.md` S6.5-S6.7).
```python
Grip = Callable[..., RawVoices]   # (*, lead, lower, span, frame, grid, scoring, departure, tracer) -> grip tones
GRIP: dict[str, Grip]             # "none" | "lockstep"            (surface/surface_grip.py)
```
`SurfaceRecipe.grip` is required in every `surface:` block (`grammar.md` surface_block, "all six required").
`render_surface` calls it after the accompaniment and its contracts and hands its result to
`spell_and_emit(raw, grid, grips=...)`. `none` returns `{}`, so the tail -- and every byte of a `grip: none`
piece -- is the chordless one. `lockstep` reads the planner's `FigurePlan.grips` (`planner.grip_plan`: where each
hand grips, drawn per piece on salts 923/929 from the mined `grip_plan.yaml`, at least one grip onset per hand;
and one target uniform per left-hand grip onset, salt 937) and chooses WHICH PITCHES by an
exact joint search over both hands per span (`surface_grip_search`): hard only on checker ERROR kinds and
playability (the hand's reach, a key in both hands, an unwarranted chromatic, an unresolved struck 2nd), ranked
lexicographically by the warnings a grip adds, then the planned onsets left unstruck, then the measured style in
nats, in which the left hand's planned target shape costs 0 (G3d.2a, `surface_grip_target`: its uniform through P(shape | bass role, band) over the onset's legal shapes, the band row in a role cell under 10 grips, or the previous target's class kept by the gated class chain; every cost stays -log P(shape | band)); "none" is always a legal, priced state (no fallback, no greedy completion). `beat_bass` never sees a grip, so
the lead and the bass are the accompaniment's, byte for byte. Its contract, `surface_contract.assert_grips`, runs
on the emitted notes; its trace is `L1 Grips` (planner) and `L2g` (per span, each "none" with its reason).
`scarlatti` (renamed `essercizio` 2026-10-11) is the only genre with a `surface:` block; it declares `grip: lockstep` since G3d's audible step (B9) passed (2026-10-09, G3d build log B9-close).

---

## 5. Coverage — every existing genre as a recipe (validation)

> **[2026-08-14] This table was written before the split, and half of it is now wrong.** The
> figuration rows (prelude, fortspinnung / 846 arpeggio) did NOT become surface recipes — they
> went to the **VM** (`device_schedule` Form + `src/realizer/`), where the `broken_chord` / `spin`
> deployments live as mined figure primitives (VM migration COMPLETE `2bf281de`). The surface
> algebra's real, live scope is the **homophonic / melody-led / dance / continuo** half. The
> table below is kept as the original design record; the **Engine** column marks where each genre
> actually renders today.

| Genre | rhythm | deployment | accompaniment | voicing | Engine (2026-08-14) |
|---|---|---|---|---|---|
| prelude / 846 arpeggio | uniform_currency | broken_chord | figure_complement (held_inner) | consonant_line | **VM** (device_schedule) |
| fortspinnung | uniform_currency | spin | companion (thread) | consonant_line | **VM** (device_schedule) |
| minuet (periodic gait) | gait_cell | sequence_head | consonant_line | consonant_line | periodic — bespoke `render_gait` (surface-eligible, SHELVED) |
| **arioso** | cantabile | voice_led_cantabile | pulsing_triad | voice_led_veto | surface — genre excised D3; primitives live in `src/surface/` |
| chaconne / ground | (per-variation) | (per-variation) | ground_bass | consonant_line | not yet built |

The melody-led / homophonic genres are the algebra's home; the figuration genres are the VM's.
**Boundary (honest):** `imitative` / `fugue` / `canon` are solver-voiced N-part counterpoint, NOT
a lead over an accompaniment; they keep their own `render_body`, and never carry a `surface:`
block. **[2026-08-14]** The figuration/contrapuntal boundary is now a hard engine seam, not a
future merge: the VM owns figuration and contrapuntal figures, the surface algebra owns the
homophonic surface. A `contrapuntal` accompaniment primitive remains a possible future
escalation, not v1.

---

## 6. The primitive-authoring discipline (why this also fixes tractability)

Each primitive is built ONCE, standalone — which is what makes it cheap and correct, and
what the arioso build skipped (the mole-whack diagnosis). Every new primitive ships with:

1. **A construction contract** — an `ensure` at the mint point, on the primitive's domain
   invariant: an accompaniment tone `ensure`s it is a chord tone of the slot; a melody note
   `ensure`s it is in the singing band; a voicing `ensure`s no `find_pair_parallels` fault it
   introduced. This converts a downstream symptom (a weird sonority ten bars later) into a
   local, named failure at the source — the single biggest lever against the arioso-style
   mole-whack. (Enforceable by lawcheck: a function returning `RawNote`/`RawVoices` with no
   domain assert is a violation.)
2. **A standalone harness fixture** — a hand-built `(grid, frame, cell)` fed straight to the
   primitive, asserting the invariant on the output, runnable in milliseconds without the
   full CP-SAT pipeline. This is what catches the MODEL errors a contract can't (you *see*
   "both inner voices are B") — the discipline the arioso build lacked.

The library is therefore not just a speed win; it is where the "build behaviour once,
correctly" discipline finally has a home. A primitive's hard-won semantics (the corrected
`chord_tone_degrees`, the harpsichord4 hand split, the voice-led veto) are captured once and
every future genre inherits them.

---

## 7. Extraction plan — strangler-fig, seeded from the arioso

> **[2026-08-14] Status.** Step 1 (seed) is DONE — `src/surface/` exists with all five family
> tables, `render_surface`, contracts, and the arioso + continuo + dance primitives. Step 3 is
> partially done — `periodic.render_body` dispatches to `render_surface` on a `surface:` block,
> the bespoke `render_gait` otherwise. Steps 2 & 4 were exercised by the melody-led family (5
> Bob-FIT) but those genres were later excised (D3), so **no shipping genre declares a `surface:`
> block today** and the "minutes" acceptance test (§8) is unproven on a live genre. Resuming means
> re-proving §8 on ONE dance (declare a `surface:` block, compose, audition) before migrating the
> family — **currently SHELVED (operator 2026-08-14)**.

The algebra is built INCREMENTALLY; nothing is rewritten big-bang.

1. **Seed the library from what exists.** Create `src/surface/` with the four tables
   (`RHYTHM`/`DEPLOY`/`ACCOMPANY`/`VOICER`) + `render_surface`. Register the arioso's
   primitives (`cantabile`, `voice_led_cantabile`, `pulsing_triad`, `voice_led_veto`,
   `keyboard_4voice`) — they already exist as `arioso_*` modules; give each the frozen
   interface + a construction contract + a harness fixture (§6). `src/realizer/`'s figuration
   figures register as `DEPLOY` entries.
2. **Prove "minutes" on the next sub-genre.** Author ONE new melody-led sub-genre (e.g. a
   siciliano: `rhythm: dotted_compound`, reuse `pulsing_triad` + `voice_led_veto`) as a pure
   recipe + at most one new rhythm primitive. Time it. This is the acceptance test of the
   whole design.
3. **Migrate one model at a time behind the recipe.** Point `periodic.render_body` at
   `render_surface` when the brief carries a `surface:` block; keep the bespoke path otherwise.
   Ear-gate the recipe path against the old one, then delete the old. Repeat for figuration,
   fortspinnung, ground.
4. **Let the interface emerge from TWO real users, not one.** Freeze each family's signature
   only after two genres use it (arioso + the §7.2 sub-genre), so the abstraction is not
   over-fit to a single texture.

---

## 8. Acceptance — the "minutes" test
The design succeeds iff, after the seed (§7.1), a new lead+accompaniment sub-genre whose sound
is a recombination of existing primitives is implemented as **a genre YAML `surface:` block +
zero-to-one new primitive**, composes clean, and reaches an audition — timed in **minutes**.
The musical design + ear-gate are excluded from that clock (they are the point, not the tax).

## 9. Risks & deferred
- **Interface leakage** — a primitive needs something the interface does not pass. Mitigation:
  §7.4 (two users before freezing); the RawVoices/frame/grid trio already carries what all six
  existing renderers use.
- **The contrapuntal boundary** (§5) — imitative/fugue stay separate; a future `contrapuntal`
  accompaniment primitive (solver-voiced) is the escalation, not v1.
- **Migration risk** — mechanical refactors break imports (the arioso lesson). Strangler-fig
  + per-primitive harness (§6) + A005 byte-reproducibility bound it; no big-bang.
- **Deferred:** the mined-grammar CONTENT layer (figure-recipe mining) is orthogonal and already
  exists (`analysis/device`); the algebra consumes it as figuration `DEPLOY` params.
