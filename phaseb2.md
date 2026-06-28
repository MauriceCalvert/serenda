# Phase β2 — the seven generative paths (the canonical road-2 build)

**Supersedes `phaseb.md`.** `phaseb.md` framed road 2 as "direction +
conversation" and left the *mechanism* implicit; the first attempt read that as
permission to keep tuning the four-function model and **thin the figuration** —
the same axis `#0107` was already ear-rejected on (*"still far too dense, mushy,
noodling"*). The operator's verdict on that attempt: it **did not build the seven
primary generative paths as true separate engine functions**, it **ignored roles
8–13**, and it took the density shortcut a third time. This document replaces the
framing with the build the taxonomy actually mandates.

**Precondition.** Phase α (`phasea.md`, `#0111`/`#0110`) has landed: the register
layer is capability-authoritative and the correction lattice is deleted. Every
realiser below enumerates only in-compass pitch levels by construction (D010), so
**`range` faults are zero at source** and stay there. Road 2 reshapes the *same*
episode machinery; it must build on that clean layer, never on the lattice α
removed.

**This is finding `#0113`** (`development-noodles-needs-direction-and-conversation`,
already filed, `open`, scope `src/episode` + `src/planner`). It is the **road-2
expansion the contrapuntal-function design doc explicitly anticipates**:
`docs/Tier3_Design/contrapuntal_function_model.md` §0/FD-5 ships the *four*-function
model (lead/follower/walking/filler) and records that *"the road-2 build (`#0113`)
expands this doc's original four-function vocabulary toward that fuller set —
countersubject / countermelody / free / pedal as distinct generative paths, one
figure at a time."* Phase β2 is that build. Flip `#0113` to `implemented` with a
`## Resolution` in the fix commit; keep `#0107` `wontfix` and link it.

---

## 0. The governing law (the one paragraph the whole build serves)

From `docs/Tier6_Reference/contrapuntal_roles.md` §I and §IV, and
`composition_rule_synthesis.md` §5.1 (P1–P5):

> **Exactly one voice is the foreground *figure* at any instant.** Every other
> voice takes a **distinct** supporting role. The figure **hands off** between
> voices across phrases (rotation), guaranteed legal by invertible counterpoint.
> Support functions are combinable, but **only one layer figures**. The roles are
> **not interchangeable density settings — each is its own generative path, with
> its own rhythm computed from the harmonic/motivic budget (D005).**

Three corollaries bind every decision below:

- **C1 — one dense figure.** At most one voice carries the dense (16th)
  figuration in a phrase. The mush is *two* thematic voices figuring 16ths at
  once; the cure is that the non-lead voices are born on **genuinely coarser
  computed grids**, not thinned dense ones.
- **C2 — distinct supports.** The non-lead voices take *different* functions in a
  phrase (no two share a support role), so the texture reads as a consort of
  distinct line-types, not N copies.
- **C3 — hand-off is the conversation.** The figure rotates across phrases (the
  `FunctionSchedule` already rotates the lead); the supports reassign around it.
  That rotation — not simultaneous figuration — is the "conversation" `#0113`
  asks for.

---

## 1. Diagnosis — exactly why the prior attempt failed, in code

The four-function model (F0–F6, merged `@cb9eff7`) is sound *as far as it goes*,
but it stops at four functions and two latent defects keep the consort lifeless:

1. **The follower shares the lead's grid AND cost.**
   `function_realisers._thematic_contribution`
   ([`src/episode/function_realisers.py:639`](src/episode/function_realisers.py))
   builds *both* lead and follower from `_homogeneous_context` — the voice's *own*
   `rhythm_grid` — and both costs delegate to the same
   `_voice_melodic_cost` (`solver_pair.py:794`). The follower's grid is asserted
   to *equal* `rhythm_grid` (`:692`). So when the schedule assigns
   `[lead, follower, walking]` (a legal state — see below), **two voices figure
   the identical 16th grid with the identical cost**. That is the mush, exactly as
   Bob's mandatory Voice Density Check predicts (*"the lower voice chatters over
   the subject"* — `workflow/bob.md`).

2. **The schedule permits it.** `function_preferences._legal_states`
   ([`src/planner/function_preferences.py:328`](src/planner/function_preferences.py))
   admits any per-phrase assignment with *exactly one lead* and a *foundation in
   the lowest slot*. `[lead, follower, walking]` passes — nothing forbids two
   thematic voices, and nothing forces the follower coarser.

3. **The lead has no motivic shape.** `figure_select.figure_targets_for_voice`
   ([`src/episode/figure_select.py:221`](src/episode/figure_select.py)) chooses a
   figure by *interval span + density + smoothness* only — **independent of the
   subject head** (`#0070`). The development is not *about* the subject; it is
   generic 16th-fill.

4. **The direction signal is computed but dead.** `DramaturgicArc.climax_bar` and
   `register_apex_upper/lower` (`src/common/domain.py:577`) are computed in
   `plan_arc` and **never read by the episode line**; the solver's contour goal is
   the hardcoded `contour_apex=4, contour_apex_pos=0.65`
   (`solver_pair.py:130–131`, `solver_path.py:782–783`). Lines mill instead of
   arching toward a goal.

5. **Three of the seven paths do not exist.** `countermelody`, `free`, `pedal`
   are absent from `FUNCTIONS` (`constants.py:631`); `pedal` is faked as a
   static-harmony low `filler`. The taxonomy's seven primary paths are realised as
   four.

**The enabling fact (why this is additive, not a rewrite).**
`solve_episode_joint` (`solver_pair.py:930`) *already* consumes K per-voice
`VoiceContribution`s, walks each voice's **own** `grid_positions` on the merged
timeline (`:1040`), sources each melodic cost from `contribs[i].cost(...)`
(`:1293`), and owns the cross-voice vetoes (parallels HC3/HC6, spacing, dissonance,
crossing) **function-agnostically** (`:1198–1368`). `_make_walking`/`_make_filler`
*already* prove the heterogeneous-computed-grid pattern (`_foundation_grid`/
`_foundation_onsets`, `:521`/`:594`). So the seven-path build is: **three new
realisers + a coarser follower grid + a figure-from-head lead + arc-driven
contour + tightened legality + the single-path mandate.** No new solver.

---

## 2. The model — the seven primary generative paths as distinct realisers

Each function is a **distinct generative path**: its own attack grid computed from
the budget (D005), its own cost shape, its own register. The differentiation lives
**primarily in the grid** (the rhythm axis is where walking walks and a
countersubject answers in 8ths against 16ths — FD-10) and secondarily in
figure/contour/cost.

| # | function | M/H/S | grid rule (D005, computed) | cost oracle | figure | contour goal | register |
|---|---|---|---|---|---|---|---|
| 1 | **lead** | M | `figured` — the densest diminution grid (own `rhythm_grid`); figure spun from the **subject head** | `ThematicCost` + head figure | from kopfmotiv (§6) | arc apex (§5) | foreground |
| 2 | **follower** (countersubject) | M | `complementary` — a **coarser** counter-rhythm (≈ the beat unit, ≈ 8ths vs the lead's 16ths), **phase-offset into the lead's rhythmic gaps** (Marpurg: the CS fills the subject's gaps) | `ThematicCost` echoing `lead_material` | inverted/allusive to the lead head | contrary to the lead | against the lead |
| 3 | **countermelody** | M | `beat` — an independent slower line (≈ quarters) | `ThematicCost`, **no figure** | none | own gentle arc | inner/upper |
| 4 | **free** | M | `beat_plus` — a light one-time line (quarters with occasional 8ths) | `ThematicCost`, **no figure** | none | generic | inner |
| 5 | **walking** | H | `beat` — steady chord-tone floor (quarters) | `WalkingCost` (exists) | n/a | low | bottom |
| 6 | **filler** | H | `harmonic_change` — re-articulate on chord change, sustain between (exists) | `FillerCost` (exists) | n/a | inner gap | inner |
| 7 | **pedal** | **S** | `span` — a single sustained / reiterated anchor pitch over a harmonic span | `PedalCost` (pin to anchor) | n/a | low/fixed | bass/any |

**Why the grids alone break the mush.** With these grids, a 3-voice phrase
`[lead, follower, walking]` is *lead in 16ths, countersubject in offset 8ths,
walking bass in quarters* — exactly one figuring voice, three distinct rhythmic
identities, Bob's density check satisfied by construction (follower note-count <
lead note-count, in its own gaps). No thinning; the coarseness is *born*, per
D005.

**The M-functions share one cost spine.** lead / follower / countermelody / free
all reuse `ThematicCost` (which delegates to `_voice_melodic_cost`, A007); they
**diverge in grid, figure target, contour, and `lead_material`**, not in the
melodic arithmetic (FD-9: they unify at the contributor altitude). The H/S
functions (walking / filler / pedal) carry profile costs from
`data/texture/functions.yaml` (A003).

---

## 3. Roles 8–13 — disposition (no role ignored, no deferral)

Per D014 (no "Known Limitation" sections): every role is **resolved** here —
realised, modelled as a variant, or **excluded by a binding scope rationale with a
roadmap pointer**. None is left silent.

- **8 — Answer (*comes*).** *Resolved, no new function.* The roles doc is explicit:
  within an episode the answer "is a `lead` whose pitch material is the transposed
  subject." So role 8 is the **lead realiser fed the subject head transposed to the
  local key** (§6 makes the lead's motivic source the head in the *current* frame
  key, which is exactly the answer when the episode has modulated). In the
  *exposition* the answer is a prior entry — **frozen context (OD-1 `FrozenNeighbour`),
  not a function** (`contrapuntal_function_model.md` §2; `entry_renderer`/`exordium`
  own it). No `_make_answer`; the lead realiser's head source covers it. Document
  this in the lead docstring so the equivalence is not silently assumed.

- **9 — Repeated chords (*oom-pah*).** *Resolved as a `filler` grid-variant.* A
  profile-variant distinguished only by re-articulating *rhythmically* (grid rule
  `beat`, re-struck) instead of sustaining (grid rule `harmonic_change`). Modelled
  as a `filler` sub-profile selected by a `grid:` key in `functions.yaml`, **not** a
  new `FUNCTIONS` entry (the taxonomy classifies it a profile-variant of `filler`).

- **10 — Alberti / broken-chord.** *Resolved as a `filler`/`free` grid-variant.*
  Continuous arpeggiation of the chord: grid rule `arpeggio` (continuous
  subdivision), pitch cost cycling chord tones (the canonical HS layer). A
  sub-profile, not a new `FUNCTIONS` entry. **Out of the sinfonia's default
  schedule** (it is a galant keyboard idiom, not a recorder-consort line); built so
  the seam admits it, exercised by a fixture, but not assigned by the consort
  preference rules.

- **11 — Ornamental / colouristic figuration.** *Resolved by the engraving
  boundary.* The split is already law: *composed* connective figuration (turns,
  runs, links that the score fixes) **is the lead's figured surface** — the
  `figure_select` tiling already places it, and §6 makes it head-derived;
  *performed* ornaments (trills, mordents, appoggiaturas) live **past the engraving
  boundary in the humanisation pass** (S001; `composition_rule_synthesis.md` §6, the
  A005-sanctioned RNG). No new function; the composed half is the lead, the
  performed half is humanisation.

- **12 — Rhythmic support.** *Excluded by scope, with rationale and roadmap
  pointer (not a deferral).* Pure rhythmic articulation needs an **unpitched body**;
  the sinfonia consort is **one pitch per monophonic recorder** — there is no voice
  that can carry rhythm without pitch. This is a permanent boundary of the pitched
  consort, **not** an unbuilt feature: it belongs to a future **percussion /
  continuo-strum idiom on the Idiom axis** (`v1_7_plan.md` GENRE = Form × Texture ×
  Forces × **Idiom**), which is the binding home for it. Stated as a scope exclusion
  with its owning axis, per D014.

- **13 — Doubling (reinforcement).** *Modelled as a modifier, not a function.*
  Doubling is a **density attribute (> 1 voice) on roles 1–10**, not a `FUNCTIONS`
  entry (taxonomy §13). For the **monophonic** sinfonia each voice is one pitch, so
  doubling is **inapplicable by Forces** (a recorder cannot double itself). Recorded
  as the modifier it is; not added to `FUNCTIONS`; revisited only if a polyphonic
  body (organ/harpsichord) enters a consort (a Forces-axis change, out of scope
  here).

**Net new `FUNCTIONS` entries: three** — `countermelody`, `free`, `pedal`. Roles
8/11 fold into `lead`; 9/10 are `filler`/`free` grid-variants; 12/13 are scope/
modifier with binding rationales.

---

## 4. The no-fallback mandate (operator, 2026-06-28; `[[fallback-is-a-sin]]`)

> *"Fallbacks and post-generation fixes of any sort are forbidden. If a solution
> cannot be found, bail gracefully."* — and the func-gated joint solve must be the
> **single** 3-voice consort path (verify `path=joint3`).

This is load-bearing and reverses two surviving paths in the consort renderer.

**M1 — joint-3 is the single consort path.** Today `_render_repetition` runs a
cascade: joint-3 → on infeasible, **pair + reactive layer** (`_layer_middle_voice`,
`render_middle.py:249`) → on infeasible, **organum** (`_organum_follower`,
`hard_constraints=False`). The reactive layer is approach B (the lifeless
afterthought OD-1 retired) and the organum is a *degrading* solve that suppresses
the hard vetoes. **Both are deleted on the consort path.** When a piece is a
consort (`is_consort`, `driver.py:833`), the only path is `_solve_three_voice_joint`
(approach A). The 2-voice keyboard corpus keeps its existing pair path untouched
(it never had a function schedule; byte-identical).

**M2 — every direction/motivic/tessitura lever is a SOFT cost.** Contour goals
(§5), figure targets (§6), the tessitura pull (F5), the follower echo — all are
*soft* terms in `_voice_melodic_cost`/the profile costs. A soft term **can never
cause UNSAT**; it only re-ranks feasible candidates. So the new expressivity cannot
make a piece unsolvable.

**M3 — the only hard constraints stay the counterpoint vetoes + structural pins.**
The hard set is unchanged: parallel-perfect, similar-leap-into-perfect, spacing
ceiling, pre-cadential strong-beat dissonance (D012-scoped), the capability compass
bound (α), and pinned structural knots. Feasibility is therefore a property of the
*skeleton + compass*, which the planner owns and α made authoritative — so UNSAT is
a **planner defect to fix at source** (`#0054` re-pitch a conflicting pin, `#0111`
re-seat a too-tight register), never papered with a degraded render.

**M4 — bail gracefully on true UNSAT.** If the single joint solve returns `None`
(a pinned-knot conflict the soft-knot search could not clear), the renderer does
**not** substitute a degraded line. It surfaces a **loud, diagnostic infeasibility**
— an L021-style brief warning naming the section, the phrase, the function row, and
the conflicting pins, then aborts *that piece's* composition cleanly (D015:
aborting is permitted on an *unrecoverable* state; a rep with no legal vertical is
unrecoverable without a fallback, and a fallback is forbidden). This is the
"graceful bail": a clean failure with provenance, not garbage notes. The acceptance
(§9) is that the sinfonia is feasible-by-construction on the audition seeds, so the
bail never fires in practice.

**On the soft-knot window escalation (kept, and why it is not a fallback).**
`_solve_with_window_escalation` (`render_solve.py`) widens the middle voice's
**soft** knot window (2→4→7) before declaring UNSAT. The knot is soft *by design*
(`#0054`); widening is **search within the one solve**, and every window produces a
**hard-constraint-clean** result — it never degrades the output, it finds a cleaner
one. It stays. The forbidden thing is a *different, degrading* generation path
(organum) or a *post-hoc fix*; window-widening is neither.

**M5 — cross-rep parallels closed at source (the `range`/`parallel` zero).** The
F4b build note flags a residue: a `walking`/`filler` foundation final can form a
parallel into the **next** rep's pinned opening, which the in-rep joint veto cannot
see. A faultless sinfonia needs `parallel_perfect == 0`, so this is **fixed at
source**: generalise the pair's `PairBoundary` cross-rep veto (`solver_pair.py:162`,
`:705–719`) to a **`JointBoundary`** over K voices, threaded into
`solve_episode_joint`'s termination so the chosen final vertical may not parallel
into the next rep's opening for **any** voice. The boundary is built from the next
rep's transposed-skeleton opening (already known at plan time). This is prevention
(D010), not a downstream fix.

---

## 5. Direction — arc-driven phrase goals (wire the dead signal)

`#0113` requirement 1 (*figuration goes somewhere*). The arc already computes the
goal; it is unwired.

- **New planner helper** `arc_planner.phrase_contour_goal(*, arc, phrase_start_bar,
  phrase_bars) -> tuple[int, float]` returning `(contour_apex, contour_apex_pos)`:
  - `contour_apex_pos` = the **normalised bar offset of peak tension within the
    phrase** (where `arc.tension_curve` is highest over `[phrase_start_bar,
    phrase_start_bar + phrase_bars)`), clamped to `[0,1]`. If the global
    `climax_bar` lands inside the phrase, that is the apex position.
  - `contour_apex` = a registral height **scaled by peak tension** (e.g.
    `round(BASE_APEX * tension_peak)`), so high-tension phrases arch higher and a
    relaxed phrase flattens. `BASE_APEX` is a module-private first-guess, ear-tuned
    in §9. Mind the index conventions: `climax_bar` is 1-based, `tension_curve`
    0-indexed, phrase bars 1-based (the off-by-one trap the arc digest flagged).
- **Thread it per phrase into the realisers.** The consort schedule is already
  drawn over the exact phrase grid (`build_function_schedule` /
  `driver._phrase_bounds`, `driver.py:332`). Compute the goal per phrase there and
  carry it on the `RealiseRequest` (a new optional `contour_goal: tuple[int,float] |
  None`); the realiser passes it to `_compute_contour_targets` in place of the
  hardcoded `4/0.65`. **Per function:** the `lead` follows the arc apex closely;
  the `follower` takes the *contrary* apex (mirror) for contour independence;
  `countermelody`/`free` take a gentler fraction; `walking`/`filler`/`pedal` ignore
  it (flat — their register is set by tessitura, not contour). Dispatch the
  per-function contour fraction through the realiser, not an if-chain.
- **Soft only (M2).** Contour is a soft cost (`contour_cost`, `solver_costs.py`);
  threading the arc cannot cause UNSAT and cannot break keyboard byte-identity
  (keyboard never builds a function schedule → never sets `contour_goal` → the
  `4/0.65` default stands).

---

## 6. Motivic shape — the lead figures the subject head (close `#0070` for the consort)

`#0113` requirement 2 (*figures relate to the subject head, not generic fill*).

- **The head.** `GeneratedSubjectPair.subject_degrees` / `subject_pitch_levels`
  (`domain.py:640`) carry the subject; its **head** is the opening motif (the first
  `HEAD_LEN` degrees), the same gesture the kopfmotiv search instantiated
  (`KopfmotivCandidate.gesture`, `km_types.py:37`). Expose a
  `GeneratedSubjectPair.head_degrees` view (first `HEAD_LEN` relative degrees) so the
  realiser reads one source (A007).
- **Bias the lead's figure to the head.** `figure_select.figure_targets_for_voice`
  ranks candidates by `(planes, not-smooth, density-distance, duration-mismatch)`
  (`figure_select.py:410`). Add a **leading tier key**: prefer a figure whose
  **contour signs / interval shape match the subject head** (a `head_signs` argument
  threaded from the lead's request), so the head's shape recurs in the figuration —
  the development becomes *about* the subject. This is a *ranking* change (still a
  weighted draw, deterministic, A005); it never removes a candidate, so it cannot
  cause UNSAT (M2). For the **answer** case (role 8), the head is read in the
  **current frame key**, so a modulated episode figures the transposed head — the
  `lead`-is-answer equivalence of §3.
- **Scope.** Apply the head coupling on the **consort lead path only** (gated on the
  function schedule). The keyboard figure selection is unchanged → byte-identical.
  `#0070` is `wontfix` for the duet (the ear re-aimed it to texture); β2 closes it
  for the consort, where the medium can finally carry it.

---

## 7. Detailed design — files, symbols, and the build order

Each step ends green (`runtests.cmd`), `validate.py`-clean, and is one commit.
Every validator ships a fixture it must reject (a validator that never fails proves
nothing). Findings take the next free id (scan `workflow/findings/` + archive).

**The byte-identity rail (non-negotiable through every step).** The keyboard corpus
(2-voice + chordal) must hash identically until §9 intentionally changes *consort*
output. Two guards run at every step: the engraved-`.note` guard
(`tests/byte_identity_guard_test.py`, `-k "not sinfonia"` fast subset) and the
CP-SAT model-snapshot (`SERENDA_MODEL_SNAPSHOT=1 pytest -k snapshot`). The rail
holds because **every consort lever is gated on a function schedule the keyboard
never wires into the solve** (`build_function_schedule` returns the *inert default*
for `is_consort == False`, and the driver leaves `function_plan = None` for a
keyboard, so the joint solve is never entered) and **every new term is inert at its
zero** (a `None` grid goal, a `None` figure head, a `None` boundary).

### G1 — vocabulary + data (the declarative spine, A003)

- `common/constants.py`: add `COUNTERMELODY_FUNCTION = "countermelody"`,
  `FREE_FUNCTION = "free"`, `PEDAL_FUNCTION = "pedal"`; extend
  `FUNCTIONS` to the seven; **add `pedal` to `FOUNDATION_FUNCTIONS`** (a low pedal
  *is* a bass floor, so it satisfies the `#0081/#0079` guard). `HEAD_LEN` (the head
  length for §6) is module-private to `subject_generator` (single-module reach).
- `data/texture/functions.yaml`: add the three functions, each with `realiser`,
  `thematic`, a **`grid:` rule** (`figured | complementary | beat | beat_plus |
  harmonic_change | span | arpeggio`), and a `cost:` profile where the function
  carries one (pedal: an `anchor_pull`; the M-functions reuse the thematic SSOT, no
  `cost:` block). Add the `repeated_chords` and `alberti` **sub-profiles** under
  `filler`/`free` (a `variants:` map, each a `{grid, cost}`). Keep each file ≤ 50
  lines (M007) — split `functions.yaml` into `data/texture/functions/` (one file
  per function group) if it grows past the limit.
- The loaders already assert data ↔ `FUNCTIONS` agreement
  (`load_function_profiles`, `function_schedule.py:104`; `load_function_cost_profiles`,
  `function_realisers.py:393`). They now cover seven; a missing profile or grid rule
  is rejected at load (the falsifiable gate).
- *Fixture it must reject:* a `functions.yaml` with a function in `FUNCTIONS` but no
  profile (drift) and one with an unknown `grid:` rule.

### G2 — the per-function grid-rule registry (D005, the heart)

Generalise the foundation-grid mechanism to **all** functions.

- In `function_realisers.py`, replace the two-kind `_foundation_onsets`
  (`:594`, `WALKING`/`FILLER` only) with a **grid-rule registry**
  `GRID_RULES: dict[str, Callable[[_GridContext], set[Fraction]]]` (A001/A003,
  mirroring `REALISERS`). Each rule computes the function's attack onsets over
  `[first, last)` from the **budget** — the metre beat unit, the harmonic-change
  starts (`request.harmonic_grid.slots`), and (for the thematic supports) the
  **lead's grid** read from `request.lead_material`:
  - `figured` → the lead's own `rhythm_grid` (densest); unchanged for `lead`.
  - `complementary` → the metre beat unit (or `lead_rate/2`), **phase-offset by
    half a beat** so attacks land in the lead's *gaps* (Marpurg's complementary
    rhythm); read the lead grid from `lead_material` to place the offset.
  - `beat` → `first + n*beat` (the existing walking pulse).
  - `beat_plus` → `beat` with a light subdivision on non-cadential cells.
  - `harmonic_change` → chord-change starts (the existing filler rule).
  - `span` → `{first}` only (one held note; the renderer sustains to `last`), or the
    harmonic-span starts when the pedal is reiterated.
  - `arpeggio` → continuous subdivision (role 10).
- The **knot/boundary union and the coverage assert** (`_foundation_grid:557–566`)
  are kept verbatim for every computed grid — no structural knot may be dropped (a
  dropped knot is a hard error, not a silent free pitch; D015). Chord/leading-tone
  context is read at the computed onsets via `chord_context_at_onsets` /
  `leading_tone_context_at_onsets` (`harmonic_planner`), as walking/filler already
  do (never re-sampled from the voice's own arrays — the stale-chord trap).
- `lead`/`follower`/`countermelody`/`free` no longer force `_homogeneous_context`;
  the thematic builder takes a **grid rule** like the foundations. The follower's
  figure/contour arrays are rebuilt against its *own* coarser grid (they are no
  longer index-aligned to `rhythm_grid` — drop the `:692` "must equal rhythm_grid"
  assert for non-lead thematic voices; keep it for `lead`).
- *Fixture it must reject:* a `complementary` grid whose onsets coincide with the
  lead's attacks (must be in the gaps); a computed grid that drops a knot onset.

### G3 — the cost oracles (the secondary differentiation)

- **`PedalCost`** (new, in `function_realisers.py`): pins to a single **anchor pl**
  (the pedal degree — tonic or dominant per the harmonic frame); cost =
  `anchor_pull * |curr_pl - anchor|`, so the pedal holds its pitch. Static (S).
  Profile `anchor_pull` from `functions.yaml`.
- **`follower` echo (FD-5 finally consumed).** `_make_follower` already *requires*
  `lead_material` but does not use it (`:646`). Make the follower cost a
  `ThematicCost` whose **figure target is the lead's recent motif transposed/inverted**
  — read `lead_material.figure_targets` (or the lead head) and set the follower's
  `figure_targets` to an **invertible allusion** (contrary-motion contour of the
  head), so the CS *answers* the lead instead of inertly deferring. Invertibility
  (works above or below) is what licenses the hand-off (roles doc §IV); the existing
  `#0095` anti-planing channel already prevents the CS planing the lead — reuse it.
- **`countermelody` / `free`** reuse `ThematicCost` with `figure_targets=None`
  (smooth independent line, no figuration) and their own contour fraction (§5);
  they differ from each other only in grid (`beat` vs `beat_plus`) and in being
  reused vs one-time (the schedule never repeats a `free` assignment across an
  episode; `countermelody` may recur).
- *Fixture it must reject:* a `PedalCost` that does not minimise at the anchor; a
  follower whose `figure_targets` ignore `lead_material` (the echo must be present).

### G4 — the realisers + registry (executor)

- Add `_make_countermelody`, `_make_free`, `_make_pedal` to
  `function_realisers.py`; register them in `REALISERS` (`:778`). Each is a pure
  function of its `RealiseRequest` (A005), building its grid via the G2 rule and its
  cost via G3. `realise()` (`:786`) already asserts the registry covers `FUNCTIONS` —
  it now covers seven.
- Upgrade `_make_lead` (figure-from-head, §6) and `_make_follower` (coarser grid +
  echo). Keep `_make_walking`/`_make_filler` as-is (their grids/costs are correct).
- *Fixture it must reject:* a `FUNCTIONS` member with no realiser (registry/vocabulary
  drift — the `realise()` assert).

### G5 — the schedule legality + preference rules (planner)

- **Tighten `_legal_states`** (`function_preferences.py:328`) to enforce **C2
  (distinct supports)**: exactly one `lead`; a foundation (`walking`/`filler`/`pedal`)
  in the lowest slot; **the non-lead voices hold *distinct* functions** (no two the
  same in a phrase). This guarantees P1's "each takes a distinct supporting role"
  and, with G2's grids, **exactly one dense figure** per phrase (C1). The lead
  rotation (C3) is already in the DP (the `led_prev` anti-camp rule + the
  staggered-handoff filter).
- Add preference rules for the new functions in
  `data/texture/function_preferences.yaml` (A003): e.g. `countermelody` preferred for
  an inner voice under moderate harmonic motion; `pedal` strongly preferred in the
  lowest slot when `harmony_static` (a dominant-pedal phrase); `free` as the
  light-inner default at low tension. Keep the existing life-leaning rules
  (anti-camp, adjacency, tension). Weights are first-guess, ear-tuned in §9.
- `validate_function_schedule` (`function_schedule.py:149`) gains the distinct-support
  check as a falsifiable gate (returns a violation message; empty = legal).
- Add the three new functions to the `_TESSITURA_DERIVERS` registry
  (`function_schedule.py:292`): `countermelody`/`free` → near the lead but in their
  own band; `pedal` → low fixed (reuse `_walking_target`). A function in `FUNCTIONS`
  without a deriver is a hard error at derive time (the existing assert, `:351`).
- *Fixtures it must reject:* a schedule with two `follower`s in one phrase (distinct-
  support breach); a static-harmony phrase that walks instead of pedals scoring worse
  than the pedal table; a schedule missing a tessitura deriver for a new function.

### G6 — arc-driven contour (§5)

- `arc_planner.phrase_contour_goal` (new, soft); thread `contour_goal` onto
  `RealiseRequest`; per-function contour fraction via a small deriver registry
  (lead-apex / follower-contrary / support-gentle / foundation-flat).
- *Fixture it must reject:* a high-tension phrase whose lead apex is **not** higher
  than a low-tension phrase's (the arc coupling must be live, not inert).

### G7 — motivic shape (§6)

- `GeneratedSubjectPair.head_degrees`; thread `head_signs` into
  `figure_targets_for_voice`; the new leading tier key; consort-gated.
- *Fixture it must reject:* a consort lead whose chosen figures show **no** head-shape
  correlation when a head-matching figure of the right span exists (the coupling must
  bite).

### G8 — the single consort path + cross-rep boundary (§4)

- Delete the consort-path reactive-layer (`_layer_middle_voice` call site) and
  organum (`_organum_follower` / `hard_constraints=False` call site) **for the
  consort branch** in `render_repetition.py` / `render_free_tail.py`. Keyboard pair
  path untouched.
- Generalise `PairBoundary` → `JointBoundary` (K voices) and thread it into
  `solve_episode_joint`'s `_pick`/termination (M5).
- Turn the **free tail into a real `free`/`countermelody` function**: when the tail's
  phrase row schedules `free`, the tail's interior voice is the `free` realiser (its
  own grid/cost), not the reactive directed-pair layer (the
  episode-orchestration digest's extension point).
- On `solve_episode_joint == None`: the loud diagnostic bail (M4), no degraded line.
- *Fixture it must reject:* a consort fixture that *would* have fallen to organum now
  surfaces the bail (assert the diagnostic, assert **no** degraded notes); a cross-rep
  foundation parallel that the `JointBoundary` must now veto (assert
  `parallel_perfect == 0` across the seam).

### G9 — integration, audition, tuning

- Wire schedule → tessitura → contour goal → head figure → seven realisers →
  merged joint solve, end-to-end for the sinfonia consort. Run the pipeline (read the
  generated `.note` / `.mid` / `.trace` — the `.trace` "Phase F" per-voice note
  counts + figure selections are how you *measure* density and lead before/after).
- **Bob → Chaz checkpoint** (perceptual first — Bob's density check on the Am
  development bars 14–18 — then architectural; never mixed vocabularies).
- **Ear-tune** the preference weights, `lead_tenure_target`, `BASE_APEX`, the grid
  beat fractions, the pedal `anchor_pull` (FD-11; this is the only place defaults
  move, only after audition).
- Revive **`#0108`** (render-only): the mix foreground tracks the active (lead)
  voice now that a clear lead exists. Engraving stays byte-identical → lands normally,
  no ear-gate on the notes.

### Dependency graph

```
G1 ─> G2 ─> G3 ─> G4 ──┐
                       ├─> G9
G5 ───────────────────-┤
G6 ────────────────────┤
G7 ────────────────────┤
G8 ────────────────────┘   (G5/G6/G7/G8 each build off G4's realiser family;
                            all converge at the G9 turn-on + audition)
```

---

## 8. Acceptance (the faultless sinfonia)

- **The seven paths exist as distinct realisers.** `REALISERS` covers
  `{lead, follower, countermelody, free, walking, filler, pedal}`, each with its own
  computed grid (D005) and cost. A test asserts the registry == `FUNCTIONS` and that
  each function's realised grid is **distinguishable** (the follower's note count <
  the lead's in every shared phrase; the pedal holds; the walking walks).
- **One figure at a time.** On the sinfonia (seed 42), the `.trace` shows exactly one
  voice in dense figuration per phrase; Bob's mandatory Voice Density Check passes
  (no voice chatters over the subject). The Am development (bars 14–18) reads as
  **conversation with direction**, not three noodlers.
- **Faultless.** The checker reports **zero** `PIECE_ERROR_KINDS`
  (`parallel_perfect, range, section_boundary, unwarranted_chromatic,
  coincident_attack`) and zero cadence-window `unprepared_dissonance` on the audition
  seeds **42, 13, 3331** — including the cross-rep seam (M5) and the foundation floor.
  Proven with the checker *disabled* the output is still 100% in-capability (α's D010
  prevention).
- **Single path, no fallback.** Every consort rep solves via `path=joint3`; the
  reactive-layer and organum paths are gone; on the audition seeds the bail never
  fires (feasible by construction). A grep proves the degrading fallbacks are deleted
  from the consort branch.
- **Keyboard byte-identical.** The 2-voice and chordal keyboard corpus hashes
  identically (both guards green) — every β2 lever is consort-gated.
- **Operator audition.** Render `.mid` to `D:/Downloads`; **do not** merge or
  regenerate the sinfonia goldens until the operator approves by ear (he judges by
  ear only). Bob's written perceptual assessment precedes the audition.

---

## 9. What this build requires that it does not yet settle

Mirrors the design doc's §6 — each item has a **binding resolution path**, not a
deferral (D014):

- **Preference weights, `lead_tenure_target`, `BASE_APEX`, grid beat fractions, the
  pedal `anchor_pull`** are first-guess magnitudes. *Resolution:* ear-tuned in G9 in
  the lab, the only place defaults move, after audition. The architecture (seven
  distinct paths, soft levers, single path) is fixed; the numbers are not.
- **The follower's echo dialect** (how literally the CS imitates the lead head —
  strict inversion vs motivic allusion). *Resolution:* the contract guarantees
  `lead_material` is consumed (G3); the exact dialect is an ear question tuned in G9
  against Bob's countersubject criteria (the CS must contrast the subject's rhythm,
  fill its gaps, move contrary — `bob.md` density check + Marpurg).
- **Beam adequacy under seven heterogeneous grids.** More distinct grids change the
  merged-column fan-out. *Resolution:* re-run `tools/tractability_spike.py` /
  `joint_tractability.py` on real sinfonia episodes in G9 and let the ear set
  `beam_width` (the prior: K=2 sings at ~9% coverage). Treat any blow-up as a
  beam-width question, not a redesign.
- **Alberti / repeated-chords (roles 9/10)** are built as `filler`/`free` variants
  and seam-tested but **not** assigned by the consort preference rules (they are a
  galant keyboard idiom). *Resolution:* their owning home is the **Idiom axis**
  (`v1_7_plan.md`); they enter a schedule only when a keyboard chordal/galant genre
  is built, a named roadmap step, not this cycle.

---

## 10. Process / git

- Fresh **external** worktree: `wt.cmd <topic>` (branch `s/<topic>` off `master`),
  at `serenda-wt\<topic>`. Front-load the adversarial design pass on the grid-rule
  registry (G2) and the single-path deletion (G8) before coding.
- File the cross-rep `JointBoundary` and the single-path mandate as findings if a
  concrete repro exists; otherwise they ride under `#0113`.
- `validate.py` + full `runtests.cmd` before every commit; both byte-identity guards
  at every step until G9 intentionally changes consort output; doc drift fixed in the
  same commit (update `contrapuntal_function_model.md` §3.1/FD-5 and `functions.yaml`
  comments from "four functions / pedal-free deferred" to the seven).
- Ear-gate every consort-changing step (Bob "same or better"); render `.mid` to
  `D:/Downloads`; **await the operator's final audition** before the atomic ff to
  `master` + the `maurice` ff + worktree prune (CLAUDE.md GIT close-out). Do **not**
  merge or regenerate sinfonia goldens first. Flip `#0113` to `implemented` with a
  `## Resolution` in the fix commit.

## 11. Ground-truth repro

```
python tools/compose_cli.py briefs/sinfonia_probe.yaml --out <scratch> --mechanical \
       --ensemble baroque_recorder_consort
```
sinfonia C, seed 42 (audition also 13, 3331). `.note` CSV =
`offset,midi,duration,track,bar,beat,pitch` (track = voice); `.trace` "Phase F"
reports per-section per-voice note counts + figure selections — read it to measure
density and the lead before/after. The default `bfo_wind_trio` never breaches range,
so audition on the **recorder consort** where the seven paths actually carry.

## 12. Key files

`src/episode/function_realisers.py` (the seven realisers + grid-rule registry +
cost oracles), `src/episode/solver_pair.py` (`solve_episode_joint`, `JointBoundary`),
`src/episode/solver_types.py` (`_compute_contour_targets`, `PairVoiceInput`),
`src/episode/figure_select.py` (head coupling), `src/episode/render_middle.py`
(`_solve_three_voice_joint`, `_joint_functions_and_tessitura`),
`src/episode/render_repetition.py` + `render_free_tail.py` (delete the consort
fallbacks; free-tail → `free` function), `src/planner/function_preferences.py`
(`_legal_states`, the rules), `src/planner/function_schedule.py`
(`validate_function_schedule`, `derive_tessitura_targets`), `src/planner/arc_planner.py`
(`phrase_contour_goal`), `src/common/constants.py` (`FUNCTIONS`,
`FOUNDATION_FUNCTIONS`), `src/common/domain.py` (`head_degrees`),
`data/texture/functions.yaml` + `function_preferences.yaml`, `src/checker/piece_checker.py`
(the error backstop).

## Do NOT touch

- The `forces is None` / keyboard byte-identity discipline (every β2 lever is
  consort-gated; the keyboard never builds a function schedule).
- α's capability-first register authority (`#0111`) — the realisers enumerate
  in-compass by construction; do not reintroduce any register-correction.
- The humanisation RNG boundary (role 11's performed ornaments live there, the one
  sanctioned RNG).
- The episode *transposition* itself (the Baroque sequence gesture; sound).
- The 2-voice pair path (`solve_episode_pair`) and the chordal keyboard path — β2 is
  consort-only.
