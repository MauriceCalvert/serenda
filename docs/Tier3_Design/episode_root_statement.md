# Episode root-statement by construction — the two-voice sub-bar leak

> **RETIRED — operator ruling 2026-08-26, "perfection is not reachable."** This design closed the
> invention/episode `chord_not_stated` class, which is no longer a gating error: `chord_not_stated`
> and `unrooted_arrival` are now warnings (`PIECE_WARNING_KINDS`). The build described below was
> **not** carried out and is not pending work. Kept for the corpus analysis and the mechanism
> write-up, should the episode path ever be revisited by choice rather than to clear a gate.

**Status:** design (paper-first, corpus-first), 2026-08-26. Companion to `root_pin.md`, which
closed the root leak on the **prelude / device-schedule** path; this closes it on the
**episode / invention** path — the last live `chord_not_stated` class and the honest-ceiling
"sub-bar slots" rung of `root_pin.md` § *Build staging*. Ear-gated (a texture change on the
invention episodes); build staged.

## The live defect

The prelude path is `chord_not_stated`-clean (seeds 1–24 = 0 errors). The **invention** path is
not: seeds 1/6/7/8 carry `chord_not_stated`, almost all **root-missing on a mid-bar (beat-3)
half-bar slot**. Seed-1 repro (`invention --home-key C --seed 1`, from `master` @ `b7950f6d`):

    bar  5 beat 3: IV of C   plans C F A, but F never sounds   (root F, deg 4)
    bar 11 beat 3: V/V of C  plans D F# A, but D never sounds   (root D, deg 2)
    bar 16 beat 3: ii of G   plans C E A, but E A never sound   (root A + third E)
    bar 26 beat 3: iv of Em  plans C E A, but A never sounds     (root A)
    bar 30      : V of C     plans D G B, but G never sounds     (root G)

Every one is a half-bar slot inside a two-voice episode, and the missing tone is the **root**
(the checker's one essential tone; the third and perfect fifth are omissible — `piece_checker_
harmony`).

## The corpus warrant (mined, `data/mined/inventions/decorated/`)

`root_pin.md` already proved the invariant over 504 strict-2-voice movements: Bach omits the
**root 0.00%**. The *mechanism* in the two-voice episode, read from the decorated slice:

- **Division of labour** (inv 13, D minor): where one voice runs the subject as a 16th scale, the
  **other voice arpeggiates the half-bar chord in the slower value (8ths), sounding root-third-
  fifth**, and the two roles trade hand-to-hand. Every half-bar root is stated by the arpeggiating
  (companion) voice — e.g. bar 6 `7:d` the alto sounds E-G-C♯ with the root C♯ on the beat.
- **Both voices running** (inv 1349, C minor): even where both voices run continuous 16ths, the
  **lower voice sounds the slot root at the slot's strong onset** (bar 6 `5:m`: the alto opens on
  G, the root), the running line anchored on the chord at the structural beat.

So the corpus rule for the sub-bar slot is `root_pin.md`'s moving-bass policy, confirmed for this
texture: **the lower/companion voice sounds each half-bar root at its strong onset** — by
construction, whether as an arpeggio figure or as a running line's structural anchor. A bass root
under an upper chord tone is bare-octave-safe and consonant (root against the figure's third is a
3rd/10th), so honoring it never fights the texture's consonance aesthetic.

## Carrier register frame (bar-23 register dip, root-caused + built 2026-09-02, ear-gated)

> **Note (2026-12-07):** this section is live, under new names. The frame is
> `episode.render_carrier_frame.register_frame` and its centre `interpolated_centre` (moved out of
> `render_certified_arpeggio` by M3a). Since #0518 the arrival and departure pitches are the voice's own
> PLANNED notes, stated by `driver_spans.planned_stamp_pitches`, not read back from the rendered stream.

**Symptom.** `invention --seed 1000 --subject prize_Am_10_05`, bar 23 soprano: the dominant figure
F♯5-A♯5-C♯6 was followed by the tonic figure B4-D5-F♯5 — the whole tonic figure a fifth (its top
= the dominant's bottom, so the ear hears an octave) below the line it continued; bar 24's entry
then re-entered at B4. Both halves composed 0 errors: a perceptual fault, ear-flagged.

**Root.** The carrier's pitch-level zero was `(spec.opening_octave[voice], rep-start chord root)`:
the planner's `opening_octave` is the octave it chose for the **skeleton's opening degree** (the
first skeleton note nearest the register centre, `episode_planner_octaves._assign_octaves`), an
octave NUMBER whose meaning is bound to that one degree. The arpeggio path borrowed the number and
changed the degree — each rep's root sat at *that degree's* rung of the octave-`o` tonic ladder —
so the register jumped by the interval between successive roots: in B minor at octave 4, degree 5
is F♯5 and degree 1 is B4. The same ladder put the bar-13 iii figure (E major, octave 3, G♯3)
**below the bass**, so every candidate was refused for a unison and the rep fell through to the
grid-blind joint solve; the I figures there only sounded at E4 because `_fit_octave` lifted an
E3 ladder out of the right hand's compass. "Nearest the previous root" threading (tried, reverted)
is not a fix: over a rising root chain (I-iii-V-I; i-iv-V-i) the nearest return root is the
octave above, so the walk ratchets an octave per cycle (bar 14 climbed to B7).

**Corpus.** BWV 784 (Invention 13) bars 1-2: the broken-chord figure voices i (E4-A4-C5) and V
(E4-B4-D5) **inside one band** E4-E5, the dominant's fifth E4 held as the common tone — the chord
change re-voices the figure, it never re-roots it a fifth up. BWV 779 bars 13-14: a rise to the
apex is followed by a stepwise descent, never a figure-wide drop. BWV 772 bars 3-4: a fonte moves
its band **with the sequence**, a step per unit.

**Model (built).** Two parts, the band and its centre.

*The band* (`counterpoint.arpeggiate`): pitch level 0 is the carrying voice's REGISTER FRAME for
the rep; the carrier voices every chord member within the band's reach (the seven-level band
[-3, +3] plus one step), choosing the figure's levels by the smallest leaps — from the voice's
previous close into the figure and between members — with every level beyond the band costing
its excess (`_carrier_pls`, an exact pass over the figure). So the voicing follows the register
(root position or inversion as the band dictates), the chord is still stated by construction,
and a member at the band's edge continues the line (an ascending figure keeps ascending one step
past the edge) instead of flipping an octave when the frame drifts a step (Bob's bar-8 C♯5→C♯4;
built after the operator chose to finish the direction, 2026-09-02). The support voices its whole cell (root + head contour) with the cell's midpoint
nearest the frame (`_cell_root_pl`); among octave candidates that both lie within the band's reach
it keeps the one continuous with the voice's previous close, with one step of hysteresis so a cell
at the band's edge does not flap an octave as the frame drifts a step. The former within-rep
"descending fonte" re-root is retired (a descent inside a fixed band *is* the band voicing; the
cell follows the slot roots, so a descending chain still descends).

*The centre* (`render_certified_arpeggio._register_frame`): the voice's register at the
episode's boundaries, **interpolated across the episode by the rep's position** — from its
ARRIVAL pitch (the voice's own last note before the episode) to its DEPARTURE pitch (its own first
note in the next stamp), both threaded by the driver (`driver_spans._voice_pitches_before/
_within` → `render_episode(arrival=, departure=)` → `_EpisodeContext`). A voice absent from one
seam holds the other end; absent from both, the planned register centre (`spec.register`) is the
authority. The endpoints are the voice's OWN notes, not the planned pair's common seam vertical
(`prev_seam`/`next_seam`, the D013 walk's frame, anchored on the episode's lead and follower since
the parts core's K10): at a stretto seam the bass's first note is a beat
before the first common attack and an octave below it. Endpoint-pinned, so drift-free. The centre
is held inside the voice's compass by the band's half-octave reach (`_interpolated_centre`), so
the band is playable by construction and no octave is re-decided after it: the former post-hoc
`_fit_octave` (a second register authority, Chaz 2026-09-02) is deleted; the seat's `range` gate
still judges the support cell's ends, which may overshoot the band by half the cell's span.

**Why the centre is the seams, not the plan.** The first build pinned every episode to the centre
of `spec.register` (one number per episode, sampled at the gap's first bar, predecessor-blind —
register_authority.md). It cured bar 23 but Bob refused it piece-wide: every episode then sat
E4-C♯5, the register no longer travelled, and new cliffs opened where the surrounding entries sit
high (bar 29 G5→E6 answered by E4; 32→33; 35→36). The seams carry what the plan does not: where
the voice *is* when the episode starts and where it must *be* when the next entry opens — the
operator's stated model ("continue in the register the ear expects") and the free tail's
directed-toward-the-target semantics, now for the whole episode.

**Free tail (latent defect exposed).** The tail rebuilt its frame from `spec.opening_octave` +
the last rep's final degree, assuming every rep stores the planner's octave number. The joint path
does; a band-voiced rep stores its first note's own octave, so the tail re-based the soprano an
octave low, on top of the bass, and the pair solve was infeasible (`prize_Am_29_903`, bar 5). The
tail now continues from the previous rep's **stored** opening octaves (`render_free_tail*`), the
frame the emit already reads (#0111 Stage 2.3); byte-identical for a rep that stores the planner's.

**Confirmed (seed 1000, 0 errors).** Bars 22-23 soprano: B4-D5-F♯5 (as accepted) → E5-B4-G4 →
F♯4-A♯4-C♯5 → B4-D5-F♯4 → bar 24's B4, no drop, no C♯6 excursion (+14 above the register window);
bars 13-14 travel from bar 12's B5 to bar 15's E4 (E5-G♯5-B5 … F♯4-D♯4-B3), the iii/V reps now
seating through the arpeggio path. **Ear gate:** A/B renders in `d:\downloads\serenda\bar23_ab`
(3 subjects). Every invention episode the current planner emits is static, so the interpolation's
modulating case has no compose exercising it. When the register script becomes the seat authority
(register_authority.md S13), the frame's two inputs — the arrival and departure pitches — are the
substitution point (the script's per-bar window target).

**Bob on the seam-interpolated build (2026-09-02): the bar-23 seam and most of the old
entry/episode cliffs are gone (5→6, 6→7, 12→13, 15→16, 18→19, 30→31, the low huddles at 7-8 and
31-32), but "not fit as a replacement" on a NEW class:** octave flips *inside* an episode where a
pitch class sits at the band's edge as the frame drifts a step (bar 8 beat 3 C♯5→C♯4; the mild
form is F♯5→F♯4 across bars 22-23), bass hops of the same origin (bars 17, 20), and the joint-path
reps' own roaming into a seam (bars 28-30 in that build). **The operator chose to finish the
direction (2026-09-02):** the carrier's members now take the continuity rule above (`_carrier_pls`),
so an ascending figure keeps ascending across the edge (seed 1000 bar 23: B4-D5-F♯5 continues
past the band's edge; 0 errors on three subjects). The hops that remain sit in reps that fall
through to the joint (knot/figure) solve — scalar/neighbour-note passages (bar 8 beat 3, bar 17
bass, bar 28's scale into bar 29) — a separate, pre-existing class the seams used to hide; the
band model does not govern them. Ear-gated: A/B renders in `d:\downloads\serenda\bar23_ab`.

## The current seam — why the root leaks today (root-caused 2026-08-26)

A two-voice episode rep is dispatched (`render_repetition._render_repetition`) to the **chord-
stating arpeggio path first** (`carrier_texture`, formerly `_arpeggio_mode`, is True for every 2-voice episode → `render_
certified_arpeggio._certified_arpeggio_output`), which states each slot's chord **by construction**
(the carrier voices every half-bar slot's chord inside the voice's register band — see *Carrier
register frame* below). The leak is a **two-layer fall-through**:

1. **The arpeggio path falls through** (`_certified_arpeggio_output` → `None`) whenever no candidate
   survives seat / seam-clearance / crossing / cross-rep (finding **0321**: all four `_ARPEGGIO_
   PATTERNS` open on a root-octave vertical and are dropped by `_clears_seams` as a seam parallel;
   also out-of-compass fits and cross-rep collisions). On the default invention subject this fires
   often — hence the fault cluster.
2. **The fallback is grid-blind.** Fall-through drops to `_run_transform_loop` (the figure/knots
   joint solve), where **both** voices get a decorative figure (`broken_chord_sixth`, `lower_
   neighbor`, …) and nothing states the moving chord. The only net there is `render_knots_complete.
   complete_understated_slots` — and it is an **advisory retarget, not a hard pin**, with three
   defects that let the root leak (instrumented, seed 1):

   - **(a) tries one knot.** It picks a single follower knot per missing degree (`_pick_retarget_
     knot`, strong-beat-preferred) and retargets only that one. If `_knot_safe` vetoes every pitch
     level for that knot (`_retarget_knot` → `None`), the degree is abandoned — though another
     follower knot might carry it safely. 4 of seed-1's 5 faults are this "no safe pl" veto.
   - **(b) counts knot degrees, not sounding pitches.** `leader_covers`/`follower_covers` are read
     off the knot *degrees* (pre-figure), but the checker reads the *sounding* surface. A leader
     whose figure never actually sounds its knot's pc is falsely credited as covering the root —
     seed-1 bar 11: `lead_cov=[2]` claims the leader states D, yet D never sounds, so completion
     never retargets it. (This is `root_pin.md`'s Stage-2 lesson: the prelude weave runs on the
     **realized** `fig_notes`, post-spin; episode completion runs on **knots**, pre-figure — which
     is exactly why the prelude is clean and the episode is not.)
   - **(c) advisory, not obligation.** Even where it retargets, the joint solve prices the target
     against parallels/spacing/dissonance and may decline it — the "maybe it's acceptable this time"
     reflex `root_pin.md` names.

## The design — the episode is `root_pin.md`'s thesis, one layer down

The two-voice episode must **state each half-bar root by construction**, with a **feasibility
ladder** where it genuinely cannot — never a fall-through to a non-stating path. The obligation is
the same as the prelude's; only the machinery differs (an arpeggio carrier + a knot solver, not a
spun cell + a support voice).

### Stage E1 — make the chord-stating path robust to the seam (fixes the fall-through cause)

The arpeggio path already states the chord; it falls through mostly on finding **0321**'s seam
parallel (all patterns open on a root-octave). The corpus-warranted repair is not to abandon the
statement but to **admit a root-opening the seam allows**: offer the carrier a root-*third*/*fifth*
opening vertical (still root-stating, a 3rd/10th or 5th, not a bare octave) where the root-octave
opening would parallel the prior close. `rank_seated` is grid-blind and cannot prefer a root-
stating figure, so this is a candidate-set widening on the arpeggio side, tested against the same
seam machinery — additive, byte-identical where the root-octave opening already clears.

### Stage E2 — the companion-voice pin on the fallback path (when E1 still falls through)

Where the arpeggio genuinely cannot seat and the rep drops to the figure/knots solve, the
**lower/companion voice takes the slot root as a hard obligation**, mirroring `root_pin.md`
Stage 2's low-voice pin. Concretely, replace the advisory `complete_understated_slots` with a
construction that:

- **counts coverage from the realized sounding pcs**, not knot degrees — so a figure that does not
  actually sound the root is correctly seen as *not* covering it (fixes defect **b**). This means
  the root-statement pass runs (or is validated) **after** figure realization, like the prelude
  weave, not on the pre-figure knots;
- **tries every eligible companion knot/onset**, not one, and prefers the strong sub-beat (the
  corpus's moving-bass anchor point) (fixes defect **a**);
- makes the root a **hard term** the solve may not price away (fixes defect **c**) — the root
  against the figure's third is consonant, so this re-ranks within the consonance aesthetic, it does
  not fight it.

### Stage E3 — the feasibility ladder (terminating)

Where no companion onset in the slot can carry the root in compass without a hard fault, the plan
**changes** (never emit-and-fail), in `root_pin.md`'s order: (1) reassign the root to the other
voice; (2) slow the slot (merge the half-bar back to a whole-bar chord — one root per bar the
carrier trivially states); (3) reject the rep's subject/figure at the draw (the S15(3) subject-
selection signal already exists for the exchange path). Termination is provable at one chord per
bar, exactly as `root_pin.md`.

### Stage E4 — the asserts / checker-throw

Fold into `root_pin.md` Stage 5: once E1–E3 guarantee the root on the episode path too,
`check_chord_stated` can flip to a throwing hygiene assert for **all** genres. Until then it stays
a soft fault on the episode path (flipping now crashes every faulting invention).

## What this needs from the operator (ear-gate)

E1–E3 change the invention episode texture (which voice states what, and the arpeggio's opening
vertical). Per the standing rulings the **operator's ear is the oracle** for that change; the
checker/Chaz only certify it is correct and grounded. Deliver a woven invention seed (e.g. C/1) for
audition once E1–E2 land error-clean.

## Open question (resolve on paper, then by ear)

E2 needs the root-statement pass to see the **realized** surface, but the companion figure is chosen
by the knot solver *before* realization. Two shapes: (i) a **post-realization episode weave** on the
lower voice (closest to the prelude's proven design), or (ii) a **pre-solve root-carrying knot** the
solver is forbidden to move (a hard pin, not a target). (i) is the more faithful mirror of what
works on the prelude and is the recommended default; (ii) is cheaper but re-exposes the pre-figure
blindness unless the pinned knot's figure is constrained to sound the root. Decide before building.
