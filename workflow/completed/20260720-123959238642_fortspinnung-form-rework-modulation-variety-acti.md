## 2026-07-20 (12:39) — Fortspinnung Form rework: modulation + variety + active follower + seam-hardening

Reworked the new `form: fortspinnung` composition_model per operator audition
(2026-07-19: "not wrong but the follower is boring, same idiom whole piece. no
modulation/key change"). Design: docs/Tier3_Design/fortspinnung_rework.md.

- MODULATION (reverses one-key design decision 3): journey_labels returns the timid
  binary key arch [tonic, dominant, tonic]; the invariant figure rides the modulating
  grid (Am -> Em -> home).
- VARIETY: `_phase_spans` rewritten to split the WHEEL into KEY-ALIGNED carrier-swap
  sections (`_wheel_placements` at key seams + `_MAX_SWAP_BARS`; `_swap_roles`
  soprano/bass alternation), one interior sustained-pedal RELIEF (`_relief_index`).
- ACTIVE FOLLOWER: default active descending-fifths bass everywhere; pedal_leap DEMOTED
  from two 14-bar spans to one calm relief section.
- pedal_leap PORT (earlier in the arc): leap_arch contour + sustained-pedal walk on
  spun_thread, gated by FigurationSpec.bass_idiom (VALID_BASS_IDIOMS).
- ROBUSTNESS: `spin_model_seats` predicate extended draw_seatable_subject's #0164
  re-draw to the fort-zone spin model (seed 2000 was crashing on an over-reach).
- SEAM-HARDENING (operator "harden the seam"): `_reseat_section_seam` octave-reseats
  each section (whole-section, then per-voice fallback that only widens the gap) so a
  carrier-swap seam stays within the physical leap ceiling -- the #0150 seam_octave_shift
  pattern, texture-neutral. Broad sweep (Am/C/Gm/Em x seeds 1000-1005): 23/24 clean; the
  one residual (Em/1004) is a compounded extreme-register case whose full fix needs
  register-drift control (a texture change, deferred to the ear).

rameau_moto repointed to form: fortspinnung + idiom: broken_chord; ear-approved on
seed 1000 (Am). Tests: fortspinnung_form_test rewritten for N sections + sectioning/
reseat unit tests; spun_thread_pedal_leap_test (new); fortspinnung_subject_draw_test
extended. 107 affected tests pass; deterministic. Filed finding 0175 (fortspinnung.py
M008 module-split debt). The tower is NOT yet excised (task deferred).
