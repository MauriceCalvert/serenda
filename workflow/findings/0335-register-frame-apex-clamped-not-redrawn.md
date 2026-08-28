---
id: 335
slug: register-frame-apex-clamped-not-redrawn
severity: medium
disposition: open
scope: planner.register_frame_draw
rules: [L021, E007]
blocked_by: []
---

## Problem

The drawn apex MIDI is silently `min()`-clamped to the compass ceiling at construction
(`src/planner/register_frame_draw.py:62`):

```python
apex_midi[voice] = min(round(centre + apex_res + trend), scoring.voice_compass()[voice][1])
```

The spec (`register_authority_specs.md` §12.2 B.5, governing over §4.2 per the §12 preamble)
mandates the opposite discipline: rung-0 checks `apex.midi_by_voice[v] <= voice_compass[v].hi`
and on failure performs *"a bounded conditioned redraw ..., then throw naming the field — never
silent"*. Because the clamp runs first, the rung-0 apex check in `_feasibility_violations`
(`register_frame_draw.py:119-120`) is **unsatisfiable dead code** — the redraw/throw path B.5
specifies is unreachable, and drawn-apex probability mass silently piles at the compass ceiling
instead of redrawing. This is the "function that fixes things" pattern CLAUDE.md forbids and
L021's silent degradation; it also contradicts the §4.8 distribution gate ("drawn frame
parameters span the mined quantiles; no clustering"). No §12/§13 build-outcome entry records the
deviation.

Found by the 2026-08-28 multi-agent adversarial review of the landed campaign
(0db021cf..8b42434c); independently CONFIRMED by an adversarial verifier (the clamp and the
check derive from the same pure `voice_compass()`, so the check can never fire).

## Repro

Reachable with real data: the prelude artefact's upper home draws to ~77 and the apex_h
residual+trend adds ~15 st → ~92, above a harpsichord compass hi. Any such draw is clamped, not
redrawn. Structural proof: lines 62 and 119-120 compute the identical bound, so
`frame.apex.midi_by_voice[voice] > compass[voice][1]` is false by construction.

## Coverage

No fixture forces the rung-0 apex check to fire (it cannot). The rung-0 must-reject fixture is
part of the owed-fixtures finding #338 — that gap is exactly why this dead check went unnoticed.

## Impact

Latent today: post-§13.7 the frame apex feeds only ledger/trace, never placement (§13.8 Chaz
Note 3). It becomes live the day any consumer reads the frame apex for placement, and it skews
the traced frame distribution now.

## Fix sketch

Remove the construction-side clamp; let rung-0 detect the over-ceiling apex and run the B.5
bounded conditioned redraw, throwing with the field named on exhaustion. Ship the must-reject
fixture with the fix (E007).

## Riders (same subsystem, drain in the fixing session)

- `register_frame_quantile.py:52-57` — `quantile_draw`'s empty-truncation branch silently falls
  back to a clamped median and ignores a single-sided bound; same silent-fix disease, should
  throw or be proven unreachable.
- `register_frame_load.py:114` — the missing-artefact assert hands
  `tools\mine_register_frame.py --slice {slice_name}` where `slice_name` is the FOLDER
  (`preludes`); the miner's `--slice` takes the GENRE (`prelude`) and the command also omits the
  required `--db`. The handed fix fails (violates "make the message make the fix obvious").
- `register_frame_load.py:69` — §9.1's "stamps the ruling into the trace" half of
  `floor_exception` is unimplemented: the field is loaded but never reaches `trace_register_plan`.
- `register_frame_draw.py:99-107` — `_apex_span` ignores the §12.2 B.3
  `climax_block`/`widen_climax_panel` intersection (draw_frame has no access to the device
  schedule); narrow reach, unrecorded deviation.
- `register_frame_draw.py:46,75` — missing type hints on `_draw`'s `axes` and
  `_dominant_movement`'s `rows`/`weights`/return.
- Spec §10 manifest count drift: `register_frame_draw.py` claimed 62 statements, measures 60.
