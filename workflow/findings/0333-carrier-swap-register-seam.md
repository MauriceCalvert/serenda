---
id: 0333
slug: carrier-swap-register-seam
severity: medium
disposition: open
scope: src/planner/figure_register_trajectory.py, src/register/span_frame.py
rules: []
blocked_by: []
---

# The figure register trajectory threads `prev` through the ROLE, so a carrier swap lurches the
# track by a 10th–12th

At a carrier swap (soprano-led <-> bass-led) the running figure changes HANDS. The register
trajectory (`figure_register_trajectory.plan_figure_register`) threads its continuity anchor
`prev` through the FIGURE — a role that moves between voices — so the incoming hand is asked to
continue from where the OTHER hand left off. The track that carries the figure therefore jumps by
roughly the gap between the two register homes (soprano target 64, bass target 52, plus the
develop lift), which reads as a hole in the line.

This is the issue the module docstring already names and DELIBERATELY leaves unhandled ("WHAT THIS
CHAIN STILL GETS WRONG, MEASURED AND DELIBERATELY NOT CHANGED (2026-08-03) ... `prev` is threaded
through THE FIGURE ... at every swap the incoming hand is asked to continue from where the OTHER
hand left off. Bach does not"). It is filed now (operator ruling 2026-08-26) so it has an owner
and is not re-derived a fourth time. It is a SEPARATE class from #0331: that finding was the span
seam WITHIN one continuous voice (fixed by the state-bar joint cost); this is the seam ACROSS a
hand change.

## Evidence

**Corpus (the docstring's own measurement).** Over 50 two-actuator movements of `canonical.db`
(15 inventions + 35 preludes, 2,560 barlines, 618 hand changes) the incoming hand's displacement
from ITS OWN previous bar is a median 3.50 st against 17.00 st from the outgoing hand's; paired,
per-voice is smaller in 95.5% of hand changes and in 0 of 50 movements is it larger; and the
octave-fold of the per-role gap sits at chance — so Bach is NOT even octave-relating the incoming
hand to the outgoing seat, which is exactly what the current `_seated_root` chain computes.

**Perceptual (Bob, isolated, 2026-08-26, on `prelude_Bb_15` = seed 15).** Fed only the `.note`
file, Bob independently named the two carrier-swap seams as the piece's worst moments — the ones
where "the fabric tears":

- bar 6 (bass-led) close **G5 = 79** -> bar 7 (soprano-led) open **C4 = 60**, a 19-st drop; "the
  line then loiters there, low and a little sullen, through bars 7–9".
- bar 9 (bass-led) close **D4 = 62** -> bar 10 (soprano-led) open **A5 = 81**, a 19-st lift.

Bob's read: "a nineteen-semitone reset isn't voice-leading, it's the generator choosing a register
floor and ceiling with no memory of where the line just was." (He judged the same piece "fit to
hear", and did NOT flag the #0331 span seam at bars 11–12, which the state-bar joint cost had
just spread to a legal 13 st.) These seams are pre-existing — byte-identical in the pre-#0331
baseline — and are unchanged by the #0331 fix.

## Root cause (already traced in the docstring)

`prev` is keyed by the figure ROLE, not the voice INDEX. The docstring records that keying `prev`
per `roles.fig_voice` was written and measured: zero fault movement, but it systematically octaves
the bass figure DOWN (the direction the trajectory already over-drifts and the ear ruled on twice),
so it was left to the operator, not the module. The canonical fix must reconcile per-VOICE
continuity (each hand continues from its own last bar, per the corpus) with the register-home
ruling (#0244: a running spun bass lives in the bass) — design on paper first, and it is
ear-gated (a texture change in a direction the ear has already ruled on).

## Lineage (why this is newly-filed, not a re-file)

No OPEN finding owned this. The adjacent ones are all closed and addressed a DIFFERENT object —
the register leap WITHIN the figuration engine's own spun gesture, not the planner's per-role
`prev` threading across a hand change: `#0072` (archived, implemented) is the origin design that
made the figure TRADE between soprano and bass; `#0175` (archived, superseded) was the spun figure
leaping >2 octaves at a section seam on wide cells; `#0187`/`#0247` (archived) were spun-seat
register-leap batteries. The carrier-swap continuation was named in `figure_register_trajectory`'s
docstring as measured-and-deliberately-not-changed, and left to the operator without a finding of
its own — this fills that gap (operator ruling 2026-08-26).

## Not a fix target

Do NOT thread `prev` naively per voice UNDER THE OLD HARD LEASH (measured to octave the bass
down — the refused direction). Do NOT add a swap-seam clamp. The reconciliation is per-voice
continuity WITHOUT moving the register home.

## Partial resolution — the per-role root (2026-08-26, worktree `s/span-seam-register`)

The primary root named in the title — `prev` threaded per ROLE — is fixed. `plan_figure_register`
now threads continuity per figure VOICE (`prev_by_voice[roles.fig_voice]`), so the incoming hand
continues from its OWN previous bar, never the outgoing hand's seat. This was safe to enable ONLY
because #0331's state-bar joint cost (`|m - home| + |m - prev|`) landed first: the home term keeps
a hand on its own register home, so per-voice continuity no longer octaves the bass down (the
failure that deferred this for years, measured under the old hard leash). Verified over `prelude`
seeds 1-24: 6 planned bars move, bass means unchanged (Bb/18 44.4 → 43.7, the rest within 0.3), no
fault or warning added; inventions 1000-1004 identical error surface. Bob (isolated, seed 15)
no longer flags b6→7 — the soprano figure that snapped to C4 now continues its own line at C5.

## Remaining — the marching-descend-at-swap sub-case (still open)

Per-voice continuity does NOT touch a MARCHING bar: a `descend` span opening at a swap states its
register home-first (the +12 lift, "open high, march down"), so where a descend span BEGINS right
at a hand change its high opening still lurches from the outgoing low hand — `prelude` Bb/15 b9→10
(bass-led walk close D4 → soprano descend open A5, 19 st), which Bob still flags. This is a
distinct mechanism (the develop lift × the swap), not the per-role threading, and needs its own
corpus study: does Bach open a marching span high right after a swap, or moderate it toward the
incoming hand? Design-first, ear-gated. Also observed by Bob on the same seed: b22→23 (a
pre-cadence descent to tight two-voice spacing) — a separate pre-cadence-register concern, not a
swap. This finding stays OPEN for the marching-at-swap sub-case.
