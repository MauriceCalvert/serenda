## 2026-08-25 (22:45) — Root pin: chord-statement by construction (Stages 1-2 land, Stage 3 designed)

Canonical fix so chord_not_stated becomes impossible by construction (docs/Tier3_Design/root_pin.md).
The plan committed to slot.root_pc (a pitch CLASS) but never a pitch-at-an-onset, so the realizer
was free not to state it; the _bar_opens_on_root back-off was that "maybe acceptable" reflex in code.
Corpus warrant: 504 strict-2-voice movements / 23,470 windows, Bach omits the root 0.00%.

LANDED (clean, provable no-regression):
- Stage 1: RootPin(voice, onset, root_pc) type + plan_root_pins(grid, scoring) planner + falsifiable
  test (7 pass). Additive, byte-identical.
- Stage 2: the second voice honors the pin. 2a support + 2c suspension (spun_support: root -> top
  sort term on the slot anchor, guarded owe_root = state_root and fig_pc != root_pc so it stands down
  when the figure already states the root -> no voice_unison). 2b peer was already done by #0329.
  Seeds 1-6 compose 0 errors; 317 targeted tests pass. Retires the core of #0329 root-missing.

Stage 3 (upside-down figure) DESIGNED but NOT built. Corpus refuted "more time": Bach gives every
chord-complexity the same median span 0.250. The fix is the figure arpeggiating the chord
(chord tones as skeleton, cell contour as pattern; essential-first C->B7->E->G). TWO surgical
implementations FAILED (snap-steal dropped the root; priority-greedy added faults on clean seeds) --
the figure realization is a tightly-coupled system (rotation + openings + bass/upper + second voice)
and resists patching. Needs a coherent figure+second-voice redesign, its own session.

Residual after Stage 2: 6/24 seeds, all QUALITY-TONE misses (7ths, dim-5ths) on hard chords --
the #0328/#0330 hard-harmony frontier.

Also found: tests/cadence_renderer_test.py::check_render_suspension_is_checker_clean fails on master
too (voice_unison #0325 in the CADENCE renderer's 4-3 suspension). Pre-existing, unrelated, deserves
its own finding.
