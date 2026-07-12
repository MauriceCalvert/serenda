## 2026-07-12 (09:50) — Pedal idiom (drone/walk sections, unified renderer) + chordal wired

Built the `pedal` figuration idiom -- a "pedal as a section" prelude that alternates
a held tonic DRONE and a voice-led WALKING bass under one continuous figure -- and
wired the already-built `chordal` renderer as a selectable figuration idiom. Idioms-
TODO step 1. Branch s/idiom-pedal. EAR-ACCEPTED by the operator ("done").

FINAL DESIGN (a UNIFIED renderer, arrived at after two rejected approaches)
- src/figuration/figuration_pedal.py: ONE renderer lays a single continuous arpeggio
  figure over the whole body; only the BASS switches per bar -- a static tonic pedal
  (drone) on the drone bars, the arpeggio family's voice-led WALK on the rest. It
  REUSES the arpeggio components wholesale (A007): _bar_voicing / _figure_tones /
  _bar_figure_notes (the figure closes IMPERFECT against the bass every bar) and
  _bar_walk_notes (the walk vetoes parallels AT SOURCE). Only the drone-bar bass
  branch is new. Clean by construction: every bar closes imperfect -> no seam is a
  parallel perfect; the walk vetoes at source; a static drone can't parallel; the
  drone's dissonances are _is_pedal_at-exempt. NO forced notes.
- composition_model/figuration.py: _build_pedal_sections draws the drone/walk section
  layout (pedal_walk_bars, starting AND finishing on a drone) and the opening figure
  peak (figure_variant) in the PLANNER (A005); the executor renders them. FigurationSpec
  gains figure_variant + pedal_walk_bars (default 0/None -> byte-identical elsewhere).
- data/genres/pedal.yaml: prelude/figuration/pedal, harmonic_shape wtc_arc (single home
  key, directed arc), continuous_flow (only the final PAC -- no interior cadence),
  tempo 120.
- chordal wired: IDIOM_FIGURE_FAMILY[chordal]=chordal + legality figuration.legal_idioms
  += chordal (the renderer already existed; now reachable as `--idiom chordal`).
  Sectional _SECTION_FAMILY decoupled from IDIOM_FIGURE_FAMILY (explicit whitelist) so a
  new figuration idiom does NOT silently become a sectional texture.
- Tests: tests/figuration_pedal_test.py (drone/walk alternation, finish-on-drone,
  no-interior-cadence, opening variety, hard-fault-clean across major+minor),
  tests/idiom_figure_family_test.py (built idioms map; suspension_chain/dialogue/
  batterie still throw -- the falsifiable reject; chordal now legal). Updated the 3
  pre-existing tests whose premises the wiring changed.

TWO REJECTED APPROACHES ON THE WAY (kept out of the tree)
1. Independent drone/walk BLOCKS (separate pedal + arpeggio renderers glued adjacent):
   the top voice leapt an octave at block seams -> parallel_perfect; the seed-drawn
   harmonic cycle broke the arpeggio family's clean-by-construction guarantee ->
   literal_repeat. A downstream "force the boundary note imperfect" patch was written
   and then REVERTED (operator: "forcing notes is against the law, fix upstream").
2. Rhythmic-variety pass (calm top on walk bars): "awful", reverted. The even-arpeggio
   surface remains -- adding real rhythmic MOTIFS is a deeper figure-rhythm change,
   deferred.

OPERATOR FEEDBACK ARC: single fixed drone -> "not idiomatic"; drone shift via modulation
-> "why interior cadence" (continuous_flow fixes it); "pedal as a section"; "identical
opening" -> seed-drawn opening peak + layout; "too fast" -> 120 bpm; "too repetitive"
(rhythm) -> deferred; "done".

PIPELINE: compose --genre pedal --home-key {C,D,Am,...} clean (0 hard errors across the
key/seed sweep; minor-key soft warnings inherent to the arpeggio family, fewer than
wtc_prelude). Auditioned on harpsichord (reaper_render) in C and D at 120 bpm.

BOB (perceptual): the sections read -- a drone stretch, then the bass walks, closing on
a drone; the harmony travels (wtc_arc) with no interior cadence. Open: the surface is an
even arpeggio stream (operator flagged "too repetitive"); rhythmic-motif variety is the
next lever, deferred.
CHAZ (architectural): the idiom is a thin layer over the arpeggio family -- the figure,
its imperfect-close invariant and the at-source walk-veto are all reused; only the
per-bar bass switch + the seed-drawn section plan are new. No new checker, no forcing,
default-off everywhere else. Deferred: a pedal-owned figure rhythm for motif variety.
