---
id: 35
slug: terminal-pac-no-dominant-prep-when-close-stretto-packed
severity: medium
scope: planner/cadence_planner, episode/episode_planner
rules: [D002, R016]
disposition: implemented
blocked_by: []
---

# Terminal PAC is reached with no dominant preparation when the closing entries are stretto-packed

## Repro

```
# brief: genre=full, home_key=C, seed=3331, tension_curve=arch, tempo=120
# artefacts: output/lab/run-0025/
```

- Plan places entries at bar 22 (stretto) and bar 26 (stretto); PAC at bar 30.
- The bar-26 entry runs 17 notes across bars 26-28, leaving only bar 29
  between the last entry and the cadence.
- `full_C_3331.trace`, harmony layer:
  "no episode bar before PAC at bar 30 -- dominant prep skipped".
- `compose.log` line 249: `episode.episode_planner` reports the bar-25 gap
  of one bar is shorter than one statement span (3/2); R016 truncates it.
  Same squeeze, one layer down.
- Key journey shows `C V D` only at bar 29.5 (a half-beat), not a prepared
  dominant approach.
- Secondary symptom: `result.json` carries a spacing fault at bar 29
  (voices 31 semitones apart, ceiling 30): the stretto octave assignment
  {0:5, 1:4} is carried unchanged into the cadence because nothing
  re-gathers the voices before the close.

## Cause

The form planner sequences entries and episodes against the bar budget
without reserving a pre-cadential bar before a terminal PAC. When the closing
material is stretto, entries overlap and run long; their tails consume the
remaining bars, so `cadence_planner`/harmony has no slot in which to realise
the functioning dominant preparation and skips it (logged, not aborted).

Root cause is D002: the cadence's preparation requirement does not propagate
upward into bar allocation. The planner treats the dominant-prep episode as
discretionary fill rather than a reserved obligation of a terminal PAC, so the
budget is spent before the obligation is met. The bar-25 R016 truncation is
the same exhaustion surfacing in the episode layer.

Not in scope: the bar-8 cadence demotion to passing modulation
(`planner.cadence_planner`, budget 2, tension 0.49) is a separate, deliberate
choice working as designed.

Fix direction (pending audit of docs/Tier4_Specs/cadence_renderer.md and the
episode planner spec, per CLAUDE.md "Designing"): reserve one pre-cadential
bar before a terminal PAC as a hard allocation, or refuse a stretto entry
whose tail leaves fewer than one episode-span before the cadence; and
re-gather the closing octave assignment toward the cadence so a terminal
stretto's width is not carried into the final sonority. State which mechanism
after reading the specs; do not move any default before an audition.

Related: [[0024-episode-follower-grid-runs-out-solo-tail]] (end-of-section
budget exhaustion), [[0008-piece-hard-faults-episode-exordium-seams]]
(section-seam faults).

## Resolution

Mechanism chosen (per the finding's "state which mechanism after reading
the specs"): **reserve a pre-cadential bar** (option A), at the source of
the squeeze -- the peroration placement in `entry_planner.plan_entries`.

The pre-#0035 placement tried `final_start - entry_bars -
DOMINANT_PREP_BARS_FINAL` (2-bar prep) and, failing that, fell back to
the **flush** position `final_start - entry_bars`, which left zero
episode bars before the close. `harmonic_planner._apply_dominant_prep`
then walked back from the cadence, found no episode bar, and skipped the
dominant preparation (traced, not aborted). The flush fallback is the
defect. It is replaced by a fallback that still reserves
`DOMINANT_PREP_BARS_INTERMEDIATE` (1) bar
(`final_start - entry_bars - 1`); when neither the full nor the minimal
reservation fits, **no peroration is placed** and the freed bars stay
episode-owned for the grid to override into the close's preparation. A
terminal PAC's preparation is now a reserved obligation (D002), never
discretionary fill. `docs/Tier4_Specs/entry_planner.md` Peroration
paragraph updated in the same commit.

Pipeline audition (seed 3331, genre=full, span override 10 -- the
finding's repro): the peroration moved from the flush bar 26 to bar 25,
freeing **Episode bars 28-28**; the trace no longer carries
"dominant prep skipped" and the close gets a one-bar V pedal. No new
hard fault (count unchanged at 1.0 -- the bar-13 free-tail parallel,
#0023, is out of scope); determinism holds (byte-identical re-compose).

What this resolution does **not** address, and why it is split out
rather than forced here:

- **Secondary spacing symptom (bar 29, 31 semitones).** The finding
  attributed this to "the stretto octave assignment {0:5,1:4} carried
  unchanged into the cadence." That hypothesis is empirically wrong: the
  final cadence computes its own octaves via `cadence_planner._octaves_for`
  (it does not inherit the entry's), and the 31-semitone vertical is
  intra-cadence -- the cadential soprano climaxing to D5 (74) over its
  own dominant-pedal bass G2 (43). It persists unchanged by this fix
  (it is not the stretto's width). Filed as [[0038-final-cadence-soprano-bass-span-breaches-spacing-ceiling]]:
  a cadence-register concern that re-gathers the close's voices, which
  per this finding's own "do not move any default before an audition"
  caution is a distinct, audition-gated change.

- **Intermediate full cadences (out of scope).** seed 42 still skips the
  prep before an *intermediate* DC at bar 26 -- a development entry
  crowds it. That is a different code path (development placement, not
  the peroration) and a different cadence (not the terminal PAC this
  finding titles). Noted in [[0038-final-cadence-soprano-bass-span-breaches-spacing-ceiling]]
  as a sibling of the same D002 pattern; not resolved here.
