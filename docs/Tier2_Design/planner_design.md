# Planner Design

*Last updated: 2026-03-18*

---

## The Problem the Current Planner Has

The current `Planner.plan()` calls sub-planners in a fixed sequence:
estimate bars → key journey → arc → cadences → entries → episodes →
validate coverage. Each stage commits before the next runs. By the time
episodes are planned, the treatment of each entry has already been fixed
locally by `entry_planner` — but `entry_planner` had no knowledge of
where episodes would land, what key the seams would carry, or whether
the treatment sequence across all entries would make rhetorical sense as
a whole.

The global decisions — treatment sequence, formal proportions, section
ordering, seam keys — emerge as side-effects of sequentially-applied
local logic. They are never declared. A piece that sounds wrong has a
global shape that nobody decided; it arrived by accumulation.

The fix is not to add an assessor to catch accumulation errors. It is to
make the planner declare the global shape first, before any section
planner runs, so that the global decisions are made explicitly and
section planners execute them rather than discover them.

---

## The New Layer: the Formal Skeleton

Between "estimate total bars" and "plan sections" there must be a new
step: build a **formal skeleton**. The formal skeleton is a complete
description of the piece's structure before any section is filled in. It
specifies, for every section in the piece:

- What it is: entry, episode, or cadence
- Where it starts and how many bars it occupies
- What key it is in
- What treatment it uses (for entries)
- Whether it contains the climax

Once the skeleton exists, every global property of the piece is decided:

- The treatment sequence is declared (not derived entry-by-entry)
- The key at every section boundary is known (seams are coherent by
  construction, not patched after the fact)
- The climax is a property of a specific section, not a bar computed from
  a formula applied to total_bars
- Proportions are set (exposition, development, and peroration each
  occupy a declared range of bars)
- The section ordering obeys baroque rhetorical logic

Section planners then receive a slot from the skeleton and fill in its
detail. They make no global decisions. `entry_planner` does not choose
treatment — it receives the treatment and assigns register targets,
octaves, and stretto offset. `episode_planner` does not decide how many
bars to use or what keys to bridge — it receives start, length, and the
two keys and derives the fragment and transposition. `cadence_planner`
does not decide where cadences go — it receives the bar and key.

---

## What the Skeleton Declares

### Section slots

A slot is a record with:

- Section type: entry, episode, or cadence
- Start bar (1-based)
- Bar count
- Local key
- Treatment (entries only; None for episodes and cadences)
- Climax flag (at most one slot is marked as the climax)
- Lead voice (entries and episodes)

The slot list, ordered by start bar, covers every bar from 1 to
total_bars with no gaps and no overlaps. The skeleton builder is
responsible for this; `_validate_coverage` in `Planner` confirms it
after all slots are filled into specs.

### What the skeleton does not carry

The skeleton does not carry pitches, degrees, fragments, register
bounds, or octaves. Those are section-planner responsibilities. The
skeleton knows the shape of the piece; the section planners know the
notes.

---

## Total Bars Is an Output, Not an Input

A brief may suggest a bar count. That suggestion is a rough target, not
a constraint. The skeleton builder assembles sections from musical logic
-- exposition size from voice count and subject length, development
entries from key areas, episode bars from key distance, peroration from
the final-entry and cadence rules -- and the actual bar count is the sum
of what results. If the result differs from the suggested count, the
builder logs a warning (L021) but does not force-fit sections to hit a
number. The `total_bars` field of `PieceSkeleton` is the computed result
of skeleton assembly; it is never the input to that assembly.

The COT failure mode this prevents: a planning pass that starts from a
fixed bar count, tries to fill it, discovers the slots sum to a different
number, and then either truncates sections or pads with unmotivated
material. Both are wrong. The bar count is whatever the musical structure
requires.

---

## How the Skeleton Is Built

The skeleton builder applies baroque structural logic for the declared
genre. The inputs are: subject pair (specifically its bar length and
subject duration, which determine exposition size and entry window),
genre, affect, voice count, and a suggested bar count from the brief
(rough target only -- see above).

### Exposition

One entry per voice, each entry occupying the subject length rounded up
to the nearest bar. All treatment: statement. Key: home key throughout.
This is invariant across all genres. The exposition is always a plain,
recognisable statement of the material in every voice before development
begins.

### Key arc

The key journey is derived from genre and total bars as at present. But
the skeleton builder uses the key journey immediately to assign keys to
every subsequent slot, rather than passing the journey on for later
planners to interpret. Once the skeleton is built, "what key is section
X in?" is answered by reading the slot, not by searching the key
journey.

### Development section

The development section runs from the bar after the exposition to the
peroration. It is divided into episodes and entries alternating. The
skeleton builder:

1. Determines how many development entries are needed: one per key area
   after the home key (at minimum), plus additional entries at the
   discretion of the total bar count.

2. Assigns a treatment to each development entry following the normative
   arc from design.md section 4.6:
   - Remote key entries: fragmentation or inversion
   - Entries moving toward home key: head_sequence (episodic — see below)
   - Entries approaching the climax: stretto or diminution

   The treatment sequence is assigned globally, not per-entry from a
   local tension lookup. The tension curve produced by arc_planner is
   consulted as a cross-check: if the skeleton's treatment assignment
   at a given bar conflicts grossly with the tension curve (e.g. stretto
   at a bar with tension 0.1), the skeleton builder flags this as an
   internal inconsistency and revises the climax placement rather than
   accepting the conflict.

3. Places the climax flag on the highest-intensity development entry —
   the one with stretto or the most compressed treatment. The climax
   bar is a consequence of this choice, not a formula applied to
   total_bars.

4. Sizes episodes from the key distance they must bridge: the number of
   bars is derived from the transposition steps required, not from
   whatever bars are left over.

5. Checks that consecutive slots have related keys (identical, dominant,
   subdominant, or relative major/minor). If the key journey produces
   an unrelated seam, the skeleton builder inserts a pivot episode to
   bridge it. Unrelated seams are never accepted; they are corrected
   at skeleton-build time.

### Peroration

The closing section of the piece — a first-class formal section with
its own internal structure, not a cadence stamp. Owned entirely by
the closing generator (see `formal_section_generators.md`).

The peroration contains up to five layers, genre-dependent:
1. Tonic return (subject entry in home key)
2. Intensification (stretto, pedal point, harmonic acceleration)
3. Liquidation (motivic simplification, stepwise convergence)
4. Formula (the cadential V-I pattern from templates.yaml)
5. Coda (optional: plagal extension, held chord, flourish)

Proportions vary by genre: 10-15% for chorale, 15-25% for invention,
20-30% for fugue/fantasia. These are declared in genre YAML as
`peroratio.proportion: [min, max]`.

The middle generator hands its exit state to the closing generator
at the peroratio boundary. The skeleton builder assigns all peroratio
slots to the peroratio region (G7: final pre-cadence section is an
entry). Peroration begins at the first slot with
`rhetorical_function == "peroratio"`. Key: home key throughout.

---

## Treatment Sequence as a Planned Property

The treatment each development entry receives is a global decision. It
depends on:

- The entry's position in the rhetorical arc (where in the piece it
  falls relative to exposition, climax, and close)
- The voice count (stretto requires at least two voices)
- Whether the subject pair supports stretto (stretto_offsets non-empty
  and quality >= 0.6)
- The keys surrounding the entry (inversion at a remote key; fragmentation
  deepest in the development)

None of these require knowledge of individual note-level detail. They are
all available at skeleton-build time.

The skeleton builder produces a complete treatment sequence for the piece.
A development section where every entry is a plain statement is a skeleton-
build failure, not something that can happen silently and be detected later.

---

## Seam Pitch Threading

### The problem

`assign_octaves` seeds the first note of each section from the centre of
the register target. It has no knowledge of where the previous section
ended. At every section seam, the first note of section B is therefore
placed independently of the last note of section A. The result is
unpredictable interval leaps at boundaries — potentially large ones.

### The mechanism

The planner builds sections in bar order. After each section spec is
produced, it extracts an **exit anchor** — the MIDI pitch of the last
harmonically strong beat in each active voice — and passes it forward as
`prior_pitches: dict[int, int]` to the next section planner. The next
section planner passes `prior_pitches` to `assign_octaves`, which uses
it to seed the octave of the first note instead of the register centre.

L025 is not violated: every octave is still computed from an explicit
(degree, octave, key) tuple. The prior pitch changes which octave is
chosen; it does not bypass the computation.

### The exit anchor is the last strong-beat note

The anchor is **not** the last note of the section. The last note of an
episode is typically a weak-beat passing tone; anchoring the next section
to it would produce an approach to the wrong pitch. The anchor is the
last note falling on a metrically strong beat — in practice, the last
fragment arrival for episodes and the last subject degree on a strong
beat for entries. For cadences, see below.

### Cadence boundaries suppress threading

A cadence is a structural arrival, not a melodic continuation. The entry
that follows a cadence is a fresh rhetorical statement; baroque practice
treats it as a new beginning. Constraining its first note to approach
from the cadential tonic pitch is musically wrong and would counteract
the sense of fresh departure that entries after cadences require.

Threading is therefore suppressed at cadence boundaries. When the
preceding slot is a cadence, `prior_pitches` is passed as `None` for all
voices and `assign_octaves` falls back to the register centre.

### Large register leaps at arc-driven shifts are expected

When the arc drives a substantial register change between sections —
for example, a mid-range episode followed by a climax entry targeting the
upper register — there may be no octave of the new section's first degree
that is both close to the prior pitch and within the new register target.
In this case, `assign_octaves` picks the octave closest to the prior pitch
that still lies within the register target. The resulting interval at the
seam may be a sixth or an octave. This is not a threading failure; it is
an unavoidable consequence of the planned register arc and should not be
treated as a bug.

A seam leap is a threading failure only if the prior pitch and the new
register target overlap and a smooth approach was nonetheless not found.
If they do not overlap, the leap is architecturally intended.

### Voices silent in section A

An episode may use only one voice; the entry that follows uses both.
The voice that was silent in the episode has no prior pitch. For that
voice, `prior_pitches[voice]` is `None` and `assign_octaves` falls back
to the register centre. No special case is needed in code beyond a
`None` check.

### Voice assignment mismatch

The prior pitch of each voice is tracked by voice index. If the skeleton
assigns the subject to voice 1 in section B but voice 1 was carrying the
countersubject in section A, voice 1's exit anchor is from the
countersubject — which is the correct anchor for voice 1's melodic
continuation regardless of which thematic role it plays next. Threading
is per-voice, not per-role. This is the intended behaviour.

### Replanning invalidates the chain

If the skeleton builder revises a slot after specs have already been
built for later slots — for example, inserting a pivot episode changes
the exit anchor of the section before it — all subsequent specs must be
rebuilt because their first-note anchors have changed. Replanning is
therefore a full rebuild from the revised slot onward, not a patch of the
affected slot alone. The build loop must support this.

### Summary of rules

| Situation | Behaviour |
|---|---|
| Normal seam (episode → entry, entry → episode) | Thread last strong-beat pitch per voice |
| Cadence boundary | Suppress threading; use register centre |
| Voice was silent in preceding section | Use register centre for that voice |
| Prior pitch outside new register target | Pick nearest in-target octave; leap is expected |
| Prior pitch inside new register target | Smooth approach expected; large leap is a bug |
| Skeleton slot revised mid-build | Rebuild all subsequent specs from revised slot |

---

## Three-Level Planning Architecture

The planning system operates at three levels. Each level constrains the
one below it. Decisions flow top-down; failures propagate bottom-up.

### Level 3 — Dispositio (global arc)

The rhetorical plan for the entire piece. Determines the number and
character of formal regions, the tension arc across all regions, the
climax placement, and the key journey. This is the `PieceSkeleton` plus
the `DramaturgicArc`. Already designed (see above and arc_planner.md).

### Level 2 — Region plan (motivic palette)

Groups consecutive skeleton slots into **formal regions** that share a
motivic palette. Each region draws a subset of cells from the validated
cell catalogue and maintains continuity with adjacent regions. This is
the layer that governs which material is heard where — the "snippets
stay, others are replaced" pattern audible in Bach's extended works.
Not yet built; specified below.

### Level 1 — Cell operations (surface)

The individual transformations applied to cells within a section:
fragmentation, sequence, stretto, inversion, voice exchange. These are
the elaboratio — the note-level realisation. Already designed (cells.py,
episode_renderer.md, pair_design.md §9, §12).

Level 2 is the missing layer. The skeleton declares structure; the cells
provide material; but nothing currently decides which material is active
in which part of the piece. The region plan fills this gap.

---

## Formal Regions

### What a region is

A formal region is a group of consecutive sections (entries, episodes,
cadences) that share a motivic working set and serve a common rhetorical
function. A region is not a section — it spans multiple sections. A
22-bar invention might have 4 regions; a 48-bar fugue might have 6-8.

Regions are the compositional unit between "the whole piece" and "one
episode." They are what gives a piece its sense of paragraphs — the
listener hears the material shift when a new region begins, even though
individual cells may persist across the boundary.

### Region properties

Each `FormalRegion` carries:

- **region_index**: position in the sequence (0-based).
- **start_bar, end_bar**: the bar range this region spans.
- **active_cells**: list of cell indices from the vetted catalogue
  (typically 2-3 cells). These are the cells available for episodes
  and development entries within this region.
- **primary_cell**: the cell that carries the melodic lead in episodes.
  This is the cell the listener associates with the region's character.
- **continuity_cell**: a cell retained from the previous region to
  ensure audible connection. None for the first region. Must be a
  member of active_cells.
- **density_target**: derived from the regional peak tension (see
  §Multi-Dimensional Arc below).
- **register_band**: derived from the arc's register targets — the
  pitch range this region operates within.
- **peak_tension**: the maximum tension this region is allowed to
  reach. Set by the global envelope. Each region's internal arc
  scales to this value.
- **rhetorical_function**: the region's role in the dispositio (see
  §Dispositio Mapping below). Values: "exordium", "narratio",
  "propositio", "confutatio", "confirmatio", "peroratio".

### The continuity rule

At every region boundary, at least one cell must persist from the
previous region's active set into the new region's active set. This
is the continuity_cell. It ensures that the listener hears a thread
connecting adjacent regions even as the primary material shifts.

The continuity cell typically moves from primary to secondary role:
if cell A was primary in region 1 and cell B becomes primary in
region 2, cell A should appear at least once in region 2 (as the
accompanying voice or tail figure in the first episode) before
dropping out of the active set in region 3.

A region boundary where the entire cell set changes with no overlap
is a rhetorical rupture — appropriate only at the climax or after a
structural cadence that marks a major formal division.

### Region assignment to slots

Each `SectionSlot` in the `PieceSkeleton` receives a `region_index`
linking it to its parent `FormalRegion`. The skeleton builder creates
regions first, then populates slots within each region. The episode
planner receives the region's active cell set and queries the
`CellCompatibilityTable` (pair_design.md §12) for valid combinations
at the section's required transposition level.

### How regions are derived

The skeleton builder partitions the slot sequence into regions using:

1. **Key area boundaries.** A new key area (from the key journey)
   typically starts a new region. Not always — two adjacent key areas
   may share a region if the transition is brief.

2. **Cadence boundaries.** A structural cadence (PAC, not HC) marks a
   natural region boundary. The cadence belongs to the ending region;
   the next entry starts a new region.

3. **Tension contour.** A significant change in tension level (e.g.
   from the post-climax relaxation to the peroration rebuild) starts
   a new region even without a key change.

4. **Minimum region size.** A region must span at least 3 bars (2 for
   short pieces). Smaller groups are merged into the adjacent region.

The number of regions is an output of this partitioning, not an input.

### New data types

```
FormalRegion:
    region_index:        int
    start_bar:           int
    end_bar:             int
    active_cells:        list[int]       # indices into vetted cell list
    primary_cell:        int             # index into vetted cell list
    continuity_cell:     int | None      # None for first region
    peak_tension:        float           # 0.0-1.0, set by global envelope
    density_target:      float           # derived from peak_tension via transfer fn
    register_band:       tuple[int, int] # MIDI pitch range
    rhetorical_function: str             # dispositio label
    shape_function:      str             # regional arc shape, from dispositio template
```

`PieceSkeleton` gains: `regions: list[FormalRegion]`.
`SectionSlot` gains: `region_index: int`.

---

## Nested Tension Arcs

### The problem with the current model

The current `arc_planner` produces a single piecewise-linear tension
curve: rise from 0.1 to 1.0, fall to 0.3, fall to 0.05. This is wrong.
A real piece does not have one hill of tension. It has a series of waves
— each region builds tension and releases it, and the successive peaks
form a larger shape that builds toward the climax.

BWV 582 demonstrates this clearly: variations 1-12 build through several
sub-arcs to a climax, variations 13-15 form a quiet intermezzo (a
deliberate trough), then variations 16-20 rebuild to the final peak
before the fugue. Within the first 12, there are smaller groupings
(Alain's 7×3 model) each with their own internal rise and fall.

### The nested model

Tension at any bar is determined by two independent factors:

**Global envelope.** A monotonic-to-climax shape that sets the peak
tension each region is allowed to reach. Regions before the climax
have progressively higher peaks. Regions after the climax have
progressively lower peaks. The envelope is not a bar-by-bar curve —
it assigns one value per region.

**Regional phase.** Each region has its own internal build-release
cycle. The region starts at low tension, builds to its peak, then
releases before the next region begins. The release at the end of a
region is what gives the listener the sense of a cadential arrival
before the next paragraph starts.

The actual tension at bar N is:

```
tension(bar) = regional_shape(local_position) × region_peak_tension
```

Where `local_position` is the bar's position within its region
(0.0 = region start, 1.0 = region end), and `regional_shape` is a
normalised build-release curve (rises from ~0.2 to 1.0, falls back
to ~0.1).

### Example: 22-bar invention, 4 regions

```
Region 0 (exordium):   bars 1-6,   peak = 0.3
Region 1 (narratio):   bars 7-11,  peak = 0.6
Region 2 (confutatio): bars 12-17, peak = 1.0  ← climax
Region 3 (peroratio):  bars 18-22, peak = 0.5
```

Within region 1 (bars 7-11), tension rises from ~0.12 at bar 7 to
~0.6 at bar 10, then falls to ~0.06 at bar 11 (the cadence that
closes the region). The listener hears a complete rhetorical gesture
— departure, development, arrival — before region 2 begins.

The global shape across region peaks: 0.3 → 0.6 → 1.0 → 0.5. This
is the tide coming in and going out.

### The regional shape function

The internal shape of a region depends on its rhetorical function:

- **Exordium**: gradual rise, no sharp peak. Shape is more plateau
  than hill — the opening establishes, it doesn't climax.
- **Development regions** (narratio, propositio): classic build-release.
  Rise through ~70% of the region, peak, release in the final ~30%.
- **Confutatio** (climax region): steeper build, peak at ~80% of the
  region's span, brief but intense release.
- **Confirmatio** (post-climax): gentler build to a moderate peak,
  longer release.
- **Peroratio**: similar to exordium but in reverse — starts with
  moderate energy (the final entry), broadens and settles.

These shape functions are data (YAML), not code. They live in
`data/rhetoric/dispositio/` alongside the affect-specific modifiers.

### Multi-dimensional transfer functions

The tension value at each bar drives four realised dimensions, each
through its own transfer function:

**Textural density** (voices and contrapuntal complexity):
```
tension → density:  0.0-0.3 = 1-2 voices, simple
                    0.3-0.7 = all voices, moderate counterpoint
                    0.7-1.0 = all voices, stretto/combination
```

**Rhythmic activity** (note value subdivision):
```
tension → activity: rises faster than density, peaks before it.
                    0.0-0.2 = crotchets/minims
                    0.2-0.5 = quavers
                    0.5-1.0 = semiquavers, running figuration
```

**Register** (pitch space):
```
tension → register: expands with tension, contracts at cadences.
                    Low tension = narrow band near centre.
                    High tension = full range toward apices.
                    Cadential bars = contraction regardless of tension.
```

**Motivic integration** (how much of the original theme is audible):
```
tension → integration: U-shaped.
                       Low tension = full theme (exposition/peroration).
                       Medium tension = fragments, sequences.
                       High tension = recombination (stretto, combination).
```

These transfer functions are affect-dependent. A Klage piece maps
tension to register differently from a Freude piece — Klage keeps a
narrow, dark register even at high tension; Freude expands freely.
The functions live in the affect YAML files as parameterised curves.

### What replaces what

The current `arc_planner.plan_arc` produces:
- `climax_bar`: replaced by the climax region's bar range
- `tension_curve`: replaced by the nested model (envelope × regional phase)
- `register_apex_upper/lower`: retained but now modulated by the register
  transfer function

`tension_at(arc, bar)` still works but now computes the nested value
instead of reading from a flat list. The interface to downstream
consumers is unchanged.

---

## Dispositio Mapping

### The rhetorical framework

Baroque composition was explicitly modelled on classical rhetoric.
Mattheson's Der vollkommene Capellmeister (1739) mapped the six-part
oration onto musical form. Bartel's Musica Poetica (1997) documents
the tradition comprehensively. The mapping is:

1. **Exordium** — introduction. Establishes key and theme. The listener
   must know what the piece is about before development begins.
2. **Narratio** — first development. Theme stated in a new key or voice
   combination. The argument begins to unfold.
3. **Propositio** — the thesis crystallises. The main developmental
   technique becomes clear (sequential episodes, invertible counterpoint).
4. **Confutatio** — the counter-argument. Maximum tension, remote keys,
   most complex transformations. The climax lives here.
5. **Confirmatio** — resolution. Return toward home key, material
   recombined. The argument is settled.
6. **Peroratio** — conclusion. Final statement, closing cadence.

### Genre-specific templates

Not every genre uses all six stages. The skeleton builder selects from
genre-specific templates:

**Invention** (short, 2-voice):
```
exordium → narratio → confutatio → peroratio
```
Propositio and confirmatio are collapsed — the piece is too short for
six distinct stages.

**Fugue** (extended, 3+ voice):
```
exordium → narratio → propositio → confutatio → confirmatio → peroratio
```
Full six-stage dispositio. The propositio is where the episode technique
is established. The confirmatio is the post-climax stretto or return
that resolves the argument before the final cadence.

**Templates are data** (A003). They live in `data/rhetoric/dispositio/`
as YAML files, one per genre. Each template specifies:

- The sequence of rhetorical stages
- For each stage: the default regional shape function, the permitted
  treatments, and the expected proportion of total bars (soft target)

### Soft binding

The dispositio labels influence defaults but do not constrain rigidly.
The skeleton builder can override any default when the material demands
it — for example, if the cell compatibility table shows that the best
stretto clique works at a transposition level that the confutatio's
key doesn't support, the skeleton builder may shift the climax to a
different region rather than force an incompatible stretto.

The label is a starting point and an audit trail, not a straitjacket.
Mattheson's scheme was descriptive; Bach did not label his sections.
The system uses the labels to make the rhetorical intent explicit and
auditable, while allowing the material to override the plan.

---

## What Changes in the Planner

`Planner.plan()` adds one step at the beginning and threads exit anchors
through the section build loop:

1. Accept suggested bar count from brief as rough target (not a constraint)
2. **Build formal skeleton** ← new; outputs the actual `total_bars`
   a. Key journey (from key_planner, unchanged)
   b. Global envelope: assign peak tensions per region
   c. Partition slots into regions (key areas, cadence boundaries, tension contour)
   d. Assign dispositio labels from genre template
   e. Assign regional shape functions from dispositio labels
   f. Assign cell sets per region from CellCompatibilityTable
   g. Assign treatments per entry from dispositio + envelope
3. Initialise `prior_pitches: dict[int, int | None]` to all `None`
4. For each slot in the skeleton (in bar order):
   - Call the appropriate section planner with the slot and `prior_pitches`
   - Append the resulting spec to entries / episodes / cadences
   - **Update `prior_pitches`** from the spec's exit anchors
   - If the slot is a cadence, reset `prior_pitches` to all `None`
5. Validate coverage (unchanged — now a postcondition check, not a
   correctness mechanism)
6. Return FormalPlan (unchanged)

The sub-planners receive slots rather than deriving structure from
scratch. Their signatures change: they accept a slot plus supporting
context (subject pair, scoring, arc register targets, prior_pitches) and
return a single spec. They no longer decide what to plan; they decide how
to plan what they have been given.

The arc planner still runs, because the tension curve and register apex
values are needed for register target derivation. But the arc planner's
output is no longer the source of treatment decisions. Treatment comes
from the skeleton.

---

## What Does Not Change

- `FormalPlan` and all domain types are unchanged
- The renderers are completely unchanged
- All laws remain in force
- The subject library and scoring are unchanged
- The separation between specification layer and realisation layer is
  unchanged

---

## New Data Types

### PieceSkeleton

A frozen dataclass containing:

- `total_bars: int`
- `bar_length: Fraction`
- `slots: list[SectionSlot]`  (ordered by start_bar)

### SectionSlot

A frozen dataclass containing:

- `section_type: str`  — "entry" | "episode" | "cadence"
- `start_bar: int`
- `bars: int`
- `local_key: str`
- `treatment: str | None`  — treatment string for entries; None otherwise
- `lead_voice: int`
- `is_climax: bool`

`PieceSkeleton` and `SectionSlot` live in `domain.py` alongside the
existing types. The skeleton builder lives in a new module,
`skeleton_planner.py`.

---

## Consequences for Each Sub-Planner

**`skeleton_planner.py`** (new): builds the skeleton from genre,
subject pair, voice count, key journey, and arc. Contains all global
structural logic. Enforces: treatment sequence normative arc, seam key
coherence, climax placement, final section is an entry, proportional
balance of exposition/development/peroration. Partitions slots into
formal regions, assigns dispositio labels from genre template, computes
the global envelope (peak tensions per region), selects regional shape
functions, and assigns cell sets per region from the pair's
CellCompatibilityTable.

**`entry_planner.py`**: receives one `SectionSlot` (type "entry") and
`prior_pitches` per call. Derives register targets and octaves for the
declared treatment and key, seeding the first-note octave from
`prior_pitches` where available. Does not choose treatment; does not
decide lead voice rotation.

**`episode_planner.py`**: receives one `SectionSlot` (type "episode")
and `prior_pitches` per call. Derives fragment, transposition interval,
and imitation offset from the declared key pair and bar count. Seeds
first-note octave from `prior_pitches`.

**`cadence_planner.py`**: receives one `SectionSlot` (type "cadence")
per call. Threading is not applied (cadences are structural arrivals).
Selects suspension and octaves for the declared key and cadence type.

**`arc_planner.py`**: interface unchanged externally. Called once by
`Planner` before skeleton building. Internally replaced: the single
piecewise-linear tension curve becomes the nested model (global envelope
× regional phase). `tension_at(arc, bar)` still works — it computes
the nested value. Transfer functions (tension → density, activity,
register, integration) are loaded from affect YAML and applied by the
skeleton builder when deriving region properties. Register apices are
retained but modulated by the register transfer function.

**`key_planner.py`**: unchanged. Called by `Planner` before skeleton
building; the key journey is consumed entirely by `skeleton_planner`.

---

## What the Skeleton Builder Prevents

By construction, a skeleton that passes its own validation invariants
cannot produce a `FormalPlan` that:

- Has a plain treatment at the climax (the climax slot is marked; the
  treatment is assigned to it before the climax flag is set)
- Has a monotonicity inversion (treatments are assigned in progression
  order, not per-entry local lookup)
- Has an unrelated key at any seam (pivot episodes are inserted at
  build time)
- Ends with an episode before the final cadence (final pre-cadence slot
  is forced to entry type)
- Has a cadence landing on the climax bar (cadences are placed at key
  arrivals; the climax is placed inside a development entry, not a
  cadential arrival)

These were the criteria the abandoned assessor would have checked. They
are now structural invariants of the skeleton, enforced at build time
rather than detected after assembly.

---

## Summary

The global planner is the skeleton builder. It replaces the assess-then-
revise loop with a declare-then-fill architecture: declare the complete
formal shape before any section planner runs; fill each slot with note-
level detail afterwards. The section planners execute; they do not
decide. A wrong piece means a wrong skeleton; fix the skeleton logic,
not the section planners.

Seam pitch threading ensures that the first note of each section
approaches smoothly from the last strong-beat pitch of the preceding
section, within the constraints of the new register target. Threading is
suppressed at cadence boundaries, where fresh rhetorical departure takes
precedence over melodic continuity.


---

## Research Foundation

### Hierarchical plan-then-generate

The dominant approach in algorithmic composition. Sub-task decomposition
studies demonstrate the viability of top-down hierarchical frameworks.
The most elaborate current example is cascaded diffusion (Wang et al.,
2024), which defines a hierarchical music language where each level
focuses on semantics at a certain scope. Brava already has this
separation — `FormalPlan` above the renderers.

### Schenkerian analysis

Schenker's three levels — background (I-V-I skeleton), middleground
(form and harmonic regions), foreground (actual notes) — map loosely to
brava's layers. One caution: Schenkerian theory has no ready place for
the arch-form climax model. Brava's climax-then-release arc is
rhetorical/dramatic, closer to narrative arc theory than to voice-leading
hierarchy. The arc cannot be validated against Schenkerian theory.

### Tension models

**Lerdahl & Krumhansl (2007)** — the foundational formal model. Tension
computed from: hierarchical distance in tonal pitch space, surface
dissonance, distance from the global key centre. Tension depends on
hierarchical context within the whole piece, not just local interval
quality.

**Farbood (2012)** — the empirical counterpart. Parameters: harmony,
pitch height, melodic expectation, dynamics, onset frequency, tempo,
meter, rhythmic regularity, syncopation. Critical finding: listeners
perceive the *trend* over a moving perceptual window, not the
instantaneous value. Harmonic tension integrates over ~10-12 second
windows (~3 bars at 60 bpm in 4/4). Pitch height and onset frequency
operate on ~3-second windows.

### MorpheuS (Herremans & Chew, 2017)

The most directly relevant system. Fits music to a prescribed tension
profile using Chew's Spiral Array measures. Known failure mode: awkward
harmonic moments at section boundaries. This is exactly Gap F — section
seams. MorpheuS solved within-section tension but not between-section
transitions.

### Constraint programming

Anders & Miranda (2011) address note-level and phrase-level voice-leading
via backtracking. These systems do not address global shape, tension arcs,
or section-level proportion. Applicable to brava's renderers; not to the
skeleton planner.

---

## Global Criteria (Structural Invariants)

The skeleton planner enforces these by construction. They were originally
designed as evaluate-then-commit criteria (BigPicture.md Gaps C, D, F, I)
but are now structural invariants of the skeleton, enforced at build time.

### G1 — Climax treatment coherence (Gap D)

The section containing the climax must use a treatment distinguishable
from the default. If any non-plain treatment exists in the plan, the
climax section must not be plain. Severity: HARD.

### G2 — Tension-treatment monotonicity (Gap I)

No `plain` entry may have higher mean tension than any stretto entry.
Soft fault if one entry violated; hard fault if two or more. Severity:
SOFT/HARD.

### G3 — Registral apex proximity (Gaps D, I)

The planned register upper bound for voice 0 in the climax entry must
be at or above the register apex. Severity: HARD.

### G4 — Harmonic rhythm acceleration (Gap D)

At least as many cadences in the second half as in the first. Severity:
SOFT.

### G5 — No cadential release at the climax (Gap D)

No cadence may land on the climax bar or within 1 bar before it.
Severity: HARD.

### G6 — Section seam key coherence (Gap F)

At every boundary between consecutive sections, keys must be related:
identical, dominant, subdominant, or relative major/minor. Severity:
HARD.

### G7 — Final rhetorical weight (Gap D)

The last section before the closing cadence must be an entry, not an
episode. Severity: HARD.

### G8 — Proportional close (Gap D)

The closing cadence span must be at most 20% of total bars. Severity:
SOFT.

### Summary table

| ID | Criterion | Severity | Gap |
|----|-----------|----------|-----|
| G1 | Climax treatment | HARD | D |
| G2 | Tension-treatment monotonicity | SOFT/HARD | I |
| G3 | Registral apex proximity | HARD | D, I |
| G4 | Harmonic rhythm acceleration | SOFT | D |
| G5 | No cadence at climax | HARD | D |
| G6 | Seam key coherence | HARD | F |
| G7 | Final rhetorical weight | HARD | D |
| G8 | Proportional peroratio | SOFT | D |

---

## Items Not Addressable at Plan Level

**Perception-computation gap (Gap C):** Whether rendered tension at bar N
matches the tension curve can only be checked after rendering, using a
Lerdahl/Farbood tension model. Out of scope for the plan-level evaluator.

**Seam register and melodic approach (Gap F, partial):** Whether the last
note of an episode and the first note of the next entry form a good
melodic approach is a note-level question. G6 (key coherence) is the
coarsest available planning-level handle. Seam pitch threading
(§Seam Pitch Threading above) addresses this at spec-build time.

**Onset density at climax:** Planned treatment implies expected onset
density, but actual density depends on rendering.

---

## Open Questions

**Q1 — Key-relatedness definition.** Criterion G6 requires a function
determining whether two keys are musically related. Must be named data
(A003), not embedded logic.

**Q2 — Register measurability scope.** G3 checks planned register
bounds, not rendered pitches. Accepted as a planning-level proxy.

**Q3 — Treatment ranking data source.** G1 and G2 require an ordered
ranking of treatment types from YAML (A003). Suggested ranking
(provisional, highest to lowest intensity): stretto,
inversion_stretto, inversion, augmentation, diminution, plain.

---

## References

- Lerdahl, F. & Krumhansl, C.L. (2007). Modeling Tonal Tension. *Music Perception* 24(4), 329-366.
- Lerdahl, F. (2001). *Tonal Pitch Space*. Oxford University Press.
- Lerdahl, F. & Jackendoff, R. (1983). *A Generative Theory of Tonal Music*. MIT Press.
- Farbood, M.M. (2012). A Parametric, Temporal Model of Musical Tension. *Music Perception* 29(4), 387-428.
- Herremans, D. & Chew, E. (2017). MorpheuS: Generating structured music with constrained patterns and tension. *IEEE Trans. Affective Computing*.
- Anders, T. & Miranda, E.R. (2011). Constraint Programming Systems for Modeling Music Theories and Composition. *ACM Computing Surveys*.
- Mozer, M.C. (1991). Neural network music composition. In *Verteilte Kunstliche Intelligenz*.
- Wang, Z. et al. (2024). Whole-Song Hierarchical Generation of Symbolic Music Using Cascaded Diffusion Models. *ICLR 2024*.
