# Planner Architecture

*Universal planning architecture. Genre-agnostic. Last updated: 2026-03-25.*

*Genre-specific assembly rules live in Tier3_Design/templates/.*

> **Dead pointer (2026-09-14).** `docs/Tier3_Design/templates/` does not exist. It held
> exactly one file, `templates/imitative.md`, pruned at `6d27e2b8` (2026-07-09); the
> `sectional` / `binary` / `cantus_firmus` siblings tabulated in §9.3 were never written.
> The same dead path recurs at §6.3 and §9.3. Genre-specific assembly now lives in the
> composition_model strategies themselves — `src/composition_model/` (see its `_readme.md`;
> registry dispatch on `brief.composition_model`) — and in their Tier3 design docs:
> `Tier3_Design/planner_authority.md` (the live design authority, per CLAUDE.md),
> `canon_engine.md`, `prelude_subject_spine.md`, `bicinium_genre.md`,
> `telemann_fantaisie_genre.md`. `data/rhetoric/dispositio/` (§6) is dead the same way —
> `data/rhetoric/` holds `affects/`, `km_rhythm_templates.yaml` and `tension_curves.yaml`,
> nothing else.

> **STALE STRUCTURE — do not implement from this document (2026-09-14).** The plan SHAPE
> specified here never landed. `FormalRegion`, `SectionSpec` and `PieceSkeleton` do not
> exist: `grep -rn 'FormalRegion\|SectionSpec\|PieceSkeleton' src/ tests/ --include=*.py`
> returns nothing. Tier 1 retires the name outright —
> `Tier1_Normative/definitions.md` §17: *"The planner tiles a piece with an atomic unit
> called a **span** … 'Span' is the ratified name (operator, 2026-07-22; rename.md §B) …
> The code now uses `build_spans` / `span_boundary` (R016) / `PieceSpan` / `PlanSpans`
> throughout; 'section' no longer names the atomic tile anywhere."* Per `tier_structure.md`,
> no document in any other tier may contradict Tier 1, so where this file and definitions.md
> disagree, definitions.md wins.
>
> **What the planner actually builds.** `FormalPlan` (`src/common/domain_form.py:18`) is
> FLAT — there is no region level. It carries parallel typed span lists (`entries`,
> `episodes`, `cadences`, `figurations`) alongside `arc`, `harmonic_grid`, `key_areas`,
> `total_bars` / `body_bars`, `close_plan`, `canon` and `crossing_exempt_pairs`. The atomic
> tile is the SPAN: `PlanSpans` (`src/composition_model/base.py:67`) at plan time,
> `PieceSpan` (`src/checker/piece_checker_faults.py:16`) at check time.
>
> **What the planner actually does.** `plan` (`src/planner/formal_planner.py:265`):
> resolve the body length (`_resolve_body_length` — genre bounds plus the conditional close
> draw) → `arc_planner.plan_arc` (`src/planner/arc_planner.py:77`) → the model's OWN spine
> `model.plan_spine` (key journey + cadences) → `model.build_spans` → the model's invariant
> subset (`src/planner/plan_invariants.py`, mirroring `validation/formal_plan.als`) → the
> harmonic grid over those spans → the appended close (`src/close/close_append.py`,
> `Tier3_Design/unified_close.md`). That is NOT the five-phase
> coarse-arc → skeleton → refined-arc → fill → validate pipeline of §3: there is no skeleton
> pass and no two-pass arc, and the Form-axis grammar — not the planner — owns the spine and
> the spans (registry dispatch; law A001 forbids model branching in orchestrators).
>
> **Never built, or since removed:** `skeleton_planner` (§15), the dispositio labels and
> `data/rhetoric/dispositio/` (§6), the region continuity rule (§5.3), cell-to-region
> assignment (§5.5), regional shape functions and transfer functions (§§7.4–7.5), exit
> anchors / seam pitch threading (§8) — none appears in `src/` under those names, by grep.
>
> **Still true, and still worth reading:** §1's declare-then-fill DOCTRINE (every musical
> decision is made in the planner; if a piece sounds wrong the error is in the planner, not
> the renderers) and §2's frozen-plan rule — `FormalPlan` is still a frozen dataclass;
> §4.4 (total bars is an OUTPUT, not an input — `_resolve_body_length` still derives it,
> and `body_bars` versus `total_bars` exists precisely to keep the two comparable after the
> close is appended); §5.6's lead rotation, which survives as `EntrySpec.lead_voice`
> (`src/common/domain_plan.py:77`) and `LeadSchedule` (`:85`); and §13's tiling invariants,
> still enforced by `plan_invariants.assert_declared_total_matches_spans`
> (`src/planner/plan_invariants.py:244`) and the R016 span-boundary checks. Kept entire per
> the no-deletion ruling.

---

## 1. Purpose

The planner is the specification layer of the system. It receives a
`ResolvedBrief` and a `GeneratedSubjectPair` and produces a
`FormalPlan` — the complete structural description of a piece before
any notes are generated. Every musical decision is made here. The
realisation layer that follows executes the plan mechanically.

The FormalPlan honours the piece decomposition hierarchy defined in
definitions.md §17:

```
Piece → Region → Section → Bar → Beat → Note
```

Containment is strict. A FormalPlan contains an ordered list of
FormalRegions. Each FormalRegion contains an ordered list of
SectionSpecs. Sections tile the piece with no gaps and no overlaps.
Regions tile the piece with no gaps and no overlaps. Every section
belongs to exactly one region.

---

## 2. Inputs and Outputs

**Inputs.**

- `ResolvedBrief` — all compositional parameters resolved from the
  genre file and affect file, including: genre, affect, mode, home_key,
  subject_key_path, answer_interval, metre, voice_count, scope,
  forces/consort, seed, and the full interval vocabulary and
  rhythmic archetype. Produced by `brief_resolver.resolve()`.

- `GeneratedSubjectPair` — the subject, answer, counter-subject(s),
  zones, pitch levels, cell catalogue, and cell tables. Produced by
  the subject generator pipeline.

- `Scoring` — the mapping from voice indices to instruments.

**Output.**

- `FormalPlan` — the complete hierarchical description of the piece.
  Structure mirrors definitions.md §17:

  ```
  FormalPlan (Level 1: Piece)
      regions: list[FormalRegion] (Level 2: Region)
          sections: list[SectionSpec] (Level 3: Section)
  ```

  Levels 4-6 (Bar, Beat, Note) are renderer responsibilities. The
  plan carries enough information (start_bar, bars, bar_length, metre)
  for the renderer to derive them without ambiguity.

The `FormalPlan` is a frozen dataclass. Once returned, it is never
modified. If a piece sounds wrong, the error is in the planner, not
in the renderers.


---

## 3. Architecture: Declare Then Fill

The planner operates in three phases. First it declares the global
tension envelope. Then it declares the structural skeleton —
sections grouped into regions. Then it fills each section with
note-level detail. Section planners execute; they do not decide.

This prevents the accumulation problem: when sub-planners run
sequentially and each commits before the next, global properties
(treatment progression, seam keys, proportions) emerge as side-effects
rather than being declared. The skeleton makes every global decision
explicit before any section planner runs.

```
Phase 1: Coarse Arc
    brief + pair + genre
        → Global tension envelope (monotonic rise to climax, fall)
        → Climax placement (approximate bar)

Phase 2: Build Skeleton
    brief + pair + key journey + coarse arc
        → PieceSkeleton (sections, regions, dispositio labels)
        → Actual total_bars (an output, not an input)

Phase 3: Refine Arc
    coarse arc + skeleton's region boundaries
        → DramaturgicArc (nested: envelope × regional phase)

Phase 4: Fill Sections
    for each region in bar order:
        for each section in region:
            call the appropriate section planner
            thread exit anchors to the next section
            → EntrySpec | EpisodeSpec | CadenceSpec

Phase 5: Validate
    assert every bar is covered exactly once
    → FormalPlan
```

### 3.1 Why the Arc Is Two-Pass

The nested tension model (§7) requires regions — each region has its
own build-release cycle, peak tension, and shape function. But regions
are produced by the skeleton builder (§5.4). The arc cannot be fully
built before the skeleton exists, and the skeleton needs tension
information to select treatments.

Resolution: the coarse arc (Phase 1) provides only the global envelope
— a monotonic rise to the climax bar, then a fall. This is enough for
the skeleton to select treatments via the tension thresholds in the
genre template. After the skeleton partitions sections into regions
(Phase 2), the refined arc (Phase 3) fits regional shape functions to
the actual region boundaries. Downstream consumers see the refined arc.


---

## 4. The Formal Skeleton

### 4.1 Sections

The skeleton is an ordered list of `SectionSpec` records covering
every bar from 1 to `total_bars` with no gaps and no overlaps.

Each section carries:

| Field | Type | Description |
|---|---|---|
| span_type | str | `"entry"`, `"episode"`, or `"cadence"` |
| start_bar | int | 1-based |
| bars | int | number of bars this section occupies |
| local_key | str | key string active in this section |
| treatment | str or None | treatment name for entries; None otherwise |
| lead_voice | int | voice carrying the subject or fragment |
| is_climax | bool | at most one section is True |

### 4.2 What the Skeleton Declares

- The treatment sequence for every entry, derived from the
  dispositio and the global tension envelope — not from per-entry
  local tension lookups.
- The key at every section boundary — seams are coherent by
  construction, not patched after the fact.
- The climax as a property of a specific section, not a bar
  computed from a formula applied to total_bars.
- The proportions of exposition, development, and peroration.
- The section ordering following baroque rhetorical logic.

### 4.3 What the Skeleton Does Not Carry

Pitches, degrees, fragments, register bounds, octaves. These are
section-planner responsibilities. The skeleton knows the shape of
the piece; the section planners know the notes.

### 4.4 Total Bars Is an Output

A brief may suggest a bar count. That suggestion is a rough target.
The skeleton builder assembles sections from musical logic —
exposition size from voice count and subject length, development
entries from key areas, episode bars from key distance, peroration
from the closing rules — and total_bars is the sum. If the result
differs from the suggestion, a warning is logged (L021). Sections
are never force-fitted to hit a number.

### 4.5 Cadence Sections Are Additional Bars

Cadence sections (type `"cadence"`) are standalone sections that tile
between the preceding section and the following one. They are not
carved out of adjacent sections. A cadence occupying bars 8-9 pushes
the next entry to bar 10.

This means total_bars increases by 1-2 for every intermediate cadence.
This is consistent with §4.4 (total_bars is an output). The skeleton
builder must account for cadence bars when computing the development's
bar count.

### 4.6 Episode Sizing

The skeleton builder must assign a bar count to each episode. The bar
count depends on the key distance the episode must bridge and the cell
material available.

**Default heuristic.** 2 bars per diatonic step of transposition,
minimum 2 bars, maximum 4 bars. This is a skeleton-level estimate.

**Adjustment at fill time.** When the episode planner runs (Phase 4),
it may discover that the cells cannot fill the allocated gap at the
required transposition. Failure propagates upward: the skeleton
adjusts the bar count, changes the transposition, or inserts a
different section type. This upward propagation is the designed
mechanism — the skeleton adapts to what the material can do.

The skeleton builder does not query the CellTables directly. It uses
the heuristic and relies on the adjustment mechanism.


---

## 5. Formal Regions

### 5.1 What a Region Is

A formal region is a group of consecutive sections that share a motivic
working set and serve a common rhetorical function. A region spans
multiple sections. A 22-bar invention might have 4 regions; a 48-bar
fugue might have 6-8.

Regions are the compositional unit between "the whole piece" and "one
section." They give the piece its sense of paragraphs — the listener
hears the material shift when a new region begins.

**Containment.** Per definitions.md §17, a region *contains* one or
more sections. This containment is expressed directly in the data: each
`FormalRegion` carries a `sections: list[SectionSpec]` field. The
sections within a region are ordered by start_bar and tile contiguously
within the region's bar range. No section belongs to more than one
region.

### 5.2 Region Properties

Each `FormalRegion` carries:

| Field | Type | Description |
|---|---|---|
| region_index | int | position in the sequence (1-based) |
| start_bar | int | first bar |
| end_bar | int | last bar (inclusive) |
| sections | list[SectionSpec] | ordered by start_bar, tiling within region |
| active_cells | list[int] | cell indices from the cell tables |
| primary_cell | int | the cell the listener associates with this region |
| continuity_cell | int or None | cell retained from the previous region; None for first |
| peak_tension | float | 0.0-1.0, set by the global envelope |
| register_band | tuple[int, int] | MIDI pitch range this region operates within |
| rhetorical_function | str | dispositio label |
| shape_function | str | regional arc shape, from dispositio template |

### 5.3 The Continuity Rule

At every region boundary, at least one cell must persist from the
previous region's active set into the new region's. This is the
continuity_cell. It ensures the listener hears a thread connecting
adjacent regions even as the primary material shifts.

The continuity cell typically moves from primary to secondary role:
if cell A was primary in region 1 and cell B becomes primary in
region 2, cell A appears at least once in region 2 before dropping
out in region 3.

A region boundary where the entire cell set changes with no overlap
is a rhetorical rupture — appropriate only at the climax or after a
structural cadence marking a major formal division.

### 5.4 How Regions Are Derived

The skeleton builder partitions the section sequence into regions using:

1. **Key area boundaries.** A new key area typically starts a new
   region. Two adjacent key areas may share a region if the
   transition is brief.

2. **Cadence boundaries.** A structural cadence (PAC, not HC) marks
   a natural region boundary. The cadence belongs to the ending
   region; the next entry starts a new region.

3. **Tension contour.** A significant change in tension level starts
   a new region even without a key change.

4. **Minimum region size.** A region must span at least 3 bars
   (2 for short pieces). Smaller groups merge into the adjacent
   region.

The number of regions is an output of this partitioning, not an input.

### 5.5 Cell-to-Region Assignment

After the skeleton partitions sections into regions, the planner
assigns cells from the pair's CellTables to each region. This
determines which motivic material is heard where.

**Assignment algorithm:**

1. **Exordium region.** Primary cell = cell A (kopfmotiv). Secondary
   cells include cell B (fortspinnung-derived) and any inverted forms.
   The kopfmotiv is the brand; the exposition must present it plainly.

2. **First development region.** Primary cell = cell B. Continuity
   cell = cell A. The material shifts; the listener hears new content
   but recognises the thread from cell A.

3. **Subsequent development regions.** Primary cell rotates among
   available cells (inverted, augmented, retrograde forms from the
   catalogue). Continuity cell = the previous region's primary. At
   each boundary, the old primary demotes to continuity and the new
   primary promotes from the secondary set.

4. **Climax region.** Primary cell = the cell with the highest
   stretto viability or the tightest intervallic compression. The
   climax may introduce a cell combination not heard before (e.g.,
   stretto of cell A against inverted cell A). Continuity cell = the
   previous region's primary.

5. **Peroratio region.** Primary cell = cell A (return to the
   kopfmotiv). Continuity cell = the climax region's primary. The
   closing section recalls the opening material.

At every boundary, the continuity rule (§5.3) is verified. If violated,
the assignment is revised by retaining the previous primary for one
more region before dropping it.

### 5.6 Lead Voice Rotation

The skeleton assigns `lead_voice` per section. For a 2-voice invention,
the rotation rule is:

1. **Exposition.** Voice 0 leads the subject statement. Voice 1 leads
   the answer. Order is fixed by the exordium recipe.

2. **Development.** Voices alternate: if section N has lead_voice 0,
   section N+1 (if an entry) has lead_voice 1. Episodes inherit the
   lead_voice of the preceding entry (the episode's fragment is in that
   voice).

3. **Climax entry.** The lead voice is whichever voice places the
   subject in the higher register at that key. If the climax entry is
   a stretto, both voices carry the subject and lead_voice is the
   voice that enters first.

4. **Peroratio.** The final tonic-return entry uses lead_voice 0
   (soprano carries the subject home).

For 3+ voice genres, the rotation is round-robin (0, 1, 2, 0, 1, 2, …)
with the climax entry breaking the pattern to place the subject in the
voice with maximum registral impact.


---

## 6. Dispositio

Baroque composition was modelled on classical rhetoric. The skeleton
builder maps the oration stages onto formal regions.

### 6.1 The Six Stages

1. **Exordium** — introduction. Establishes key and theme.
2. **Narratio** — first development. Theme in a new key.
3. **Propositio** — the thesis crystallises. The main developmental
   technique becomes clear.
4. **Confutatio** — counter-argument. Maximum tension, remote keys,
   most complex transformations. The climax lives here.
5. **Confirmatio** — resolution. Return toward home key.
6. **Peroratio** — conclusion. Final statement, closing cadence.

### 6.2 Soft Binding

Dispositio labels influence defaults but do not constrain rigidly.
The skeleton builder can override any default when the material
demands it. The labels are a starting point and an audit trail, not a
straitjacket. Mattheson's scheme was descriptive; Bach did not
label his sections.

### 6.3 Genre Templates

Not every genre uses all six stages. Templates are data (A003) in
`data/rhetoric/dispositio/`, one YAML file per genre. Which stages
are used and how they map to sections is genre-specific — see the
formal template for each genre family in `Tier3_Design/templates/`.


---

## 7. Nested Tension Arcs

### 7.1 The Problem with a Single Curve

A single piecewise-linear tension curve (rise to climax, fall to
close) is wrong. A real piece does not have one hill of tension. It
has a series of waves — each region builds tension and releases it,
and the successive peaks form a larger shape toward the climax.

### 7.2 The Two-Level Model

Tension at any bar is determined by two independent factors:

**Global envelope.** A monotonic-to-climax shape that sets the peak
tension each region is allowed to reach. Regions before the climax
have progressively higher peaks. Regions after have progressively
lower peaks. The envelope assigns one value per region.

**Regional phase.** Each region has its own build-release cycle.
The region starts low, builds to its peak, then releases before the
next region begins. The release gives the listener the sense of a
cadential arrival before the next paragraph starts.

The tension at bar N is:

```
tension(bar) = regional_shape(local_position) * region_peak_tension
```

where `local_position` is the bar's normalised position within its
region (0.0 = start, 1.0 = end) and `regional_shape` is a
build-release curve (rises from ~0.2 to 1.0, falls to ~0.1).

### 7.3 Example: 22-bar invention, 4 regions

```
Region 1 (exordium):   bars 1-6,   peak = 0.3
Region 2 (narratio):   bars 7-11,  peak = 0.6
Region 3 (confutatio): bars 12-17, peak = 1.0  ← climax
Region 4 (peroratio):  bars 18-22, peak = 0.5
```

Within region 2 (bars 7-11), tension rises from ~0.12 at bar 7 to
~0.6 at bar 10, then falls to ~0.06 at bar 11 (the cadence closing
the region). The global shape across peaks: 0.3 → 0.6 → 1.0 → 0.5.

### 7.4 Regional Shape Functions

The internal shape depends on the region's rhetorical function:

- **Exordium**: gradual rise, plateau. The opening establishes; it
  does not climax.
- **Development regions** (narratio, propositio): build-release.
  Rise through ~70%, peak, release in the final ~30%.
- **Confutatio** (climax region): steeper build, peak at ~80%,
  brief intense release.
- **Confirmatio** (post-climax): gentler build, longer release.
- **Peroratio**: moderate energy, broadens and settles.

Shape functions are data (A003) in `data/rhetoric/dispositio/`.

### 7.5 Transfer Functions

The tension value at each bar drives four realised dimensions, each
through its own transfer function. These are affect-dependent and
stored in the affect YAML files as parameterised curves.

**Textural density** (contrapuntal complexity):
0.0-0.3 = sparse, simple; 0.3-0.7 = moderate counterpoint;
0.7-1.0 = stretto, combination.

**Rhythmic activity** (note value subdivision):
rises faster than density, peaks before it. Low = crotchets/minims;
mid = quavers; high = semiquavers, running figuration.

**Register** (pitch space):
expands with tension, contracts at cadences. Low tension = narrow
band near centre. High tension = full range toward apices. Cadential
bars = contraction regardless of tension.

**Motivic integration** (how much of the theme is audible):
U-shaped. Low tension = full theme (exposition/peroration). Medium =
fragments, sequences. High = recombination (stretto, combination).

### 7.6 Two-Pass Construction

**Phase 1 (coarse arc).** Built before the skeleton. Produces the
global envelope only: a monotonic curve from 0.0 at bar 1 to 1.0 at
the approximate climax bar (genre-dependent, typically 70-80% through
the piece), then descending to 0.3 at the final bar. No regions, no
regional shapes. The coarse arc provides tension values adequate for
the skeleton's treatment selection table (imitative template §5.2).

**Phase 3 (refined arc).** Built after the skeleton. The skeleton's
regions provide the actual boundaries. The refined arc:

1. Assigns peak_tension to each region from the global envelope
   (the envelope value at the region's midpoint).
2. Selects a shape_function per region from the dispositio stage.
3. Stores both the envelope and the regional shapes on the
   DramaturgicArc.

The refined arc replaces the coarse arc in the FormalPlan. The coarse
arc is discarded.

### 7.7 Interface Compatibility

`tension_at(arc, bar)` still works. It computes the nested value
(envelope * regional phase) instead of reading from a flat list.
The interface to downstream consumers is unchanged. The caller does
not need to know whether the arc is coarse or refined — the method
signature is the same.


---

## 8. Seam Pitch Threading

### 8.1 The Problem

When each section planner seeds its first note from the register
centre, unpredictable interval leaps appear at section boundaries.

### 8.2 The Mechanism

The planner builds sections in bar order. After each section spec is
produced, it extracts an exit anchor — the MIDI pitch of the last
harmonically strong beat in each active voice — and passes it forward
as `prior_pitches: dict[int, int | None]` to the next section planner.
The next planner uses this to seed the octave of its first note.

L025 is not violated: every octave is still computed from an explicit
(degree, octave, key) tuple. The prior pitch changes which octave is
chosen; it does not bypass the computation.

### 8.3 Threading Rules

| Situation | Behaviour |
|---|---|
| Normal seam (episode → entry, entry → episode) | Thread last strong-beat pitch per voice |
| Cadence boundary | Suppress threading; use register centre |
| Voice silent in preceding section | Use register centre for that voice |
| Prior pitch outside new register target | Pick nearest in-target octave; leap is expected |
| Prior pitch inside new register target | Smooth approach expected; large leap is a bug |
| Section revised mid-build | Rebuild all subsequent specs |

### 8.4 Cadence Boundaries Suppress Threading

A cadence is a structural arrival, not a melodic continuation. The
entry that follows is a fresh rhetorical statement; baroque practice
treats it as a new beginning. When the preceding section is a
cadence, `prior_pitches` is `None` for all voices.

### 8.5 Large Arc-Driven Leaps Are Expected

When the arc drives a substantial register change between sections,
there may be no octave that is both close to the prior pitch and
within the new register target. The octave closest to the prior pitch
within the target is chosen. A seam leap is a threading failure only
if the prior pitch and the new register overlap and a smooth approach
was not found.


---

## 9. Formal Templates

### 9.1 The Problem

The skeleton assembly logic described so far (exposition → development
→ peroration) is specific to imitative forms. Other genre families
have fundamentally different structures: binary forms (dances),
sectional alternation (toccata), cantus firmus (chorale). A single
hardcoded assembly algorithm cannot serve all of them.

### 9.2 The Solution: Templates as Data

Each genre family declares a **formal template** — a data-driven
description of what section types exist, how they sequence, which
generators fill them, and what proportional constraints apply.

The skeleton builder is a generic dispatcher that reads the template
and calls the right generators. Adding a new genre family means adding
a new template file and (if needed) new generators — not modifying the
skeleton builder. This honours A003 (rules are data).

### 9.3 Template Families

| Family | Genres | Template location |
|---|---|---|
| Imitative | invention, fugue, ricercar, canzona | `Tier3_Design/templates/imitative.md` |
| Sectional | toccata, fantasia | `Tier3_Design/templates/sectional.md` |
| Binary | minuet, gavotte, bourree, sarabande | `Tier3_Design/templates/binary.md` |
| Cantus firmus | chorale | `Tier3_Design/templates/cantus_firmus.md` |

Each template document lives in Tier 3 (Design) because it contains
genre-specific assembly logic — algorithms, treatment tables,
proportional rules — that changes when a genre is added or reworked.
The architecture (this document) is stable across all templates.

### 9.4 What a Template Declares

- The vocabulary of section types (entry, episode, cadence for
  imitative; panel_free, panel_strict for sectional; reprise_a,
  reprise_b for binary).
- The sequencing grammar: which section types may follow which.
- The generator to call for each section type.
- Proportional constraints (exposition %, development %, peroration %).
- Dispositio stage mapping (which stages are used).
- Treatment vocabulary (which treatments are available).


---

## 10. Generator-Planner Interaction

The generators do not replace the section-type planners. They wrap
them:

```
Skeleton builder (reads formal template)
    ↓ groups sections by region (§17 containment)
Formal section generators
    ↓ call as needed
Section-type planners (entry_planner, episode_planner, cadence_planner)
    ↓ produce specs
Renderers (entry_renderer, episode_renderer, cadence_renderer)
    ↓ produce notes
```

The generators are the compositional intelligence. The skeleton is the
structural intelligence. The section-type planners are utilities. The
renderers are executors.


---

## 11. Planner Execution Sequence

`Planner.plan()` proceeds as follows:

1. Validate scoring and pair.
2. Build the key journey from `brief.subject_key_path`.
3. **Build the coarse arc** from genre and scope. This produces only
   the global envelope — a monotonic tension curve with an approximate
   climax bar. No regions.

4. **Build the formal skeleton** from brief, pair, key journey, coarse
   arc, and the genre's formal template. This produces sections,
   partitions them into regions, and computes the actual `total_bars`
   (an output, not an input).

5. **Assign cells to regions** using the algorithm in §5.5. Each
   region receives active_cells, primary_cell, and continuity_cell
   from the pair's CellTables.

6. **Refine the arc.** Using the skeleton's actual region boundaries,
   assign peak_tension per region from the envelope, select
   shape_functions from the dispositio stage labels, and produce the
   final DramaturgicArc. The coarse arc is discarded.

7. Initialise `prior_pitches: dict[int, int | None]` to all `None`.

8. **Fill sections by iterating regions then sections** (§17
   containment). For each region in bar order, hand the region's
   sections to the appropriate formal section generator (determined
   by the template):
   - For imitative: opening, middle, closing generators.
   - For other families: the template specifies generators.

9. Each generator iterates the region's sections and calls
   section-type planners as needed, threading `prior_pitches`
   through the build loop:
   - After each section spec is produced, extract exit anchors.
   - Pass `prior_pitches` forward to the next section.
   - If the section is a cadence, reset `prior_pitches` to all `None`.
   - The produced spec is stored on the SectionSpec (in its `spec`
     field), not in a separate flat list.

10. Validate coverage: assert every bar in [1, total_bars] is covered
    by exactly one section. Check per-region first (sections within a
    region tile contiguously), then across regions (regions tile from
    bar 1 to total_bars).

11. Return `FormalPlan` with `coverage_validated = True`.


---

## 12. Data Types

> **Correction 2026-09-14 — the three tables below describe types that do not exist.**
> `FormalRegion`, `SectionSpec` and `PieceSkeleton` are absent from `src/` and `tests/`
> (grep returns zero), and the `FormalPlan` table below is wrong in both directions: the
> real `FormalPlan` (`src/common/domain_form.py:18`) has no `regions` field and no `metre`
> field, and it carries `body_bars`, `entries`, `episodes`, `cadences`, `figurations`,
> `harmonic_grid`, `key_areas`, `close_plan`, `canon` and `crossing_exempt_pairs`, none of
> which appear here. Read `src/common/domain_form.py` and `src/common/domain_plan.py` for
> the live field sets, and `src/composition_model/base.py:67` (`PlanSpans`) /
> `src/checker/piece_checker_faults.py:16` (`PieceSpan`) for the span types that replaced
> the region/section pair. Tables kept as design history per the no-deletion ruling.

### FormalPlan (Level 1: Piece)

A frozen dataclass. Lives in `domain.py`.

| Field | Type | Description |
|---|---|---|
| genre | str | genre name |
| voice_count | int | number of voices |
| total_bars | int | computed result of skeleton assembly |
| bar_length | Fraction | from metre |
| metre | tuple[int, int] | time signature |
| arc | DramaturgicArc | refined nested tension model |
| regions | list[FormalRegion] | ordered by region_index; §17 Level 2 |
| coverage_validated | bool | True after tiling check passes |

### FormalRegion (Level 2: Region)

A frozen dataclass. Lives in `domain.py`.

| Field | Type | Description |
|---|---|---|
| region_index | int | 1-based position |
| start_bar | int | first bar |
| end_bar | int | last bar (inclusive) |
| sections | list[SectionSpec] | ordered by start_bar; §17 Level 3 |
| active_cells | list[int] | cell indices from CellTables |
| primary_cell | int | cell index for the region's melodic lead |
| continuity_cell | int or None | cell retained from previous region; None for first |
| peak_tension | float | 0.0-1.0, from global envelope |
| register_band | tuple[int, int] | MIDI pitch range |
| rhetorical_function | str | dispositio label |
| shape_function | str | regional arc shape name |

### SectionSpec (Level 3: Section)

A frozen dataclass. Lives in `domain.py`. Replaces the previous
separate `Section` (skeleton-level) and per-type spec lists.

| Field | Type | Description |
|---|---|---|
| span_type | str | `"entry"`, `"episode"`, or `"cadence"` |
| start_bar | int | 1-based |
| bars | int | bar count |
| local_key | str | key string |
| treatment | str or None | entry treatment; None for episodes and cadences |
| lead_voice | int | 0-based |
| is_climax | bool | at most one True |
| spec | EntrySpec or EpisodeSpec or CadenceSpec or None | filled at Phase 4; None during skeleton build |

The `spec` field is None during skeleton building (Phases 1-3) and
filled during Phase 4 (Fill Sections). Once filled, the SectionSpec
is frozen and never modified. The type of `spec` corresponds to
`span_type`: entries carry EntrySpec, episodes carry EpisodeSpec,
cadences carry CadenceSpec.

### PieceSkeleton (intermediate, not in FormalPlan)

The skeleton is the Phase 2 output before specs are filled. It has
the same structure as FormalPlan but with all `spec` fields set to
None. After Phase 4 fills every spec, the skeleton becomes the
FormalPlan. No separate skeleton type is needed — the FormalPlan
with unfilled specs *is* the skeleton.


---

## 13. Structural Invariants

The skeleton builder enforces these by construction. A skeleton that
passes its own validation cannot produce a `FormalPlan` that violates
any of them.

| ID | Criterion | Severity |
|----|-----------|----------|
| G1 | Climax section must use a non-plain treatment (if any non-plain treatment exists) | HARD |
| G2 | No `statement` entry may have higher mean tension than any `stretto` entry | SOFT/HARD |
| G3 | Register upper bound for voice 0 in the climax entry must be at or above register apex | HARD |
| G4 | At least as many cadences in the second half as in the first | SOFT |
| G5 | No cadence may land on the climax bar or within 1 bar before it | HARD |
| G6 | At every section boundary, keys must be related (identical, dominant, subdominant, or relative) | HARD |
| G7 | The last section before the closing cadence must be an entry, not an episode | HARD |
| G8 | The closing cadence span must be at most 20% of total bars | SOFT |

### Tiling Invariants (from §17)

| ID | Criterion | Severity |
|----|-----------|----------|
| T1 | Every bar in [1, total_bars] belongs to exactly one section | HARD |
| T2 | Every section belongs to exactly one region | HARD |
| T3 | Sections within a region are contiguous (no gaps between them) | HARD |
| T4 | Regions tile from bar 1 to total_bars with no gaps and no overlaps | HARD |
| T5 | region.start_bar == region.sections[0].start_bar | HARD |
| T6 | region.end_bar == last section's start_bar + bars - 1 | HARD |

Validation checks T1-T6 per-region first (sections within a region
tile contiguously), then across regions (regions tile from bar 1 to
total_bars). Two smaller checks instead of one global one.


---

## 14. Three-Level Planning Hierarchy

The planning system operates at three levels. Each constrains the one
below. Decisions flow top-down; failures propagate bottom-up.

### Level 3 — Dispositio (global arc)

The rhetorical plan for the entire piece. Determines the number and
character of formal regions, the tension arc across all regions, the
climax placement, and the key journey.

### Level 2 — Region plan (motivic palette)

Groups consecutive skeleton sections into formal regions that share a
motivic palette. Each region draws a subset of cells from the cell
tables and maintains continuity with adjacent regions. This governs
which material is heard where.

### Level 1 — Cell operations (surface)

The individual transformations applied to cells within a section:
fragmentation, sequence, stretto, inversion, voice exchange. These
are the note-level realisation.

Level 2 sits between the skeleton (which declares structure) and the
cells (which provide material), deciding which material is active in
which part of the piece.


---

## 15. Sub-Planner Responsibilities

### skeleton_planner

Builds the skeleton from genre, pair, voice count, key journey, coarse
arc, and formal template. Contains all global structural logic.
Partitions sections into regions. Enforces invariants G1-G8 and T1-T6.

### arc_planner

Called twice. First call (Phase 1): produces the coarse arc (global
envelope only, no regions). Second call (Phase 3): produces the
refined arc using the skeleton's actual region boundaries.
`tension_at(arc, bar)` computes the two-level value
(envelope × regional phase).

### entry_planner

Receives one SectionSpec (type `"entry"`) and `prior_pitches` per call.
Does not choose treatment or lead voice — those come from the skeleton.

### episode_planner

Receives one SectionSpec (type `"episode"`) and `prior_pitches` per call.
Seeds first-note octave from `prior_pitches`. Consults `CellTables`.

### cadence_planner

Receives one SectionSpec (type `"cadence"`) per call. Threading is not
applied (cadences are structural arrivals). Scope: intermediate
cadences only. The final cadence is owned by the closing generator.

### key_planner

Called once before skeleton building. Produces the key journey as
`(bar, key)` pairs. Consumed by the skeleton builder.


---

## 16. Rendering Loop

The rendering layer iterates the FormalPlan using the §17 containment
hierarchy:

```python
prior_pitches = {v: None for v in range(plan.voice_count)}

for region in plan.regions:
    for section in region.sections:
        renderer = pick_renderer(section.span_type)
        notes = renderer.render(
            spec=section.spec,
            prior_pitches=prior_pitches,
            region=region,         # region context available
            pair=pair,
            scoring=scoring,
        )
        all_notes.extend(notes)
        if section.span_type == "cadence":
            prior_pitches = {v: None for v in range(plan.voice_count)}
        else:
            prior_pitches = extract_exit_anchors(notes)
```

The key change from the previous architecture: the renderer knows
which region it is in. It has access to `region.active_cells`,
`region.peak_tension`, `region.register_band`, and
`region.rhetorical_function`. This context was previously unavailable
because the FormalPlan had no region containment.


---

## 17. Peroratio Architecture

### 17.1 The Peroratio Is a Region, Not a Special Case

The peroratio is a FormalRegion with `rhetorical_function == "peroratio"`.
It contains one or more SectionSpecs like any other region. The sections
within the peroratio are standard types (entry, cadence).

The closing generator (imitative template §6.3) receives the peroratio
region and fills its sections. The internal layers (tonic return,
liquidation, pedal, formula, coda) are the closing generator's
internal decomposition of the sections it was given — not additional
section types in the skeleton.

**Minimum peroratio structure (2-voice invention):**

```
SectionSpec: entry, 2 bars, key=I, treatment=statement  (tonic return)
SectionSpec: cadence, 2 bars, key=I                      (closing cadence)
```

The closing generator fills the entry spec with notes that include
the tonic return and approach material. The cadence spec is filled
by the cadence planner as usual. The liquidation and formula layers
are internal to the entry spec's note generation — they are not
separate skeleton sections.

**Extended peroratio (fugue):**

```
SectionSpec: entry, 3 bars, key=I, treatment=stretto    (stretto return)
SectionSpec: entry, 2 bars, key=I, treatment=statement   (pedal + tonic return)
SectionSpec: cadence, 2 bars, key=I                      (closing cadence)
```

The closing generator may produce multiple entry specs within the
peroratio region. Each is a standard SectionSpec with type `"entry"`.

### 17.2 Why No Architectural Exception

The previous design had the closing generator "bypass the
entry/episode/cadence pipeline." This violated the §17 hierarchy and
created two rendering paths — one for normal sections and one for the
peroratio. The revised design keeps one path. The closing generator
is more sophisticated in how it fills its sections (it shapes both
voices simultaneously for the approach), but it produces standard
SectionSpecs that the rendering loop processes identically.


---

## 18. What Does Not Change

- All existing domain types (EntrySpec, EpisodeSpec, CadenceSpec) are
  unchanged in their fields.
- The renderers are completely unchanged in their interfaces.
- All laws remain in force.
- The subject library, subject generator, and scoring are unchanged.
- The separation between specification layer and realisation layer
  is unchanged.
- The `ResolvedBrief` and `GeneratedSubjectPair` are unchanged.
- The exordium recipe system is unchanged.

What changes: FormalPlan gains `regions` (ordered list of FormalRegion)
and loses the three flat lists (list[EntrySpec], list[EpisodeSpec],
list[CadenceSpec]). The specs now live inside their SectionSpecs,
which live inside their FormalRegions. Iteration is always top-down
through the §17 hierarchy.


---

## 19. Items Not Addressable at Plan Level

**Rendered tension verification.** Whether the rendered tension at
bar N matches the planned tension curve can only be checked after
rendering. Out of scope for the planner.

**Seam melodic quality.** Whether the last note of an episode and
the first note of the next entry form a good melodic approach is a
note-level question. G6 (key coherence) is the coarsest planning-
level handle. Seam pitch threading (§8) addresses this at spec-build
time but cannot guarantee melodic beauty.

**Onset density at climax.** Planned treatment implies expected onset
density, but actual density depends on rendering.


---

## 20. Research Foundation

**Hierarchical plan-then-generate.** The dominant approach in
algorithmic composition. Cascaded diffusion (Wang et al., 2024)
defines hierarchical music language where each level focuses on
semantics at a certain scope.

**Schenkerian analysis.** Schenker's three levels — background
(I-V-I skeleton), middleground (form and harmonic regions),
foreground (notes) — map to Sérenda's Piece → Region → Section
hierarchy.

**Tension models.** Lerdahl & Krumhansl (2007): tension from
hierarchical distance in tonal pitch space. Farbood (2012): listeners
perceive the trend over a moving window (~3 bars at moderate tempo).

**MorpheuS** (Herremans & Chew, 2017): fits music to a prescribed
tension profile. Known failure: awkward moments at section boundaries.
This is the seam problem (§8).

**Constraint programming.** Anders & Miranda (2011): note-level and
phrase-level voice-leading via backtracking. Applicable to renderers,
not to the skeleton planner.


---

## 21. Summary of Resolved Gaps

This revision addresses six gaps identified in the skeleton design
review:

| Gap | Resolution | Section |
|-----|-----------|---------|
| Arc-region circularity: arc needs regions, skeleton needs arc | Two-pass arc: coarse envelope first, refined arc after skeleton | §3.1, §7.6 |
| Episode sizing unspecified | Default heuristic (2 bars/step) with adjustment at fill time | §4.6 |
| Cadence bar accounting ambiguous | Cadence sections are additional bars, not carved from neighbours | §4.5 |
| Peroratio architectural exception | Peroratio is a standard region; closing generator fills standard sections | §17 |
| Cell-to-region assignment unspecified | Explicit rotation algorithm: kopfmotiv primary in exordium/peroratio, secondary cells rotate through development | §5.5 |
| Lead voice rotation unspecified | Alternation rule with climax exception | §5.6 |

Additionally, the FormalPlan structure was revised to honour
definitions.md §17 (Piece Decomposition). The three flat lists
(list[EntrySpec], list[EpisodeSpec], list[CadenceSpec]) are replaced
by the containment hierarchy: FormalPlan.regions[].sections[].spec.

---

*End of architecture document.*
