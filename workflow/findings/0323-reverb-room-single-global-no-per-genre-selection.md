---
id: 0323
slug: reverb-room-single-global-no-per-genre-selection
severity: low
disposition: open
scope: reaper.yaml, tools/reaper_render.py, data/consorts, data/genres
rules: []
blocked_by: []
---

# Reverb room is a single global; organ vs chamber is a manual switch

`reaper.yaml` `reverb_bus` names ONE saved bus for the whole render (render_mix
spec section 3 / section 5.4). Two rooms are now committed —
`reverb_bus.rpp` (St Margaret's, chamber) and `reverb_bus_organ.rpp` (Lady Chapel,
organ) — but nothing selects between them per piece: an organ render only reaches
the organ room if the operator hand-edits `reverb_bus` first, and a chamber render
right after needs it put back. A genre / consort should name its room the way it
already names its `consort:`.

## Repro
1. `reverb_bus: src/publisher/fx_sources/reverb_bus.rpp` (the committed default).
2. Render an organ piece (consort `organ`): it goes through the 1.49 s chamber
   room, not the 1.98 s organ room, with no error and no warning.
3. The only fix today is editing `reaper.yaml` by hand between renders (or passing
   a per-run `--reaper-config` override, as the organ audition did).

## Direction (not a spec)
A room binding belongs beside the consort binding — e.g. a `reverb_room:` field on
the consort (or genre) resolving to a committed bus stem, overridable per machine.
The single-bus invariant (exactly one aux with sends, section 5.4) is unaffected;
only the SELECTION of which saved bus to clone moves from a global to a per-piece
resolve. The absolute IR path stays machine-specific and baked in the `.rpp` as
today.
