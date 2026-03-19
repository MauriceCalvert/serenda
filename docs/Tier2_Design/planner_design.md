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

One entry (stretto or statement, depending on piece length and climax
position) followed by the closing cadence. Peroration begins no later
than four bars before the final cadence. Key: home key.

The final section before the closing cadence is always an entry (not an
episode). This is enforced in the skeleton, not checked after the fact.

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

## What Changes in the Planner

`Planner.plan()` adds one step at the beginning and threads exit anchors
through the section build loop:

1. Accept suggested bar count from brief as rough target (not a constraint)
2. **Build formal skeleton** ← new; outputs the actual `total_bars`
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
balance of exposition/development/peroration.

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

**`arc_planner.py`**: unchanged in interface. Called once by `Planner`
before skeleton building; its outputs (tension curve, register apices)
are passed to `skeleton_planner` and thence to sub-planners as context.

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
| G8 | Proportional close | SOFT | D |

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
