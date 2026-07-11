---
id: 0156
slug: voice-index-role-convention-scattered
severity: medium
disposition: open
scope: common ; figuration ; periodic ; episode ; cadence ; fortspinnung ; driver_scoring
rules: [A007]
blocked_by: []
---

# The voice-index → role convention is re-derived inconsistently across the codebase

"Which voice INDEX plays which ROLE" (figure/soprano/top, bass/bottom, inner/fill, lead,
follower) is computed ad-hoc in every subsystem, and the *same* expression means different
things — so a role added at a new voice_count silently lands on the wrong index. The bass
voice is variously `voice_count - 1` (driver_scoring, the SEAT truth), `1 - lead_voice`
(periodic — but there it really means register-bass), `1 - figure_voice` (figuration_checker
— but that names the WALK), `max(spec.octaves)` (cadence), and hardcoded `1`/`(2,3)`
(fortspinnung EMIT slots). Two `*_fill` functions (`vordersatz_fill`, `arpeggio_inner_fill`)
also hand-roll the identical seat/veto/omit loop (A007).

## Repro

`python tools/compose.py --genre wtc_prelude --home-key D --seed 1002` (a 3-voice held-inner
arpeggio) crashes with `FAILED: figuration bass rhythm stalled -- bars 1-3`. Root cause:
`figuration_checker.py:41` computes `bass_voice = 1 - figure_voice = 1` and inspects voice 1
— which at held_inner vc3 is the **held whole-note inner fill** (one note/bar → identical
across bars → a false "repeats one rhythm" stall) — while the renderer seated the actual
walking bass at voice 2. The checker and the renderer derive the seat by two different,
divergent formulas.

## Fix direction (designed, not built)

Full design + 19-step migration plan in **docs/Tier3_Design/voice_layout_unify.md**. In brief:
a canonical `common/voice_layout.py` (`VoiceLayout`: REGISTER layer, top=0/bass=n-1/inner) +
a `SpanRoles` (ROLE layer, replaces `_LineRoles`, keeps field names) + a `spin_frame()` EMIT
layer for fortspinnung's emit-index≠register convention; and ONE `inner_fill_core.
realise_inner_fill` that both fills call (injected seat/degrees/veto strategies). Most sites
are byte-identical at the shipping vc (2), because `1-lead`, `voice_count-1` and `1-figure`
all coincide there; the ONE behavioural change is step 6 (the checker fix) which flips
wtc_prelude from crash to render and MUST ship falsifiable fixtures both ways. Also FIXES
latent vc≥3 divergences in episode (`(vc-1)-lead` vs `pair_other`). Fortspinnung re-index
(step 19) is optional + audition-gated.

**Parked** (operator "hold, file as todo" 2026-07-11). The full-unify was the operator's
chosen scope; it is the unblock for the 846 held-inner-voice on the arpeggio prelude
(see workflow/todo.md).
