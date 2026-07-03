---
id: 120
slug: fortspinnung-uniform-texture-per-section
severity: medium
scope: src/figuration/fortspinnung/full_prelude.py, prelude.py, dialogue.py, heads.py
rules: [D016]
blocked_by: []
disposition: implemented
---

# Fortspinnung preludes are cookie-cutter: one texture + one rhythm for the whole piece

Operator ear-verdict on the full-length preludes (2026-07-03,
`D:/Downloads/full_prelude_*.mid`): "all equally good to the ear ... [but] all
suffer from the same fault: it's cookie-cutter, each section has the same rhythm
patterns and the exact same voice role swapping. there is no lead+drone vs
lead+support." Framed as direction, not criticism -- "the engine probably isn't
ready for all that yet."

The verdict is correct. The full-length composer applies ONE texture and ONE
rhythm uniformly across every leg of the journey, where a real prelude varies
its texture rung section by section (bach_prelude_grammar.md, axis 4 texture
rung / axis 2 harmonic rhythm / axis 6 density). Three distinct causes, at two
tiers of difficulty.

## Repro

`python tools/prelude_audition.py --mode full --home C --notes 7 --repeats 3`
(any home/notes). Every leg renders as the same carrier-swap dialogue in running
16ths; the only thing that changes section to section is the key.

## Cause 1 -- "exact same voice role swapping" (Tier 1, achievable now)

`dialogue.lead_is_high(i, chords_per_lead)` alternates the lead every
`chords_per_lead` chords, globally and periodically, with ONE `chords_per_lead`
for the whole piece (`prelude.render_prelude` passes a single value to every
`render_chord`). The swap is a metronomic period-N alternation, identical in
every section. Fix: thread a per-leg swap schedule (vary `chords_per_lead`, or a
content-driven schedule) instead of a global constant.

## Cause 2 -- "no lead+drone vs lead+support" (Tier 1, achievable now)

The composer always uses dialogue mode (`chords_per_lead` set) = lead + voice-led
answer (support) everywhere. The primitives for OTHER textures already exist and
are unused here: static mode (`chords_per_lead=None`) over a `held` bass is
lead-over-a-pedal (drone); `engines.yaml pedal_point` is a dominant-pedal engine.
Nothing MIXES textures across sections. `PlanStep` carries `intensity` but no
texture MODE, and `render_prelude` dispatches on a single global
`chords_per_lead`. Fix: give `PlanStep` a texture mode; let the executor
dispatch per step, so the opening establishes over a drone, the tour trades in
dialogue, the dominant drives, etc.

## Cause 3 -- "same rhythm patterns [each section]" (Tier 2, the real engine gap)

Every figure is a single all-running-16th head (`heads.load_running_triadic_heads`
filters to running 16ths; `head_space.enumerate_heads` emits all-16th). Each
chord is tiled by the SAME rhythm (`head.rhythm`), with no augmentation,
diminution, or non-16th material -- so no rhythmic contrast between sections is
possible. This is the deferred figure-model build: the magnitude-respecting /
rhythm-bearing figure (prelude_planner_design.md section 10 "the next build";
bach_prelude_grammar.md Move 3, the metric-slot figuration grammar). This is what
the operator means by "the engine isn't ready."

## Resolution path

- **Tier 1 (Causes 1-2)**: per-section texture. `PlanStep` gains a texture
  descriptor; `compose_full_prelude` assigns a texture per leg (drone / dialogue
  with a varied swap cadence / broken-bass drive); `render_prelude` dispatches
  per step and handles state at texture boundaries. Ear-gated. Moderate.
- **Tier 2 (Cause 3)**: the rhythm-bearing figure model -- a larger build, on
  the roadmap already. Blocks true "each section a different rhythm."

Tier 1 alone lifts the texture-rung monotony (drone vs support is audible);
rhythmic variety waits for Tier 2. Do not claim the fault closed until both land.

## Tier-1 progress (2026-07-03, branch s/texture -- ear-gate pending)

Causes 1-2 BUILT to the operator-approved map (proposal approved verbatim):
`textures.LegTexture` per journey leg + the lock; `PlanStep` carries
`lead_high` (who leads each chord -- the swap schedule is compiled LEG-LOCAL,
so every dialogue section restarts with a statement) and per-step
`intensity`/`solo`; `render_prelude` dispatches per step and resets the
dialogue's threaded memory at every texture boundary (`boundary_reset`). The
full prelude's map: conversation (dialogue, swap 4, held answers) -> stillness
(static held) -> quicker conversation (dialogue, swap 3, sparse answers) ->
drive (static broken) -> dissolution (lock over the octave-rocked dominant
pedal, final V7 lead-alone, then the PAC). En route a latent defect surfaced
and was fixed at source: the held-pedal octave rock (+12) could climb above
the running figure's dive floor -- a voice crossing (period._pedal_octave).
Guarded by `tests/prelude_texture_test.py` (the uniform map is the rejected
fixture).

**Ear verdict (2026-07-03): "great"** on
D:/Downloads/full_prelude_texture_{C,Am,G}.mid, with ONE correction: the
G-home pedal's subcontra dip (D1) is "silly, needs to be higher" (no
re-render demanded). Fixed at source: the rock direction is geometric -- UP
exactly when the pedal's upper octave stays strictly below the figure's
floor (soprano_anchor - ladder_half; the arch only raises the anchor), else
DOWN (846's low G). D pedal 38<->50, G pedal 43<->31; C and Am renders
unchanged from what was approved. Pinned in prelude_texture_test.

Cause 3 (one rhythm everywhere) remains -- the Tier-2 figure model.
Disposition stays OPEN until it lands; Tier 1 is ear-approved and merged.

## Tier-2 progress (2026-07-03, branch s/figure -- ear-gate pending)

Cause 3's first slice BUILT: per-step `StepFigure` (grain / head-note count /
rider) on the texture map, chord spans following the figure (the harmonic
rhythm broadens with augmentation). New metric-slot rider (`slot_figure.py`):
diatonic-ladder walk with interval MAGNITUDE respected (the +-2-rung collapse
undone -- a mined third and a step now differ, test-pinned), strong slots and
final notes = chord tones by construction, weak slots = isolated stepwise
passing/neighbour only (R015-safe). Shipped map: stillness leg = rising 846
arpeggios in EIGHTHS (StepFigure.moves contour family; the head's own 4-note
arc was tried first and re-seated identically each chord -- a stuck turn the
operator ruled "nonsense at bars 9-15" -- cells must follow the harmony);
drive leg = the rising 8th stride accelerating to running 16ths at its
midpoint; all else the approved 16th surface (CLASSIC byte-identical).
Drone-rule reach: at augmented spans the dyad itself could chain one pitch to
a bar (its own common tone, or a bass-then-inner chain) -- voice_spreads now
keeps a floor-wide contiguity ledger, backward and one chord forward.
Remaining figure-model roadmap: contour families, NCT policies, DUAL fixity,
chained scale runs. Close Cause 3 only after the operator's ear approves the
rhythm contrast (D:/Downloads/full_prelude_rhythm_{C,Am,G}.mid).

## Resolution

- **Causes 1-2 (Tier 1): IMPLEMENTED and ear-approved** ("great",
  2026-07-03). Per-leg voice relationships via `textures.LegTexture` /
  `PlanStep.lead_high`: the swap cadence varies per leg and restarts
  leg-locally; lead+drone (static held, now the 846 dyad floor) and
  lead+support (static broken) textures alternate with the dialogue; the
  ending liquidates over the octave-rocked dominant pedal. Merged @3927fcb
  (+ the voicing spine @0bb5279).
- **Cause 3 (one rhythm everywhere): RESOLVED BY OPERATOR RULING**
  (2026-07-03, two audition rounds). Note-value contrast was built and
  auditioned twice -- the head's arc in 8ths ("nonsense at bars 9-15"),
  then rising 846 arpeggios in 8ths with a drive acceleration ("not bach,
  not baroque, not nice") -- and REMOVED: the prelude's running line lives
  on the 1/16 grid (the same ruling as the fantasia's), and rhythmic
  character between sections is carried by the texture map (the second
  voice's density and the voice relationships), which the ear approved.
  The uniform 16th lead is the idiom, not a defect. The slot-figure
  machinery (magnitude-respecting metric-slot rider, contour-family
  patterns) stays in the package, tested and unwired; its future is
  16th-grid contour variety.
