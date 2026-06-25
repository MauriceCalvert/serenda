---
id: 81
slug: consort-middle-silent-no-bass-foundation
severity: high
scope: episode/solve, planner/entry
rules: [D002, D010, D011]
blocked_by: [79]
disposition: implemented
---

# Three-voice consort: middle voice drops out and the bass loses its floor (hollow development)

## Origin

Operator ear audition 2026-06-24 of the sinfonia (seed 42, both
round_robin and woven): "misses structure and direction; bass 16,17,18
are particularly poor" — the same in both renders, so it is not a
lead-rotation effect. This is the deferred "middle silent ~bars 17-22"
rough edge ([[three-voice-texture-state]]) made into a concrete repro.

## Current behaviour (the defect)

Measured on `output/p4_sinf_rr/sinfonia_C_42.note`, bars 14-22:

- **The middle voice (track 1, tenor) goes completely silent.** Notes per
  bar: 14→5, 15→4, 16→2, **17→0, 18→0, 19→0, 20→0, 21→0, 22→0**. The
  interior voice simply stops for six bars.
- **The bass voice (track 2) abandons the bass register.** Across bars
  16-18 it sounds B4-G5 (midi 71-79) — at or above the top voice — with
  nothing under it. There is no harmonic floor.

So the texture collapses to two lines stacked high with a hole where the
foundation and the interior should be: top-heavy, directionless, hollow.
This is the audible cost of the interim approach-B middle (the reactive
layer goes quiet when it cannot place itself) compounded with a
development span where the lowest voice carries a line up high and no
voice is left to anchor the bass.

## Requirement

In a 3-voice consort the texture must keep a sounding interior voice and a
harmonic floor through the development/episode spans — the interior does
not drop out for six bars, and some voice anchors the bass when the
nominal bass voice rises to carry a line (D002: the foundation is a
propagated constraint, not optional fill; D011: voice-agnostic — the
"bass role" is a function the texture must fill, not a fixed voice index).
This is the layer where approach A (the joint-3 solve) earns its keep:
the co-equal middle is solved with the outer pair rather than layered
reactively and left to fall silent (OD-1, [[v1-7-texture-forces-cycle]]).

## Repro

`python tools/compose_cli.py briefs/sinfonia_probe.yaml --seed 42 --out
output/x`; in `x/sinfonia_C_42.note`, track 1 has zero notes in bars
17-22 and track 2 sounds midi 71-79 across bars 16-18.

## Acceptance

The 3-voice consort sustains three audible voices with a real bass floor
through the development (no multi-bar interior dropout, no foundation-less
span), operator-accepted by ear. Falsifiable fixture: a compose whose
trace shows a >=2-bar window where an interior voice has zero notes while
outer voices sound must be flagged (a coverage guard), and bars 17-22 of
sinfonia seed 42 must clear it after the fix.

Related: [[three-voice-texture-state]] (the deferred rough edge), #0079
(consort below-floor — the other half of the bass problem), #0080 (the
joint solver this shares), voice_instrument_model.md §4 (the bass role).

## Progress — the dropout (silence) half is resolved; the floor tracks #0079

The diagnosis split this finding's repro into two distinct causes, and the
silence — the primary, operator-heard symptom — is the one this build closes:

**The silence was four separate coverage gaps, not one.** Bars 17-22 of seed 42:
- **17-18** — the episode *free tail* (a directed two-voice tail) never layered
  the interior voice;
- **19-20, 25-26, 31-32** — the *cadence* renderer rendered only soprano + bass;
- **21-23, 27-29** — a *stretto entry* states the subject in two voices and left
  the third (already-entered) voice silent.
None of these is the episode-*rep* reactive middle (which already sounded in its
spans). All four are now filled — every bar from voice-entry onward sounds three
voices; the only remaining silences are the legitimate exposition entrances
(voices that have not yet entered).

**What landed (this build, approach A / OD-1):**
- `episode_solver.solve_episode_joint` — the K co-equal-voice joint DP on the
  merged grid (all-pairs vetoes + each voice's full melodic cost, beam-pruned).
  A Phase-1 quality spike (`tools/joint3_spike.py`) confirmed it feasible on all
  13 real seed-42 episodes with the middle always sounding, at beam 500.
- The episode renderer routes a three-free-voice rep through the joint solve
  (gated on `middle_voices` + non-pedal), replacing the reactive layer; the
  middle now rides the solve as a co-equal contender, not an afterthought.
- The interior voice is carried through the episode free tail, and a shared
  `layer_interior_voice` (the surviving frozen-fold solve, OD-1) fills the
  N-voice cadence and the three-voice stretto entry.
- 2-voice corpus byte-identical (invention/minuet/chaconne hashes unchanged);
  falsifiable `tests/joint_solver_test.py` (coverage + parallel-free + a pinned
  parallel-octave the solver must reject).

**What remains (the "real bass floor" half → #0079).** The bass still sits high
in places (e.g. seed 42 bar 16, and the deceptive-cadence bass) because the
*planner register anchor* clusters the consort voices — the joint solve faithfully
respects the anchors it is given. This is exactly #0079 (consort lines written
off their instrument floor); the 35-72 `range` faults per consort seed are that
finding, not the coverage work. So full acceptance here (a *real bass floor*)
is **blocked on #0079**; the dropout half is done.

Residual interior-fill faults (a few per piece): upper-voice fourths at squeezed
cadences and an occasional spelling-induced parallel in a stretto fill — polish,
tracked here until the operator auditions.

## Resolution

Both halves are now on `master` and Bob's audition (2026-06-25, the operator
having delegated the listening call to Bob this session) confirms acceptance.

- **The dropout (silence) half** landed in the prior drain: `solve_episode_joint`
  (the K co-equal-voice joint DP, approach A / OD-1), the episode-renderer routing
  of a three-free-voice rep through it, and the shared `layer_interior_voice`
  filling the N-voice cadence + stretto entry. `tests/joint_solver_test.py` is the
  falsifiable coverage guard.
- **The real-bass-floor half (#0079)** is now `implemented` on master, so the
  blocker is closed: the register/octave selection is compass-aware everywhere it
  is chosen and the consort voices anchor into their own scored bands.
- **The residual upper-pair cadence fourths** named above were the R015
  `unprepared_dissonance` errors — closed this session by **#0100** (cadence-zone
  strong-beat veto + consonant endpoint pin).

Audit of the finding's own repro on current master (`sinfonia_C_42`): the
interior voice (track 1) now sounds in **every** bar 17-22 — note counts
3,3,7,4,6,6 (was 0,0,0,0,0,0); the bass (track 2) sits at midi 65-76 **under**
the texture through bars 16-18 (was 71-79, inverted above the top voice). Three
voices sustain through the development with no multi-bar interior dropout and no
foundation-less span; sinfonia_C_42 composes 0 errors. Within the recorder family
the "bass" floor is a recorder-bass floor (mid-60s), the chosen Forces, not a
hole. Falsifiable acceptance (the >=2-bar interior-zero coverage guard, and bars
17-22 clearing it) is satisfied.
