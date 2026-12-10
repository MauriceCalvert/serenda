# Genre taxonomy — Occasion × Form × Idiom as first-class vectors

*Implementation plan, opened 2026-07-06. Ratifies and supersedes the axis
framing of `genre_pluralism.md` (pruned at `6d27e2b8`) §2/§6 for the
**surface-manner** axis. Scope: the Baroque keyboard engine, within the
existing charter (Forces + Text stay out of scope).*

---

## Implementation status (2026-07-06)

> **Later overtaken by the VM migration (2026-08-14, commit 2bf281de + #0280).** The `figuration`
> Form and `FortspinnungModel` that the Phase-1/2 notes below re-home and dispatch are GONE: the
> migration dissolved the figuration Form (axes.md S5), deleted the `src/figuration/fortspinnung/`
> tower package and both classes named `FortspinnungModel`, removed `data/genres/fortspinnung.yaml`,
> and #0280 removed the `length_authority` scaffolding. The Occasion × Form × Idiom vector model this
> doc establishes STANDS; the prelude now composes on `device_schedule` + the VM (the INVENTION was
reverted to `form: imitative` on 2026-08-16 -- device_schedule's within-bar spin collapsed its 2-4
bar subject; see `subject_gate_and_pick.md`), and no
> whole-piece figure family is selected by idiom any more. Read every "figuration Form" / "tower" /
> `FortspinnungModel` reference below as a historical migration step, not a live class. `fortspinnung`
> survives as an idiom vocabulary value and as the corpus texture/subject-zone term.
>
> **The worked `compose.py` examples below are historical and will THROW as written**: any
> `--form figuration` / `--genre fortspinnung` invocation is rejected at `vector_resolver.legal_forms`
> (the prelude's live Forms are `device_schedule` (default), `prelude_arch` and `solo_line`). The
> resolving substitute for the prelude examples is `compose.py --genre prelude …` (or
> `--occasion prelude --form device_schedule …`); the normative value lists are
> `definitions.md` §Form/§Idiom, retaken 2026-08-25.
>
> **Corrected 2026-09-15 — two parent documents are gone.** `genre_pluralism.md` and
> `composition_model_registry.md` were pruned at `6d27e2b8`; every §, GP- and R1 citation of
> them below is history. The live authorities: `Tier1_Normative/axes.md` §5/§8 (the genre
> model — form is a preset over axes), `Tier1_Normative/definitions.md` §Form (the closed Form
> set is the `composition_model` registry) and `src/composition_model/_readme.md` (adding a
> Form is a subclass, a `MODELS` entry and a genre YAML).

**All five phases built & verified** — the vector architecture, every Form
(including the sectional Form), the assembly container, all figure idioms, and
occasion breadth across every built Form. Residual items are bounded refinements
tracked as findings (dance overlay, compound-metre cadence
templates, the descending-lament passacaglia ground, the fugue/full housekeeping).

**Built & verified** (Phases 0–2 complete; Phase 3 occasion breadth; Phase 4
sectional Form; Phase 5 assembly):

- **Phase 0** — the three vectors are first-class and resolve. `data/taxonomy/
  legality.yaml` (the matrix, data/A003), `src/brief/vector_resolver.py` (infer
  Form, seed-draw Idiom, throw on illegal cells), `--occasion/--form/--idiom` on
  `tools/compose.py`, and the hard field migration `composition_model:` → `form:`
  across all genre files. Falsifiable validators in `tests/vector_resolver_test.py`;
  byte-identity preserved (guard green).
- **Phase 1** — `FortspinnungModel` retired from the registry; re-homed as the
  `fortspinnung` **idiom** on the figuration Form (FigurationModel delegates to the
  tower). Byte-identical (`fortspinnung_C_42` guard).
- **Phase 2 (complete)** — all four figuration idioms selectable and *effective*:
  `broken_chord` → arpeggio, `chromatic` → chromatic, `walking_bass` → a stepwise
  walking bass, `scalar` → a scale-run passaggi (the originating broken-chords bug
  is closed). A legal-but-unbuilt figuration idiom (pedal, …) is a hard error, no
  silent fallback. Falsifiable idiom-fingerprint validator over all four
  (`tests/idiom_fingerprint_test.py`, cross-idiom rejection).
- **Phase 3** — 18 new occasions ship as presets over the built Forms and compose
  fault-clean: dances (allemande, courante, sarabande, gavotte, bourrée, rigaudon)
  over periodic; imitative occasions (fughetta, ricercar, capriccio, canzona);
  grounds (folia, passacaglia, partite) over variation; the sectional occasions
  (below); aria over periodic. The variation ground is per-genre (`ground:`): the
  passacaglia gets a distinct recurring bass ground (i-iv-VII-V), chaconne/folia
  the default harmonic ground. `formal_planner` now falls back to Form-default
  lengths, so *adding an occasion is a YAML* — no planner edit.
- **Phase 4 (complete)** — the **sectional Form** (`SectionalModel`, the 5th Form):
  a sequence of typed blocks with **per-section idiom** — each section renders in
  its own figure family (block contrast & return). Occasions: toccata, fantasia,
  overture, rondeau. `chordal` is the block-contrast texture. `toccata_C_42` is in
  the byte guard.
- **Phase 5 (complete)** — the **assembly** container (`compose_suite`, above the
  Form axis): a suite / partita sequences movements, each its own triple, in a
  shared home key. `--occasion suite`/`partita` on `compose.py`. **Parked 2026-09-15** (operator
  ruling, #0375): every shipped suite names dances culled at `ca21c0b0`, so `compose_suite` refuses
  them, naming the missing presets.

**Residual refinements (tracked as findings; see workflow/findings/):** the dance
**overlay** (accents/upbeats/hemiola — Phase-3 dances compose the plain gait
meanwhile, finding 0134); the compound/unusual-metre occasions (gigue, passepied,
loure, hornpipe — need cadence templates for their metres, finding 0136); the descending-lament passacaglia ground
(a variation-renderer seam refinement, 0139). The housekeeping renames (`fugue_2`
→ `fugue`, evict `full`) landed in 0133 (implemented). Each remaining item is a
bounded add on the built architecture.

---

## 0. Why this exists

`genre` today is a flat label drawn from **four non-parallel axes**, so the
shipped genre list mixes categories that cannot be siblings:

| genre | the axis its **name** actually comes from |
|---|---|
| `prelude` | occasion (what the piece is *for*) |
| `fortspinnung` | idiom (a surface texture) |
| `minuet` | dance member |
| `fugue_2` | procedure **+** voice count (`_2`) |
| `chaconne` | structural principle |
| `full` | a test fixture |

A prelude can *be* a fortspinnung — or a broken-chord arpeggio, or a walking-
bass piece. `prelude` is a container; `fortspinnung` is one filling. They are
not peers. This plan makes the three real axes first-class and specifiable,
and reduces `genre` to a **named shorthand for one (occasion, form, idiom)
point**.

`genre_pluralism.md` §6 already ruled the load-bearing case, six weeks before
this plan: *"Fortspinnung is a surface relation used inside imitative,
figuration and ritornello — not a spine. **Do not give it a
composition_model.**"* The shipped `FortspinnungModel`
(`src/composition_model/fortspinnung_model.py`, since deleted; see the status note above)
violates that ruling; this plan retires it into an idiom.

## 1. Operator rulings (2026-07-06)

1. **Fortspinnung is an idiom**, not a Form. It can appear whole-piece or crop
   up locally (*"a bit of fortspinnung could pop up in a fantasia"*).
2. **Occasion, Form and Idiom are first-class vectors**, specifiable on the
   CLI. `genre` is shorthand for a specific triple.
3. **Everything comes into scope** and sits somewhere in the matrix — no
   parking.
4. **`full` is test-only** — it leaves the shipped genre set.
5. **Dance members (minuet, gigue, …) are occasions** (grouped under a "dance"
   heading), not a separate axis.
6. **Chaconne / passacaglia are their own occasions** (Form = variation).
7. **Idiom default = seed-draw** from the form's legal idiom set when
   unspecified.
8. **Staging: whole-piece idiom first; per-section idiom (the fantasia case)
   waits on the sectional Form.**

## 2. Terminology reconciliation (READ FIRST — the words collide)

`genre_pluralism.md` §2 defined three axes with **different meanings** for two
of the words we are now using. This plan pins the canonical vocabulary; every
touched doc migrates to it (§10 doc-drift).

| term | `genre_pluralism.md` §2 meaning | **canonical meaning (this plan)** |
|---|---|---|
| **Form** | `composition_model` (spine-grammar) | **same** — unchanged, the 5 models (13 in `MODELS` by 2026-12-07; §5.1) |
| **Idiom** | national style (French/Italian/German) | **surface manner** (fortspinnung, brisé, walking, chromatic, …) |
| **Texture** | voice count / contrapuntal strictness | *retired as an axis* — it is the existing `voice_count` scalar (Forces; fixed at 2 in July 2026, per genre since: 1 to 4) |

Migration of the two displaced meanings:

- The old **Idiom = national style** becomes a **parameter**, not a vector:
  `national_style ∈ {french, italian, german}`, an ornament/agrément +
  diminution bias that rides the humanisation and figure layers. It is *not*
  one of the three first-class vectors. (Deferred — no build in this plan;
  reserved so the name is free.)
- The old **Texture = voice count** is already the `voice_count` field, held at
  2 by charter (Forces OOS) when this plan was written. Not re-introduced as an axis.
  (2026-12-07: `voice_count` is now set per genre, from 1 (`cello_prelude`,
  `violin_prelude`, `chaconne`) through 3 (`sinfonia`, `trio`, `trio_sonata`) to 4
  (`fugue`, `intrada`, `voluntary`); it is still a scalar, not an axis.)

The canonical word **Idiom = the surface relation** is exactly
`genre_pluralism.md` §6's "cross-cutting technique / surface relation" — the
category fortspinnung was always supposed to be in. So this is not a new axis;
it is the promotion of §6's cross-cutting techniques to a named, selectable
vector.

## 3. The three vectors

| vector | is | data or code | default when unspecified |
|---|---|---|---|
| **Occasion** | the piece's title / rhetorical function | data (a registry entry) | required (or from `--genre`) |
| **Form** | the spine-grammar (`composition_model`) | **code** (a strategy) | the occasion's default form |
| **Idiom** | the surface manner, per-section-capable | data (a renderer selector) | **seed-drawn** from the form's legal set |

**Composition rules**

- Occasion → a set of **legal forms** and a **default form**.
- (Occasion, Form) → a set of **legal idioms** and a default *policy*
  (seed-draw).
- Idiom is fundamentally **per-section**; whole-piece is the degenerate case
  (one section). Phase 1–3 ship whole-piece only; per-section arrives with the
  sectional Form (Phase 4), which is where mixed-idiom occasions (fantasia,
  toccata) live.
- Illegal cells (e.g. occasion `fugue` × form `figuration`) **throw** with the
  legality matrix in the message (obvious-default-or-throw; no silent
  coercion).

The legality matrix is **data** (A003): `data/taxonomy/legality.yaml`, not an
`if` chain. This keeps "adding an occasion/idiom is a YAML" true (§8 economics
of genre_pluralism.md).

## 4. `genre` = shorthand; the CLI and config shape

**CLI** — three new optional flags on `tools/compose.py`:

```
# explicit vectors:
compose.py --occasion prelude --form figuration --idiom broken_chord --home-key C --seed 42

# genre = a preset that expands to a triple + performance defaults:
compose.py --genre fortspinnung
   # ≡ --occasion prelude --form figuration --idiom fortspinnung
```

**Resolution / override order** (last writer wins, monotonic):

```
occasion defaults  ⊂  genre preset  ⊂  explicit --occasion/--form/--idiom  ⊂  brief YAML
```

An omitted `--form` is **inferred** from the resolved occasion's default form
(§3, ruled §9.3); an explicit `--form` overrides it, and an occasion×form pair
outside the legality matrix throws. An omitted `--idiom` is **seed-drawn** from
the resolved (occasion, form) legal set; determinism holds because the draw is
`Random(seed)` in the planner (A005), replayed in the executor.

**Genre YAML changes** (`data/genres/*.yaml`):

- Rename `composition_model:` → `form:` (the field was always the Form axis).
- Add `occasion:` (required) and `idiom:` (optional → seed-draw).
- A genre file is now literally a **named point**: occasion + form + optional
  idiom + performance defaults (tempo, humanisation, affect, metre, voices).

Migration (ruled §9.1): **hard-migrate all 7 genre files** in Phase 0 —
`composition_model:` becomes `form:` everywhere and the resolver accepts only
`form:`. No alias window.

## 5. THE EXHAUSTIVE MATRIX

Status legend: ✅ **built & reachable from `compose.py`** · 🟡 **partial**
(machinery exists but mislabelled, side-tool-only, or accompaniment-only) · ⬜
**not built** · 🔒 **charter-blocked** (Forces/Text OOS).

### 5.1 Forms (the 5 spine-grammars)

> **Note (2026-12-07):** this table is the July 2026 plan, with later status edits. The live
> Form set is the `MODELS` registry in `src/composition_model/__init__.py`, thirteen Forms:
> `imitative`, `periodic`, `device_schedule`, `canon`, `cantus_variation`, `canon_engine`,
> `prelude_arch`, `solo_line`, `sectional`, `manual_pedal`, `ground_variation`,
> `sectional_itinerary` and `phrase_exchange`.

| Form | spine / relation | status | where |
|---|---|---|---|
| imitative | subject / imitation | ✅ | `composition_model/imitative.py` |
| figuration | progression / continuous figure | ⬜ | **deleted at T10** (2026-08-14, ea2e17f3a): the prelude composes on `device_schedule` and the VM |
| periodic | metric gait / binary phrasing | ✅ | `composition_model/periodic.py` |
| variation | fixed ground / fresh surface | ⬜ | **deleted at D3** (vm_migration.md S5.6a records its restore line) |
| cantus_variation | a GIVEN tune stated whole / a fresh setting each time | ✅ | `composition_model/cantus_variation.py` -- the `partite` genre (partite_genre.md) |
| sectional | block contrast & return | ✅ | `composition_model/sectional.py`: deleted at T1, then rebuilt from measurement on 2026-10-07 (toccata.md S5, S6d; the archived toccata_notes.md grammar is refuted there, S2.2); the `capriccio` genre selects it |
| ritornello | recurring frame / travelling episodes | ⬜ | **CUT 2026-09-02** (rename_hygiene.md Phase 3): no genre ever selected it and its `src/grammar/` engine had no other consumer, so the Form, its grammar engine and `data/grammars/ritornello/` were removed entire. Design survives in bwv1054_genre.md / bwv1054_grammar.md for a future rebuild |

### 5.2 Idioms (surface manners)

| Idiom | legal forms | status | current home / note |
|---|---|---|---|
| fortspinnung | figuration, imitative (episodes), sectional | 🟡 | its own **model** today (mislabelled); tower in `figuration/fortspinnung/`; reachable only as `--genre fortspinnung` (grand form) or `prelude_audition.py` |
| broken_chord / brisé | figuration, periodic, variation | ✅ | figuration `arpeggio` family (`figuration_arpeggio.py`, `VALID_FIGURE_FAMILIES`); **the fortspinnung tower's static broken-bass is a distinct sub-variant, side-tool-only** |
| chromatic | figuration, variation | ✅ | figuration `chromatic` family |
| walking_bass | figuration, periodic, variation | 🟡 | `figuration_walk_line` — accompaniment subsystem, not a selectable lead idiom |
| scalar / passaggi | figuration, sectional | ⬜ | — (needed for toccata) |
| chordal / homophonic | periodic, sectional, variation | 🟡 | periodic gait's light bass; not a selectable idiom |
| dialogue / carrier-swap | imitative, figuration | 🟡 | fortspinnung tower carrier-swap + imitative answer; not first-class |
| pedal / ostinato | figuration, variation, sectional | 🟡 | fortspinnung `pedal_point` engine + ending lock; not general |
| suspension_chain (durezze) | figuration, variation | 🟡 | fortspinnung Engine 3 / voiced dyad; not general |
| batterie / broken_octave | figuration, periodic | ⬜ | — |

### 5.3 Occasions × Form × default idiom (everything, placed)

> **Note (2026-12-07):** the rows below are the July 2026 placement. The live occasions, their
> default and legal Forms are `data/taxonomy/legality.yaml` (`occasions:`); the shipped presets
> are `data/genres/*.yaml`.

| Occasion | group | default Form | legal Forms | typical / default Idiom | status | note |
|---|---|---|---|---|---|---|
| prelude | free | figuration | figuration, sectional | seed-draw (brisé / fortspinnung / walking / chromatic) | ✅ | the multi-idiom container |
| toccata | free | sectional | sectional, figuration | passaggi + chordal + fortspinnung | ⬜ | DESIGN 2026-10-06: toccata.md (measured section grammar; T1 = the opening, a passaggio with struck chords) |
| fantasia | free | sectional | sectional | **mixed per-section** (fortspinnung *pops up*) | ⬜ | the operator's per-section case; docs/archive/fantasia_notes.md |
| invention | imitative | imitative | imitative | dialogue/motivic | ✅ | answer at the octave (`answer_interval: 8`) |
| fugue | imitative | imitative | imitative | dialogue + episode-fortspinnung | ✅ | preset `fugue`; answer at the fifth |
| fughetta | imitative | imitative | imitative | dialogue | ⬜ | short fugue ≈ YAML |
| ricercar | imitative | imitative | imitative | dialogue (archaic, long note-values) | ⬜ | ≈ YAML |
| capriccio | imitative | imitative | imitative | dialogue | ⬜ | ≈ YAML |
| canzona | imitative | imitative | imitative, sectional | dialogue | ⬜ | ≈ YAML (sectional variant later) |
| canon | imitative | **canon** | canon, imitative | strict dialogue (fixed distance/interval) | ⬜ | SHIPPED (0136): its own Form -- the comes is DERIVED, not composed |
| sinfonia | imitative | imitative | imitative | dialogue | ✅ | 3-voice; was 🔒 (Forces OOS) in July 2026; `data/genres/sinfonia.yaml` now composes at `voice_count: 3` (the matrix's `charter_blocked` flag only keeps it out of the genre survey) |
| allemande | dance | periodic | periodic | brisé / walking | ⬜ | dance overlay designed (#0134) |
| courante | dance | periodic | periodic | brisé, hemiola | ⬜ | overlay |
| sarabande | dance | periodic | periodic | chordal / brisé, beat-2 accent | ⬜ | overlay (F0084 accent) |
| minuet | dance | periodic | periodic | chordal / brisé | ✅ | the built periodic exemplar |
| gigue | dance | **imitative** | imitative, periodic | dialogue + running | ⬜ | fugal tell = Form, not descriptor |
| gavotte | dance | periodic | periodic | chordal, half-bar upbeat | ⬜ | overlay (F0083 upbeat) |
| bourrée | dance | periodic | periodic | chordal, quarter upbeat | ⬜ | overlay |
| passepied | dance | periodic | periodic | chordal | ⬜ | overlay |
| loure | dance | periodic | periodic | brisé, dotted | ⬜ | overlay |
| rigaudon | dance | periodic | periodic | chordal | ⬜ | overlay |
| hornpipe | dance | periodic | periodic | chordal | ⬜ | overlay |
| chaconne | ground | variation | variation | seed-draw per variation | ✅ | ground_type = harmonic |
| passacaglia | ground | variation | variation | seed-draw per variation | 🟡 | ground_type = bass (designed, not built) |
| folia | ground | variation | variation | seed-draw | ⬜ | a named standard ground |
| partite / divisions | ground | variation | variation | scalar / running divisions | ⬜ | English divisions on a ground |
| aria | song | periodic | periodic, sectional | chordal / cantabile | ⬜ | da capo (ABA) → sectional variant |
| overture (French) | free | sectional | sectional | dotted-chordal + fugal | ⬜ | two-part; uses the sectional combinator |
| rondeau | free | sectional | sectional | chordal refrain + episodes | ⬜ | alternation & return |
| concerto | free | ritornello | ritornello | broken_chord / scalar (episode-travel bias, seed-draw) | ⬜ | **CUT 2026-09-02** with the ritornello Form (rename_hygiene.md Phase 3); design preserved in bwv1054_genre.md for a future rebuild |
| suite / partita | assembly | *(assembly)* | — | — | ⬜ | **container over movements**, above Form (§5 genre_pluralism.md) |

Coverage roll-up: **Forms** 4/5 built. **Idioms** 2 built, 6 partial, 2 not.
**Occasions** 4 built (prelude, invention, fugue, minuet, chaconne), 2 partial,
~20 not/blocked. Everything is placed; nothing is parked.

## 6. Implementation plan (phased; each phase shippable)

Ordering respects genre_pluralism.md GP-2 (figuration → periodic →
variation → sectional) and lands the operator's original pain (broken chords
via `compose.py`) by end of **Phase 2**. Each phase closes with the pipeline +
Bob→Chaz checkpoint (CLAUDE.md) and, where it claims "no musical change," the
byte-identity guard.

### Phase 0 — Vector scaffolding (no musical change)

Goal: the three vectors exist and resolve; output is byte-identical to today.

- `data/taxonomy/legality.yaml` — occasions, their legal forms + default form,
  and the (form → legal idioms) grid. Data, not code (A003).
- A vector resolver in the brief layer:
  `resolve_vectors(occasion, form, idiom, seed) -> (occasion, form, idiom)`
  with seed-draw for idiom and a throwing legality check.
- `tools/compose.py` gains `--occasion/--form/--idiom`; `--genre` becomes a
  preset loader that pre-fills the triple.
- Genre YAML migration: `composition_model:` → `form:`, add `occasion:` +
  `idiom:` to all 7 files. **Ruled §9.1: hard-migrate all 7, no alias.**
- **Falsifiable validators:** legality resolver must **reject** fixtures
  `(fugue, figuration)`, `(minuet, variation)`, an unknown idiom, and an idiom
  illegal for its form. A resolver that never throws proves nothing.
- **Guard:** byte-identity across all 7 current genres (the composed `.note`
  stream) before/after — the refactor is a rename + a resolver, zero note
  change.

### Phase 1 — Retire the fortspinnung *model* into a fortspinnung *idiom*

The load-bearing migration; honours genre_pluralism.md §6.

- `figuration` Form gains an **idiom dispatch**: `idiom: fortspinnung` routes to
  the existing tower renderer (`figuration/fortspinnung/`) as the figuration
  form's fortspinnung-idiom content generator. The tower's musical output is
  **unchanged** — it is re-homed, not re-composed.
- Delete `FortspinnungModel` from the `MODELS` registry; `fortspinnung.yaml`
  becomes `(occasion: prelude, form: figuration, idiom: fortspinnung)`.
- Rename `tools/prelude_audition.py` → `tools/fortspinnung_audition.py` (it only
  ever exercised the tower). Update the module docstring + any references.
- **Guard:** the `--genre fortspinnung` composed `.note` stays byte-identical
  across the re-homing (the tower is not edited).
- **Doc drift:** genre_pluralism.md §6 gains a back-reference; the
  composition-model-registry doc drops `fortspinnung` from the model set.
- Risk: the tower carries its own planner/journey/engines that duplicate parts
  of the figuration model's planner. Phase 1 **co-locates**, it does not
  converge; convergence is tracked as debt (§7), not forced here.

### Phase 2 — Idiom as a first-class selectable on figuration (lands the broken chords)

- Expose the figuration idioms `{broken_chord, chromatic, walking, fortspinnung,
  scalar}` through `--idiom`, seed-drawn when omitted.
- Surface the **fortspinnung tower's static broken-bass** (the "singing broken
  chords" the operator lost) as a reachable idiom variant from `compose.py`,
  not just `fortspinnung_audition.py`. This **closes the originating bug**:
  `compose.py --occasion prelude --form figuration --idiom broken_chord` (or the
  tower's broken-bass sub-variant) produces the broken-chord texture through the
  full tuning + humanisation chain.
- Promote `walking_bass` from accompaniment to a selectable lead idiom (🟡→✅).
- **Validators:** an idiom-fingerprint checker per idiom (e.g. broken_chord must
  show the arpeggiated chord-tone signature; fortspinnung the woven odd-note
  run) with a fixture of the *wrong* idiom it must reject.
- **Audition (operator ear):** render prelude × {broken_chord, fortspinnung,
  walking, chromatic} at C, seed 42, through the standing Werckmeister/415/Zell/
  0.35 chain; operator judges.

### Phase 3 — Occasion build-out over the built Forms

All ≈-YAML occasions, plus the two structural additions.

- **Dances as occasions** (members-as-occasions, grouped `dance`), over the
  periodic Form + the dance overlay (#0134; findings F0083–F0086):
  allemande, courante, sarabande, gavotte, bourrée, passepied, loure, rigaudon,
  hornpipe. **gigue** binds the **imitative** Form (its fugal tell).
- **Imitative occasions:** fughetta, ricercar, capriccio, canzona, canon.
  `canon` was the one that needed real code, not a YAML: it took its OWN Form
  (composition_model `canon`), because strict imitation DERIVES the second voice
  and the imitative Form composes it. Shipped in 0136 with its falsifiable
  invariant (src/canon/canon_invariant.py).
- **Ground occasions:** `passacaglia` (build `ground_type: bass`), `folia`,
  `partite/divisions` over the variation Form.
- **Evict `full`** from `data/genres/` to a test-fixtures location; update the
  tests that load it. — DONE (#0133): moved to `tests/fixtures/genres/`.
- **`fugue_2` → `fugue`**: drop the Forces suffix (voice count is `voice_count`,
  not the name). — DONE (#0133).
- **Validators:** each new occasion ships with a coverage/identity check; the
  dance overlay ships F0086's byte-identity-when-no-dance guard first (per the
  dance build order).

### Phase 4 — The sectional Form + per-section idiom (the fantasia case)

The last milestone; unlocks mixed-idiom occasions and the operator's
"fortspinnung pops up" requirement.

- Build the `sectional` Form: a sequence of typed blocks with contrast/return
  (genre_pluralism.md §4/§3 combinator), reusing the two combinators over
  already-built Forms.
- **Per-section idiom:** a section carries its own idiom; the whole-piece idiom
  of Phases 1–3 becomes the one-section degenerate case. The fortspinnung tower's
  per-leg texture map (finding #0120) is the proof-of-concept one level down.
- Occasions unlocked: toccata, fantasia, overture, rondeau, aria (da capo).
- **R1 alignment (genre_pluralism.md §12):** sectional is the forcing function
  to generalise `FormalPlan` from enumerated `entries/episodes/cadences` to a
  sequence of **model-defined typed sections**. Do this here, not speculatively.

### Phase 5 — Assembly (endgame; in scope, ruled §9.4)

- The `suite` / `partita` container: sequence movements, each its own
  (occasion, form, idiom), with key-unity + inter-movement contrast
  (genre_pluralism.md §5). Above the Form axis; no model surgery.

## 7. Debt & risks

- **Two figuration planners.** The figuration model and the fortspinnung tower
  each own a planner/journey. Phase 1 co-locates; a later convergence finding
  should fold the tower's engines into the figuration form's planner so the two
  idioms share one spine. Cost is real — track it, don't let Phase 1 balloon.
  **Filed as finding 0152.** Two steps have landed. (1) The plan-first split
  (2026-07-11, s/fortspinnung-planfirst): the tower no longer reverse-engineers a
  FormalPlan from a finished render — it PLANS cheaply (`plan_full_prelude` →
  `TowerPlan`) in its planning seams and the grid + notes derive from one plan
  (byte-identical). (2) The shared-spine convergence (2026-07-12, s/fs-converge,
  operator "bounded" scope): the tower is now a first-class citizen of the shared
  spine — its body is ONE **continuous** `FigurationSpec` (a real section kind whose
  harmony lives in the modulating grid, not a `(1,)*N` placeholder progression), and
  the RENDER path is unified — the shared `FigurationModel.render_body` renders both
  the bar-tiled figure spans and the continuous tower section (via
  `render_continuous_span`), so `FortspinnungModel` contributes PLANNING seams
  only. Byte-identical (`fortspinnung_C_42` note-stream sha unchanged). The full
  balloon — hoisting the tower's chord-grained tour/engine/head-rider LOGIC up into
  the bar-quantised figure engine — was DECLINED: the two note generators are
  genuinely different idioms and cannot fuse byte-safely, so the idiom's native
  planner stays behind the continuous-section boundary (the residual, intentional
  debt). See finding 0152 Resolution.
- **Idiom ⟂ Form legality is genuinely partial.** Some idioms are only
  meaningful on some forms (scalar-passaggi on a minuet is nonsense). The
  legality YAML must be authored conservatively and expanded by audition, not
  by assuming every cell is valid.
- **National style** (old "Idiom") is deferred, not designed. Reserving the
  word now avoids a second collision later.
- **`voice_count`** stays 2 (charter). Sinfonia and any 3-voice occasion remain
  🔒 until/unless Forces reopens — do not let the taxonomy imply they are one
  YAML away. *(2026-12-07: `voice_count` is now set per genre, from 1 to 4, and `sinfonia`, `trio`, `trio_sonata` and `fugue` compose.)*

## 8. Doc drift to fix in the same commits (CLAUDE.md)

- `genre_pluralism.md` §2/§6 — annotate the terminology migration (Idiom now =
  surface manner; national style demoted to a parameter; Texture retired as an
  axis).
- `composition_model_registry.md` — drop `fortspinnung` from the model set
  after Phase 1.
- The dance overlay — reconcile "dance is not a genre" with "dance members
  are occasions": the dance name is an **occasion**; its metric-rhythmic profile
  stays the overlay **mechanism**. The design note that carried this
  (`dance_idiom_model.md`) was pruned with the rest of the retired Tier-3 notes at
  `6d27e2b8`; the surviving statement of the overlay, RE-SCOPED to the standing
  2-voice rule, is [#0134](../../workflow/findings/archive/0134-dance-overlay-not-wired.md).
- The MEMORY index entries for the fortspinnung threads gain a pointer to this
  plan.

## 9. Decisions — ruled 2026-07-06

1. **Genre-YAML migration: hard-migrate all 7.** No `composition_model:` alias
   window — Phase 0 renames the field in every genre file and the resolver
   accepts only `form:`.
2. **Canonical idiom vocabulary (§5.2): ratified.** The §5.2 spellings are the
   CLI values and YAML keys (an API surface — stable from here).
3. **`--form` may be omitted and inferred** from the resolved occasion's default
   form (§3/§4). Explicit `--form` overrides; an occasion×form pair outside the
   legality matrix still throws.
4. **Phase 5 (assembly) is in scope** for this programme (not a separate doc).

---

*Parents:* `genre_pluralism.md` (the Form axis + §6
fortspinnung ruling; pruned at `6d27e2b8`), [#0134](../../workflow/findings/archive/0134-dance-overlay-not-wired.md)
(the dance overlay -- its design note was pruned at `6d27e2b8`),
`composition_model_registry.md` (the
registry this plan prunes; pruned at `6d27e2b8` — the live registry is
[src/composition_model/_readme.md](../../src/composition_model/_readme.md)). *Originating bug:* the `fortspinnung` genre's grand
form dropped the singing broken chords the operator heard from the tower's
static broken-bass — resolved at Phase 2.
