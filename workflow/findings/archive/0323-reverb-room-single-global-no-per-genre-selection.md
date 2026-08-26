---
id: 0323
slug: reverb-room-single-global-no-per-genre-selection
severity: low
disposition: implemented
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

## Resolution (implemented)

Operator ruling 2026-08-24: **there are exactly two rooms — St Margaret's (chamber)
for everything, Lady Chapel for the organ.** So the selection is a binary the consort
already implies, encoded declaratively (no instrument sniffing in the render tool):

- `reaper.yaml` keeps `reverb_bus` as the DEFAULT room (St Margaret's), byte-identical
  for every consort that names no room, and gains a `reverb_rooms` map (room name →
  committed bus `.rpp`, exactly as `fx_sources` maps instrument → `.rpp`) with
  `organ → reverb_bus_organ.rpp` (Lady Chapel).
- `ReaperHost.reverb_room_for(room)` resolves the bus: `None` → `reverb_bus`; a named
  room → `reverb_rooms[room]`, throwing if unregistered (names it, lists what's there).
- `reverb_room` is a whole-consort RENDER field on `Consort`/`ConsortMix` — never
  `ConsortBinding`, so it cannot cross the A005 boundary and perturb the engraved
  `.note`. `data/consorts/organ.yaml` names `reverb_room: organ`; every other consort
  omits it.
- `tools/reaper_render.py` resolves the room per consort at render time (same
  repo-relative-or-absolute path resolution and the same missing-IR refusal as before).

Genre-level selection was NOT added: the room follows the consort (organ consort →
Lady Chapel), which is where the seat/send data already lives — the minimal encoding of
the operator's two-room ruling.

Docs updated in the same change (render_mix spec §2/§3/§5.4, render_mix_model §6.3).
Tests: `reaper_render_test` (reverb_room_for default/named/unknown-throws, empty/non-
mapping rejects) and `consort_mix_test` (reverb_room on ConsortMix, carried from
`organ.yaml`, absent from ConsortBinding, empty-name rejected). Landed on
`s/findings-323-325`. The actual REAPER render (organ → Lady Chapel audio) is the
by-hand audition step; the room-selection wiring is unit-covered.
