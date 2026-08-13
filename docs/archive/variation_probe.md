> **ARCHIVED 2026-08-13** — The probe SUCCEEDED and shipped (chaconne ear-accepted 2026-06-23); genre chaconne runs on composition_model variation. Historical. Kept for history; not current direction.

# Variation/ground probe — the chaconne (M3)

Status: BUILT 2026-06-23; the ground + variations ACCEPTED by ear (operator,
2026-06-23: "chaconnes are all good, the ground bass is appropriate") with one
steer — "a little occasional surprise would add life" — now answered by the
ground-bass walk (§3). genre `chaconne` -> composition_model `variation`. The
third model in the ratified order (genre_pluralism.md GP-2: figuration ->
periodic -> **variation/ground** -> sectional), and per §9 the **most
engine-native** of the five.

## 1. Why this exists

genre_pluralism.md §4/§9: a ground is *exactly* what Sérenda's harmonic grid
already is — a fixed harmonic substrate the surface is written over. So the
variation/ground model is not a new kind of object; it is the grid stated as a
short closed progression and **repeated as a substrate**, while the upper voice
is **freshly composed every cycle**. The recurrence is of the substrate, not of
notes, so this is composition, not an A004 repeat (GP-4: "repeat" = identical
notes under a repeat sign; "ground" = a composed substrate; retracted the
earlier conflation).

## 2. Staging — not the two-probe split the dance needed

The periodic model was staged Probe 1 (form) then Probe 2 (gait) because its
form and its surface are *separable* — and Probe 1 proved the binary skeleton
alone reads as the prelude, so the identity had to be built on the surface
(the gait). The variation model has **no such split**: here the form and the
surface are the *same object* — the ground. A "form-only" probe (state the
ground, hold the surface constant) would be a literal repeat, which is exactly
what the model is *not*. So M3 is built in one step: the ground + its varied
surface together, which is the identity proper.

The risk the dance taught us — that a new scaffold under an unchanged surface
just sounds like the prelude again — is answered structurally here: the surface
**must** change cycle to cycle (the variations), or there is no chaconne. That
is enforced by the build (below), not left to chance.

## 3. What was built

**The ground** (`GROUND_DEGREES = (1, 4, 5, 1)`): a closed four-bar minor
progression i - iv - V - i, one root degree per bar. *Closed* (returns to the
tonic each cycle) for two reasons: the seam between cycles is a tonic, not an
open dominant; and the final cycle's V -> i becomes the piece's final PAC, with
the bar that hands off to the cadence being the subdominant (a pre-dominant) —
so the cadential approach never retrogresses (#0053).

**The spine** (`VariationModel.plan_spine`): a single-key journey (the ground is
tonic-anchored — its V is a within-key dominant, not a tonicised region) and
**exactly one** structural cadence, the final PAC (a chaconne is continuous, not
sectioned). Routed through the canonical cadence policy (#0071) like the dance's
closes.

**The sections** (`_ground_spans`): whole ground cycles tile the body from bar
1; the final cycle is the ground's leading prefix (i -> iv) that yields its
closing two bars to the cadence. Each cycle carries the ground degrees as its
through-composed progression, so `plan_harmonic_grid` lays the **same harmony
every cycle** — the recurring substrate, for free, through the existing
figuration-grid path. Default geometry 32 bars = seven full ground statements
plus the cadential lead-in.

**The surface** (`figuration/ground_renderer.py`):
- The **bass states the ground**: the chord root of each bar, one note, held the
  full bar, low register. A pure function of the ground degree + key, so it is
  **bit-identical every cycle** — the ground bass the ear latches onto.
- The **melody is the variation**: a freshly composed singable line (the gait's
  chord-tone-on-the-strong-beat walk, reused unchanged — A002/A007) whose note
  budget per bar **rises with the cycle index** from a sparse statement to a
  running eighth-note surface (`GROUND_VARIATION_DENSITY_RANGE = (2, 6)`). The
  build is COMPUTED from position (D005), genre-owned — intrinsic to the form,
  not borrowed from the affect's tension curve.

The ground is sacred (it must recur intact), so where a clash looms the
**melody yields, not the bass** — the inverse of the gait, whose bass adapts to
the melody. Two consequences, both fixed at source (D008): the bar-opening
anchor is chosen parallel-clean across each bar seam (D013), threaded across
cycle boundaries so the dominant-prep override of the final lead-in stays clean;
and the melody register is capped so its reachable top stays within the spacing
ceiling above the fixed bass (`PIECE_MAX_SPACING_SEMITONES`), since the bass
cannot rise to meet a high melody.

**The occasional bass surprise** (operator steer, 2026-06-23 — "a little
occasional surprise would add life"). The plain held-root ground is the
default; on a sparse, COMPUTED subset of later cycles (`_bass_surprise_bars` —
the first two cycles stay plain so the ear learns the ground, then every other
full cycle decorates ONE bar, rotating which root-move it walks), the bass
*walks*: it strikes a chord tone on the bar's second strong beat that leans
toward the next bar's root. The **downbeat stays the ground root**, so the
harmony and the recurrence are untouched — only the bar's second half moves.
Because the bass cannot freely adapt, the walk tone is checked against the
already-composed melody (consonant under it, parallel-clean on both sides of the
beat, D013) and **falls back to the plain held root whenever nothing is safe** —
so the surprise can never introduce a fault (prevention at source, D008, with a
clean fallback). This is a *rhythmic-architecture* variation of the bass voice
(per the "surface variety is not real variety" steer), not a contour costume.

**The invariant set** (`validate_variation_invariants`): the figuration
coverage set PLUS the ground-recurrence + continuity contract — every interior
cycle states the *whole* ground, the final cycle is no longer than the ground,
and there is exactly one cadence. Ships four falsifiable fixtures it rejects
(two cadences, a short interior cycle, an over-long final cycle, no cycles).

## 4. Acceptance — by ear only

Three files to audition (the deterministic-from-context pattern the minuet set:
one chaconne per key): `chaconne_Am`, `chaconne_Cm`, `chaconne_Em`, seed 42, the
humanised default render at the genre intensity. The questions for the ear:

1. Does the **recurring ground** read as a ground — does the ear lock onto the
   bass and hear the upper voice as variations over it?
2. Does the **build** read — do the later cycles feel more animated, carrying
   the piece toward the close?
3. Is the two-voice texture **musical**, or too thin/too static under a fixed
   one-note-per-bar bass?

If (3) says thin, the next step is a more active ground bass (a moving line
within the fixed harmony) — a Probe 2-style surface lift, not a form change.

## 5. What the goal requires that the obvious approach does not address

"Repeat a chord loop and vary the top" misses three things the build addresses:
the loop must be **closed and cadence-clean** so the final cycle's dominant
resolves into a PAC without retrogression; the variation must be **composed,
not random** (A005: the density is a deterministic function of the cycle index,
so the .note is byte-reproducible); and the fixed bass removes the gait's
adaptive-bass escape hatch, so **the melody must carry all the voice-leading
discipline** (parallels across the bar seam, spacing above the bass) itself.
