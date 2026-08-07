# figuration

The **note surface** — the figure families that turn a planned span into actual notes. This is
where a harmonic frame becomes an arpeggio, a walking bass, a spun cell or a singing melody.

**The dispatcher and the frame**

- `figuration_renderer.py` — the prelude body: figure over bass.
- the per-span register-role frame the families share moved to `register/span_frame.py` at T2.
- `rhythm_budget.py` — the computed figuration rhythm, derived from budget rather than picked
  from a list of variants; its falsifiable bass-rhythm validator moved to `emission/bass_rhythm.py` at T2.
- `idiom_fingerprint.py` — per-idiom fingerprint checks.

**Figure families**

- `figuration_arpeggio*.py` (broken chord over a walking bass, with its voicing, walk and
  non-stalling line), `figuration_scalar.py`, `figuration_walk*.py`, `figuration_chordal.py`,
  `figuration_pedal.py`, `figuration_bariolage.py`, `figuration_chromatic.py`,
  `figuration_suspension.py` (durezze e ligature), `figuration_inner_fill.py` (the held inner
  voice of the 846 texture). `figuration_head_descent.py` (the authored opening announcement)
  was EXCISED 2026-08-04: the intro ruling behind it was revoked, and a fixed opening bar made
  every device-schedule seed open identically.

**The spun families** — one mined head gesture spun through a harmony, shape and rhythm
together:

- The shared engine: `figuration_spun_gesture.py` (the span orchestrator every family
  walks its bars through), `figuration_spun_seat.py` (where the two lines sit, and the
  draw-time gate that predicts it), `figuration_spun_bar.py` (which builder draws one
  bar's figure), `figuration_spun_carry.py` (the seam context the cross-boundary parallel
  veto reads). The OCTAVE a bar lands in is not decided in this package at all: the planner
  states it per bar (`planner.figure_register_trajectory`) and the seat reads it through
  `fig_register_target` (#0229, L025 — the octave belongs to the caller).
- The FIGURE: `figuration_spun_cell.py` (the cell tiled and rotated through one bar) and
  `figuration_spun_rosalia.py` (the same cell marched as a diatonic sequence — develop).
- The SECOND voice: `figuration_spun_vertical.py` (what sounds against the figure, how
  consonant it is, the shared D013 veto), `figuration_spun_support.py` (the held
  strong-beat drone) and `figuration_spun_peer.py` (the moving counter-line).
- The families themselves — which second voice, and nothing else:
  `figuration_spun_parallel.py` (shadowed in parallel sixths), `figuration_spun_dialogue.py`
  (over a moving partner), `figuration_spun_suspension.py`. `figuration_spun_thread.py` and
  `spun_thread_bass.py` / `spun_thread_figure.py` / `spun_thread_seat.py` run their own
  orchestrator (the Fortspinnung wheel's threaded circle of fifths, with register seating
  as the crux).
- `spun_elaboration.py` — developing variation on the spun figure.

**Gait, ground and arioso**

- `gait_renderer*.py` — the periodic dances' tune-and-accompaniment surface: the melody walk
  and its phrase arch, the rhythmic-cell choice, the light consonant bass, and the
  Fortspinnung development span.
- `ground_renderer.py`, `ground_bass_walk.py`, `ground_variation_passes.py` — the chaconne's
  ground and its variation passes.
- `arioso_*.py` — the cantabile idiom: rhythm plane, pitch fill, pulsing chordal
  accompaniment and its triad voicing.

**Sub-packages**

- `fortspinnung/` — the Fortspinnung prelude generator and planner.
- `melody_core/` — the shared melody-construction core.

## Outputs

The composed notes of every rendered span — the actual musical surface of a piece.
