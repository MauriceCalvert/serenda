---
id: 61
slug: episode-transposition-interval-constant-across-piece
severity: low
scope: episode/episode_planner
rules: [D005, D004]
blocked_by: []
disposition: open
---

# Every episode's sequential transposition is the same ascending step (+1), so the sequences sound predictable across the piece

## Origin (checkpoint)

External ABRSM-style assessment of `output/lab/run-0037`
(`invention_G_3331`, the first listened v1 invention) rated the piece a
Distinction but flagged one recurring weakness in otherwise strong
counterpoint: *"Occasionally the sequential writing becomes
predictable."* This finding locates the one structural parameter behind
that perception and scopes it away from the variety the planner already
provides.

## Repro

The assessed run is on disk:

```
output/lab/run-0037/invention_G_3331.trace   (brief: invention / Freude / G / seed 3331 / arch)
```

Read the `L2 Episode` and `L1 KeyJourney` lines of the trace:

```
L1 KeyJourney: G@1 D@9 Em@15 G@22
L2 Episode bars 7-8   G -> G
L2 Episode bars 9-13  D -> D
L2 Episode bars 18-19 Em -> Em
L2 Episode bars 28-28 G -> G
```

Every one of the four episodes has `from_key == to_key`. By
`transposition_for` (below) each therefore gets the identical
transposition interval `+1` (ascending diatonic step). The single
parameter the design names as the thing that makes an episode "feel
inevitable rather than aimless" (design.md S4.3) is a piece-wide
constant: every sequence climbs by step.

## Root cause

**Primary -- the transposition interval collapses to a constant.**
`transposition_for` (`episode_planner.py:116-129`):

```python
d: int = _key_distance(from_key=from_key, to_key=to_key)
raw: int = round(d / bars)
if raw == 0:
    return 1 if d >= 0 else -1     # <- same-key episodes land here
if abs(raw) in {4, 5}:
    return -4
return raw
```

For a same-key episode `d == 0`, so `raw == 0`, so it returns `+1`
unconditionally. And in a v1 diatonic invention *all* episodes are
same-key: the key journey is realised by entries and cadences, and
`split_gaps_at_journeys` (`episode_planner.py:600`) cuts every gap at the
journey arrivals inside it, so no episode ever straddles a key change.
The result is that the episode's most salient harmonic parameter -- the
sequential transposition -- is `+1` for the entire piece. The
descending-fifth branch (`abs(raw) in {4,5} -> -4`) is also pinned to one
direction, so even a modulating episode could never produce an *ascending*
fifth sequence; but in this diatonic genre that branch is never reached.

**Secondary -- the follower mirrors the leader's treatment.**
`follower_transform_schedule = transform_schedule`
(`episode_planner.py:1002-1004`, its own comment: *"placeholder -- mirrors
leader for now. The planner should eventually choose complementary
transforms."*). Both voices of an episode share one transform schedule,
so they never argue via contrasting treatment. This is mitigated in
practice -- the figuration engine still picks different *figures* per
voice (trace `Phase F` lines show `v0` and `v1` diverging) -- so it is
the lesser contributor; the constant transposition is what an ear hears.

## What already varies (scope guard)

The criticism is **not** that episodes are identical. The planner already
diversifies several axes, and the fix must not duplicate them:

- Skeleton source cycles per episode (`_select_skeleton`, the
  `_SKELETON_CYCLE` kopfmotiv -> kadenz -> inverted_kopfmotiv ->
  fortspinnung, `episode_planner.py:411-428`).
- Lead voice alternates by gap parity
  (`lead_voice = 1 if gap_idx % 2 == 0 else 0`, `episode_planner.py:990`).
- Surface diminutions vary (the `Phase F` figure lists differ episode to
  episode).

The backbone -- the sequential transposition -- is the one axis that does
not move.

## Direction (D005)

Same family as #0042: compute the pattern from the budget rather than
emit a fixed default. For a *same-key* episode there is no key distance to
cover, so the transposition interval is unconstrained by harmony and is
free to carry variety: alternate ascending vs descending step across
successive same-key episodes, or use the descending-fifth (`-4`) sequence
where the gap is long enough, keyed off `gap_idx` and/or the arc -- as
data (A003), not an embedded constant.

**What the goal requires that "just alternate +/-1" does not address:** a
same-key episode is *prolongational* -- the sequence must depart and
return within the one key frame and stay inside the instrument, so the
chosen interval still has to respect `EPISODE_DRIFT_CAP_DIATONIC` and land
the final statement near its anchor (the existing `drift_capped` /
`target_pitch_level` machinery). A larger or descending interval changes
the drift arithmetic at `episode_planner.py:895-901` and must be sized
against the gap length, not picked blindly. The variety axis is real but
it is bounded by drift and register, not free.

Lift is post-v1 calibration work (the piece is otherwise fault-clean and
well-scored); filed as the concrete instance behind the listening note,
to be ordered by ears against the HarmonicGrid and subject-knob lifts.

## Investigation (2026-06-19) — blind direction-flip regresses; needs register awareness

Implemented the simplest variety: same-key episodes alternate the step
DIRECTION by gap order (+1 on even gaps, -1 on odd), magnitude kept at one
diatonic step so the drift cap and repetition count are unchanged. It applied
(all three seeds changed, every episode confirmed same-key) but **regressed
seed 13 from 2 → 16 warnings (14 spacing + 2 voice_crossing)**: the descending
sequences drove the line below its register, opening >30-semitone spans. Seeds
42/3331 were roughly neutral (5→4, 7→9). **Reverted.**

This is exactly the "bounded by drift and register, not free" caveat above,
made concrete: descending is unsafe where the episode sits near the floor. The
safe fix must choose the direction (or fall back) by whether the drift stays in
register — but `transposition_for` runs in the planner BEFORE octave placement
(`base_pos` is set later in the renderer/solve), so the realised register that
decides safety is not available at the decision point. So the canonical fix is
a careful pass: either thread the episode's realised register band into the
transposition decision, or pick the direction per-episode that keeps the capped
drift inside [floor, ceiling] (preferring the variety direction, falling back to
the safe one). The secondary lever — breaking
`follower_transform_schedule = transform_schedule` for contrasting per-voice
treatment — is register-safe and untouched here; it is the lower-risk variety
axis if the transposition pass is deferred. Stays `open`.
