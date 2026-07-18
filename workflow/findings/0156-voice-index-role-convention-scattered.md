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

## Skipped 2026-07-19 (overnight run) -- the standalone-checker exception does NOT isolate

Skipped (stays parked): the batch order allowed landing JUST the standalone checker-fix (the
`wtc_prelude D/1002` crash from `figuration_checker` seat divergence) in isolation WITH reject
fixtures. I evaluated it and it does NOT isolate cleanly, so it stays parked with the rest.

Why it does not isolate: the checker at `figuration_checker.py:40-41` derives `bass_voice = 1 -
figure_voice`, the 2-voice formula, and inspects the wrong voice at vc3 held-inner (voice 1 = the held
whole-note inner fill -> a false "repeats one rhythm" stall). The obvious L017 fix -- route the checker
through the renderer's own `figuration_span_frame._line_roles(spec)` -- does NOT work: `_line_roles`
ALSO computes `lower_voice = 1 - lead_voice` (line 58), the SAME 2-voice assumption, so it returns
voice 1 too. The renderer seats the actual walking bass at voice 2 via a DIFFERENT path
(`voice_count - 1`, the driver_scoring seat truth), which is exactly the scattered-convention divergence
this finding is about. A clean fix therefore needs the canonical `voice_count - 1` source -- i.e. the
parked `common/voice_layout.py` (step 6 of the 19-step migration). Patching the checker locally to
`voice_count - 1` would be a whack-a-mole divergence from the parked canonical source, and it targets an
out-of-scope config anyway: the STANDING rule (2026-07-17) is that everything we compose is STRICTLY
2-voice, so the vc3 held-inner wtc_prelude that crashes is not a current composition target (it is the
846 case the parked migration is meant to unblock). No reject-fixture-shippable isolated fix exists;
kept parked.
