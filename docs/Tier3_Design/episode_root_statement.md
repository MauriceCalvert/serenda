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

## The current seam — why the root leaks today (root-caused 2026-08-26)

A two-voice episode rep is dispatched (`render_repetition._render_repetition`) to the **chord-
stating arpeggio path first** (`_arpeggio_mode` is True for every 2-voice episode → `render_
certified_arpeggio._certified_arpeggio_output`), which states each slot's chord **by construction**
(the carrier is re-rooted onto every half-bar slot). The leak is a **two-layer fall-through**:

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
