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

**The spun families — RELOCATED to `src/realizer/` at T8 (D2).**

One mined head gesture spun through a harmony, shape and rhythm together. All eighteen
modules left this package for `src/realizer/`, prefix dropped: the shared engine
(`spun_gesture`, `spun_seat`, `spun_bar`, `spun_carry`), the figure (`spun_cell`,
`spun_rosalia`), the second voice (`spun_vertical`, `spun_support`, `spun_peer`), the
families (`spun_parallel`, `spun_dialogue`, `spun_suspension`), the Fortspinnung wheel's
threaded circle of fifths (`spun_thread` with `spun_thread_bass` / `_figure` / `_seat`), and
`spun_elaboration`.

**Bodies unchanged** — D2 rules that the ear tuning (born-in-compass bar seating, the
bar-parity rotation arch, the bass-led support lift, the rosalia agogic lean) MOVES intact
and is never re-derived. The OCTAVE a bar lands in was never decided in this package: the
planner states it per bar (`planner.figure_register_trajectory`) and the seat reads it
through `register.span_frame.fig_register_target` (#0229, L025 — the octave belongs to the
caller).

`figuration_renderer.py`'s `_SPUN_FAMILIES` dispatch is the one remaining edge from here into
`realizer/`, and it dies with the facade at T10.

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
